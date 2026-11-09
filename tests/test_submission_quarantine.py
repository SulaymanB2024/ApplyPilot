# SPDX-License-Identifier: AGPL-3.0-only
"""Only the policy persisted before a controlled click permits continuation."""
from types import SimpleNamespace

from applypilot.autopilot.submission_disposition import quarantine_policy_attempts
from applypilot.autopilot.submission_state import NO_RETRY, read_submission_progress, submission_hold_reason
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot.settings import CopilotSettings

JOB = SimpleNamespace(job_id='job-a', url='https://jobs.lever.co/acme/d8109e92-5156-48e2-879f-c9ea299e971b/apply')
ATTEMPT = 'a' * 32


def test_legacy_settings_and_intents_keep_the_stop_policy(tmp_path):
    assert CopilotSettings().unconfirmed_submission_policy == 'stop'
    tracker = SubmissionTracker(tmp_path)
    tracker.record(JOB, status='submit_attempted', reason='clicking_final_submit', attempt_id=ATTEMPT)
    tracker.record(JOB, status='submit_unconfirmed', reason='confirmation_not_detected', attempt_id=ATTEMPT)
    assert quarantine_policy_attempts(tmp_path, recover_interrupted=True) == 0
    assert submission_hold_reason(tmp_path, daily_cap='unlimited') == 'submission_uncertain'


def test_chosen_policy_closes_uncertainty_without_ever_reopening_the_posting(tmp_path):
    tracker = SubmissionTracker(tmp_path)
    tracker.record(JOB, status='submit_attempted', reason='clicking_final_submit', attempt_id=ATTEMPT,
                   unconfirmed_submission_policy='quarantine_and_continue')
    tracker.record(JOB, status='submit_unconfirmed', reason='challenge_at_submit_not_confirmed', attempt_id=ATTEMPT)
    assert quarantine_policy_attempts(tmp_path) == 1
    assert not read_submission_progress(tmp_path).pending
    tracker.refresh()
    assert tracker.statuses_for(JOB) == {'submit_attempted', 'submit_unconfirmed', NO_RETRY}
    assert tracker.attempts_on(tracker.records[0]['occurred_at'][:10]) == 1
    assert quarantine_policy_attempts(tmp_path, recover_interrupted=True) == 0


def test_restart_quarantines_a_new_durable_intent_without_retrying_the_click(tmp_path):
    tracker = SubmissionTracker(tmp_path)
    tracker.record(JOB, status='submit_attempted', reason='clicking_final_submit', attempt_id=ATTEMPT,
                   unconfirmed_submission_policy='quarantine_and_continue')
    assert quarantine_policy_attempts(tmp_path, recover_interrupted=True) == 1
    assert not read_submission_progress(tmp_path).pending
    tracker.refresh()
    assert [row['status'] for row in tracker.records] == ['submit_attempted', 'submit_unconfirmed', NO_RETRY]


def test_unexpected_requests_while_filling_cannot_be_automatically_quarantined(tmp_path):
    tracker = SubmissionTracker(tmp_path)
    tracker.record(JOB, status='possibly_submitted', reason='submit_request_seen_while_filling')
    assert quarantine_policy_attempts(tmp_path, recover_interrupted=True) == 0
    assert read_submission_progress(tmp_path).pending
