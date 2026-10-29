from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from applypilot.autonomy.facts import build_fact_ledger
from applypilot.autonomy.first_party import CachedFirstPartyVerifier
from applypilot.autonomy.models import RoleCandidate
from applypilot.apply.browser_actions import BrowserInterventionPolicy
from applypilot.workflow import (
    BROWSER_ACTION_SCHEMA_VERSION,
    WorkflowError,
    WorkflowStore,
    canonicalize_url,
)


RUN_ID = "workflow-run-1"
CANDIDATE_ID = "candidate-1"
URL = "https://job-boards.greenhouse.io/example/jobs/123?utm_source=test"
BASE_PROFILE = {
    "personal": {"phone": "Unconfirmed"},
    "work_authorization": {
        "legally_authorized_to_work": None,
        "require_sponsorship": None,
    },
    "availability": {"earliest_start_date": "Unconfirmed"},
}
FORM_PROFILE = {
    "personal": {"phone": "555-0100"},
    "work_authorization": {
        "legally_authorized_to_work": True,
        "require_sponsorship": False,
    },
    "availability": {"earliest_start_date": "2027-06-01"},
}
BASE_FACT_LEDGER = build_fact_ledger(
    BASE_PROFILE,
    resume_text="Truthful resume.\n",
)
FORM_FACT_LEDGER = build_fact_ledger(FORM_PROFILE, resume_text="Truthful resume.\n")
FORM_FACT_DIGEST = FORM_FACT_LEDGER.digest
OTHER_FACT_LEDGER = build_fact_ledger(
    {
        "personal": {"phone": "555-0199"},
        "work_authorization": {
            "legally_authorized_to_work": True,
            "require_sponsorship": False,
        },
        "availability": {"earliest_start_date": "2027-06-01"},
    },
    resume_text="Truthful resume.\n",
)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_workflow_migrates_role_quality_log_columns(tmp_path: Path) -> None:
    path = tmp_path / "workflow.sqlite3"
    WorkflowStore(path).close()
    connection = sqlite3.connect(path)
    for column in (
        "compensation",
        "quality_gaps_json",
        "score_components_json",
        "form_action_policy_json",
    ):
        connection.execute(f"ALTER TABLE workflow_candidates DROP COLUMN {column}")
    connection.execute(
        "ALTER TABLE workflow_approvals DROP COLUMN action_policy_json"
    )
    connection.commit()
    connection.close()

    reopened = WorkflowStore(path)
    candidate_columns = {
        row["name"]
        for row in reopened.connection.execute("PRAGMA table_info(workflow_candidates)")
    }
    approval_columns = {
        row["name"]
        for row in reopened.connection.execute("PRAGMA table_info(workflow_approvals)")
    }
    reopened.close()

    assert {
        "compensation",
        "quality_gaps_json",
        "score_components_json",
        "form_action_policy_json",
    } <= candidate_columns
    assert "action_policy_json" in approval_columns


def prepared_store(tmp_path: Path) -> tuple[WorkflowStore, Path]:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    write_json(run_dir / "fact_ledger.json", BASE_FACT_LEDGER.to_dict())
    write_json(
        run_dir / "run_manifest.json",
        {
            "run_id": RUN_ID,
            "query": "data analytics internships in Austin",
            "fact_digest": BASE_FACT_LEDGER.digest,
            "context_digest": "c" * 64,
            "policy_digest": "p" * 64,
        },
    )
    material_dir = run_dir / CANDIDATE_ID
    material_dir.mkdir()
    cover = material_dir / "cover.md"
    packet = material_dir / "packet.json"
    cover.write_text("Truthful cover letter.\n", encoding="utf-8")
    packet.write_text("{}\n", encoding="utf-8")
    store = WorkflowStore(tmp_path / "workflow.sqlite3")
    store.sync_batch_result(
        run_dir=run_dir,
        result={
            "run_id": RUN_ID,
            "status": "review_ready",
            "discoveries": [
                {
                    "candidate_id": CANDIDATE_ID,
                    "company": "Example",
                    "title": "Business Analytics Intern",
                    "official_url": URL,
                    "location": "Austin, TX",
                    "description": "Python and SQL analytics internship.",
                    "source": "chatgpt_web",
                    "record_type": "discovery_lead",
                    "opportunity_kind": "posted_employment",
                    "application_surface": "provider_requisition",
                    "requisition_id": "123",
                }
            ],
            "eligibility": [
                {
                    "candidate_id": CANDIDATE_ID,
                    "decision": "accept",
                    "reason_codes": ["eligible_entry_level"],
                }
            ],
            "freshness": [
                {
                    "candidate_id": CANDIDATE_ID,
                    "decision": "accept",
                    "reason_codes": ["first_party_open_and_plausible"],
                }
            ],
            "rankings": [
                {
                    "candidate_id": CANDIDATE_ID,
                    "company": "Example",
                    "title": "Business Analytics Intern",
                    "official_url": URL,
                    "location": "Austin, TX",
                    "fit_score": 94,
                    "qualifies": True,
                    "inclusion_reasons": ["target role family: data_analytics"],
                    "exclusion_reasons": [],
                }
            ],
            "materials": [
                {
                    "candidate_id": CANDIDATE_ID,
                    "fit_score": 94,
                    "inclusion_reasons": ["target role family: data_analytics"],
                    "exclusion_reasons": [],
                    "artifact_paths": {"cover_letter": str(cover), "packet": str(packet)},
                }
            ],
        },
    )
    store.persist_fact_snapshot(RUN_ID, FORM_FACT_LEDGER.to_dict())
    return store, run_dir


def dry_run_candidate(store: WorkflowStore, run_dir: Path, tmp_path: Path) -> Path:
    request_path = store.create_dry_run_requests(
        run_id=RUN_ID,
        candidate_ids=[CANDIDATE_ID],
        form_fact_digest=FORM_FACT_DIGEST,
    )[0]
    request = json.loads(request_path.read_text(encoding="utf-8"))
    screenshot = tmp_path / "dry-run.png"
    screenshot.write_bytes(b"png evidence")
    response_path = tmp_path / "dry-run.response-input.json"
    write_json(
        response_path,
        {
            "schema_version": BROWSER_ACTION_SCHEMA_VERSION,
            "request_id": request["request_id"],
            "run_id": RUN_ID,
            "candidate_id": CANDIDATE_ID,
            "mode": "dry_run",
            "material_digest": request["material_digest"],
            "form_fact_digest": FORM_FACT_DIGEST,
            **({"copilot_plan_digest": request["copilot_plan_digest"]} if request.get("copilot_plan_digest") else {}),
            "status": "dry_run_verified",
            "final_submission_performed": False,
            "review_page_reached": True,
            "ats_family": "greenhouse",
            "evidence_artifacts": [str(screenshot)],
        },
    )
    store.import_browser_response(request_path=request_path, input_path=response_path)
    return request_path


def write_verified_cache(run_dir: Path, description: str) -> None:
    official_url = URL.split("?")[0]
    role = RoleCandidate(
        company="Example",
        title="Business Analytics Intern",
        official_url=official_url,
        location="Austin, TX",
        description="Python and SQL analytics internship.",
    )
    write_json(
        run_dir / "verification" / f"{role.candidate_id}.v4.json",
        {
            "schema_version": CachedFirstPartyVerifier.SCHEMA_VERSION,
            "candidate_id": role.candidate_id,
            "requested_url": official_url,
            "evidence": {
                "official_url": official_url,
                "fetched_at": "2026-07-15T12:00:00+00:00",
                "first_party": True,
                "resolved": True,
                "open_state": True,
                "posted_date": "2026-07-01",
                "updated_date": None,
                "start_window": None,
                "status_code": 200,
                "title": "Business Analytics Intern",
                "description": description,
                "evidence": ["official posting rendered open"],
                "provider_error": "",
                "opportunity_kind": "posted_employment",
                "application_surface": "provider_requisition",
                "requisition_id": "123",
            },
        },
    )


def test_result_sync_creates_ranked_canonical_candidate(tmp_path: Path) -> None:
    store, _ = prepared_store(tmp_path)
    try:
        status = store.status(RUN_ID)
        assert status["candidate_counts"] == {"materials_ready": 1}
        assert status["shortlist"][0]["fit_score"] == 94
        assert status["shortlist"][0]["official_url"] == URL.split("?")[0]
    finally:
        store.close()


def test_form_surface_review_keeps_materials_ready_for_dry_run(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        status = store.sync_batch_result(
            run_dir=run_dir,
            result={
                "run_id": RUN_ID,
                "status": "review_ready",
                "form_reviews": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "status": "form_surface_reviewed",
                        "observed_url": URL,
                        "required_fields": ["file:Resume"],
                        "captcha_visible": False,
                        "login_required": False,
                        "account_creation_required": False,
                        "form_filled": False,
                        "file_uploaded": False,
                        "submitted": False,
                    }
                ],
            },
        )

        assert status["candidate_counts"] == {"materials_ready": 1}
        assert store.create_dry_run_requests(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
        )
    finally:
        store.close()


def test_reconciliation_accepts_browser_bound_csod_requisition_text(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    csod_url = "https://example.csod.com/ux/ats/careersite/6/home/requisition/42?c=example"
    csod_form_url = "https://example.csod.com/ux/ats/careersite/6/requisition/42/application?c=example"
    try:
        with store.connection:
            store.connection.execute(
                "UPDATE workflow_candidates SET canonical_url = ? WHERE run_id = ? AND candidate_id = ?",
                (canonicalize_url(csod_url), RUN_ID, CANDIDATE_ID),
            )
        store.sync_batch_result(
            run_dir=run_dir,
            result={
                "run_id": RUN_ID,
                "status": "review_ready",
                "form_reviews": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "status": "form_surface_reviewed",
                        "observed_url": csod_form_url,
                    }
                ],
            },
        )

        profile = {
            **FORM_PROFILE,
            "availability": {
                "earliest_start_date": "2027-06-01",
                "preferred_locations": ["Austin"],
            },
        }
        ledger = build_fact_ledger(profile, resume_text="Truthful resume.\n")
        store.persist_fact_snapshot(RUN_ID, ledger.to_dict())
        status = store.reconcile_candidate_eligibility(
            run_id=RUN_ID,
            profile=profile,
            fact_digest=ledger.digest,
        )

        assert status["candidate_counts"] == {"materials_ready": 1}
        row = store.connection.execute(
            "SELECT verified_description_digest FROM workflow_candidates "
            "WHERE run_id = ? AND candidate_id = ?",
            (RUN_ID, CANDIDATE_ID),
        ).fetchone()
        assert row["verified_description_digest"]
    finally:
        store.close()


def test_later_review_decision_removes_previously_prepared_candidate(
    tmp_path: Path,
) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        status = store.sync_batch_result(
            run_dir=run_dir,
            result={
                "run_id": RUN_ID,
                "status": "review_required",
                "eligibility": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "decision": "review",
                        "reason_codes": ["missing_required_fact"],
                    }
                ],
                "freshness": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "decision": "accept",
                        "reason_codes": ["first_party_open_and_plausible"],
                    }
                ],
            },
        )
        assert status["candidate_counts"] == {"review_required": 1}
        assert status["shortlist"] == []
    finally:
        store.close()


def test_corrected_preapproval_result_can_reopen_excluded_candidate(
    tmp_path: Path,
) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        store.sync_batch_result(
            run_dir=run_dir,
            result={
                "run_id": RUN_ID,
                "status": "no_eligible_verified_roles",
                "eligibility": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "decision": "reject",
                        "reason_codes": ["matcher_policy_defect"],
                    }
                ],
            },
        )
        assert store.status(RUN_ID)["candidate_counts"] == {"excluded": 1}

        cover = run_dir / CANDIDATE_ID / "cover.md"
        packet = run_dir / CANDIDATE_ID / "packet.json"
        status = store.sync_batch_result(
            run_dir=run_dir,
            result={
                "run_id": RUN_ID,
                "status": "review_ready",
                "eligibility": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "decision": "accept",
                        "reason_codes": ["eligible_entry_level"],
                    }
                ],
                "freshness": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "decision": "accept",
                        "reason_codes": ["first_party_open_and_plausible"],
                    }
                ],
                "rankings": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "company": "Example",
                        "title": "Business Analytics Intern",
                        "official_url": URL,
                        "location": "Austin, TX",
                        "compensation": "$45-$55/hour",
                        "fit_score": 94,
                        "qualifies": True,
                        "inclusion_reasons": ["target role family: data_analytics"],
                        "exclusion_reasons": [],
                        "quality_gaps": ["compensation range needs final review"],
                        "score_components": {"role_family": 35, "compensation_disclosed": 2},
                    }
                ],
                "materials": [
                    {
                        "candidate_id": CANDIDATE_ID,
                        "fit_score": 94,
                        "inclusion_reasons": ["target role family: data_analytics"],
                        "exclusion_reasons": [],
                        "artifact_paths": {
                            "cover_letter": str(cover),
                            "packet": str(packet),
                        },
                    }
                ],
            },
        )
        assert status["candidate_counts"] == {"materials_ready": 1}
        assert status["shortlist"][0]["candidate_id"] == CANDIDATE_ID
        assert status["shortlist"][0]["compensation"] == "$45-$55/hour"
        assert status["shortlist"][0]["quality_gaps"] == [
            "compensation range needs final review"
        ]
        assert status["shortlist"][0]["score_components"]["role_family"] == 35
    finally:
        store.close()


def test_reconciliation_uses_verified_text_and_promotes_newly_confirmed_facts(
    tmp_path: Path,
) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        write_verified_cache(
            run_dir,
            "Business analytics internship. We are unable to consider candidates who "
            "will require visa sponsorship now or in the future. Applicants must be at "
            "least 18 years old.",
        )
        unknown_profile = {
            **FORM_PROFILE,
            "availability": {
                "earliest_start_date": "2027-06-01",
                "preferred_locations": ["Austin"],
            },
            "work_authorization": {
                "legally_authorized_to_work": True,
                "require_sponsorship": None,
            },
            "eligibility": {"is_at_least_18": None},
        }
        unknown_ledger = build_fact_ledger(
            unknown_profile,
            resume_text="Truthful resume.\n",
        )
        store.persist_fact_snapshot(RUN_ID, unknown_ledger.to_dict())
        status = store.reconcile_candidate_eligibility(
            run_id=RUN_ID,
            profile=unknown_profile,
            fact_digest=unknown_ledger.digest,
        )

        assert status["candidate_counts"] == {"review_required": 1}
        reasons = json.loads(
            store.connection.execute(
                "SELECT eligibility_reasons_json FROM workflow_candidates "
                "WHERE run_id = ? AND candidate_id = ?",
                (RUN_ID, CANDIDATE_ID),
            ).fetchone()[0]
        )
        assert reasons == ["sponsorship_status_unconfirmed", "age_18_status_unconfirmed"]

        eligible_profile = {
            **unknown_profile,
            "work_authorization": {
                "legally_authorized_to_work": True,
                "require_sponsorship": False,
            },
            "eligibility": {"is_at_least_18": True},
        }
        eligible_ledger = build_fact_ledger(
            eligible_profile,
            resume_text="Truthful resume.\n",
        )
        store.persist_fact_snapshot(RUN_ID, eligible_ledger.to_dict())
        status = store.reconcile_candidate_eligibility(
            run_id=RUN_ID,
            profile=eligible_profile,
            fact_digest=eligible_ledger.digest,
        )

        assert status["candidate_counts"] == {"materials_ready": 1}
    finally:
        store.close()


def test_dry_run_cannot_claim_submission(tmp_path: Path) -> None:
    store, _ = prepared_store(tmp_path)
    try:
        request_path = store.create_dry_run_requests(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
        )[0]
        request = json.loads(request_path.read_text(encoding="utf-8"))
        response_path = tmp_path / "bad-response.json"
        write_json(
            response_path,
            {
                "schema_version": BROWSER_ACTION_SCHEMA_VERSION,
                "request_id": request["request_id"],
                "run_id": RUN_ID,
                "candidate_id": CANDIDATE_ID,
                "mode": "dry_run",
                "material_digest": request["material_digest"],
                "form_fact_digest": FORM_FACT_DIGEST,
                "status": "dry_run_verified",
                "final_submission_performed": True,
                "review_page_reached": True,
                "evidence_artifacts": [],
            },
        )
        with pytest.raises(WorkflowError, match="no final submission"):
            store.import_browser_response(request_path=request_path, input_path=response_path)
    finally:
        store.close()


def test_dry_run_packet_binds_private_fact_snapshot(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        request_path = store.create_dry_run_requests(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
        )[0]
        request = json.loads(request_path.read_text(encoding="utf-8"))
        snapshot_path = Path(request["fact_snapshot_path"])

        assert snapshot_path.parent == run_dir / "workflow-facts"
        assert snapshot_path.name == f"facts.{FORM_FACT_DIGEST}.json"
        assert snapshot_path.stat().st_mode & 0o777 == 0o600
        assert request["fact_use_policy"] == [
            "use_only_records_whose_state_is_confirmed",
            "abstain_on_unknown_rejected_or_missing_answers",
            "never_infer_screening_identity_tax_payment_or_ssn_answers",
        ]
    finally:
        store.close()


def test_exact_approval_and_confirmation_are_durable_and_one_time(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        store.create_campaign(campaign_id="summer-fall-2026", summer_target=80, fall_target=20)
        approval = store.create_approval(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
            max_submissions=1,
            campaign_id="summer-fall-2026",
            season="summer_2027",
        )
        request_path = store.create_submission_request(
            approval_id=approval["approval_id"],
            form_fact_digest=FORM_FACT_DIGEST,
        )
        assert request_path is not None
        resumed_request_path = store.create_submission_request(
            approval_id=approval["approval_id"],
            form_fact_digest=FORM_FACT_DIGEST,
        )
        assert resumed_request_path == request_path
        assert json.loads(resumed_request_path.read_text(encoding="utf-8")) == json.loads(
            request_path.read_text(encoding="utf-8")
        )

        request = json.loads(request_path.read_text(encoding="utf-8"))
        confirmation = tmp_path / "confirmation.html"
        confirmation.write_text("Application received", encoding="utf-8")
        response_path = tmp_path / "submit.response-input.json"
        write_json(
            response_path,
            {
                "schema_version": BROWSER_ACTION_SCHEMA_VERSION,
                "request_id": request["request_id"],
                "run_id": RUN_ID,
                "candidate_id": CANDIDATE_ID,
                "mode": "submit",
                "material_digest": request["material_digest"],
                "form_fact_digest": FORM_FACT_DIGEST,
                "status": "submitted_confirmed",
                "final_submission_performed": True,
                "confirmation_kind": "confirmation_page",
                "confirmation_text": "Application received",
                "evidence_artifacts": [str(confirmation)],
            },
        )
        result = store.import_browser_response(request_path=request_path, input_path=response_path)
        assert result["state"] == "submitted_confirmed"
        durable_evidence = Path(result["evidence_path"])
        assert durable_evidence.parent == run_dir / "workflow-evidence"
        assert durable_evidence.read_text(encoding="utf-8") == "Application received"
        assert durable_evidence.stat().st_mode & 0o777 == 0o600
        repeated = store.import_browser_response(
            request_path=request_path,
            input_path=response_path,
        )
        assert repeated["state"] == "submitted_confirmed"
        consumed = store.connection.execute(
            "SELECT consumed_count FROM workflow_approvals WHERE approval_id = ?",
            (approval["approval_id"],),
        ).fetchone()[0]
        assert consumed == 1
        campaign = store.campaign_status("summer-fall-2026")
        assert campaign["confirmed"] == {"summer_2027": 1, "fall_2026": 0}
        assert campaign["total_confirmed"] == 1
        assert campaign["entries"][0]["confirmation_evidence_type"] == "confirmation_page"
        assert campaign["entries"][0]["dedupe_key"] == URL.split("?")[0]
        assert (
            store.create_submission_request(
                approval_id=approval["approval_id"],
                form_fact_digest=FORM_FACT_DIGEST,
            )
            is None
        )

        with pytest.raises(WorkflowError, match="already has submission state"):
            store.create_approval(
                run_id=RUN_ID,
                candidate_ids=[CANDIDATE_ID],
                form_fact_digest=FORM_FACT_DIGEST,
                max_submissions=1,
            )
    finally:
        store.close()


def test_submission_request_authorizes_only_approval_bound_model_interventions(
    tmp_path: Path,
) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        confirmation = "I confirm the SMBC applicant certification and privacy-policy agreement."
        policy = BrowserInterventionPolicy.create(
            allow_account_creation=True,
            allow_email_otp=True,
            applicant_confirmations=(confirmation,),
        )
        approval = store.create_approval(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
            max_submissions=1,
            action_policy=policy,
        )

        request_path = store.create_submission_request(
            approval_id=approval["approval_id"],
            form_fact_digest=FORM_FACT_DIGEST,
        )
        assert request_path is not None
        request = json.loads(request_path.read_text(encoding="utf-8"))

        assert request["action_policy"] == policy.to_dict()
        assert request["action_policy"]["credential_tool"] == {
            "provider": "google_password_manager",
            "interface": "chrome_inline_password_manager_ui",
            "allowed_operations": [
                "autofill_existing_login",
                "generate_and_save_new_password",
            ],
            "secret_access": "browser_only_never_model_or_response",
            "prompt_policy": "never_ask_applicant_for_authentication",
            "unavailable_behavior": "return_structured_blocker_without_prompting",
            "completion_evidence": (
                "password_fields_populated_account_continuation_activated_and_gate_cleared"
            ),
        }
        assert request["action_policy"]["authentication_prompt_policy"] == (
            "never_ask_applicant"
        )
        assert request["action_policy"]["authentication_failure_policy"] == (
            "return_structured_blocker"
        )
        assert "sign_in_with_browser_managed_credentials_without_export" in request["allowed_actions"]
        assert "dismiss_non_permission_browser_or_extension_popups" in request["allowed_actions"]
        assert "create_job_site_account_with_password_manager_generated_password_and_continue" in request["allowed_actions"]
        assert "retrieve_current_job_site_email_otp_read_only" in request["allowed_actions"]
        assert "enter_and_verify_current_job_site_email_otp_once" in request["allowed_actions"]
        assert "accept_exactly_confirmed_certification_or_privacy_terms" in request["allowed_actions"]
        assert "read_export_log_or_persist_credentials" in request["forbidden_actions"]
        assert "complete_passkey_authenticator_sms_or_other_non_email_mfa" in request["forbidden_actions"]
        assert "solve_captcha" in request["forbidden_actions"]
        assert request["action_policy"]["applicant_confirmations"] == [
            {
                "text": confirmation,
                "sha256": hashlib.sha256(confirmation.encode("utf-8")).hexdigest(),
            }
        ]
        assert store.approval_status(approval["approval_id"])["action_policy"] == policy.to_dict()
        policy.validate_response(
            {
                "performed_interventions": [
                    "create_job_site_account_with_password_manager_generated_password_and_continue",
                    "retrieve_current_job_site_email_otp_read_only",
                    "enter_and_verify_current_job_site_email_otp_once",
                    "accept_exactly_confirmed_certification_or_privacy_terms",
                ],
                "accepted_confirmation_sha256": [
                    hashlib.sha256(confirmation.encode("utf-8")).hexdigest()
                ],
                "account_creation_evidence": {
                    "provider": "google_password_manager",
                    "password_fields_populated_without_reading": True,
                    "account_continuation_activated": True,
                    "account_gate_cleared": True,
                },
            },
            mode="submit",
        )
    finally:
        store.close()


def test_application_handoff_defaults_to_noninteractive_google_auth() -> None:
    policy = BrowserInterventionPolicy.for_application_handoff()

    assert policy.account_creation is True
    assert policy.email_otp is True
    assert policy.credential_provider == "google_password_manager"
    assert policy.credential_tool["allowed_operations"] == [
        "autofill_existing_login",
        "generate_and_save_new_password",
    ]
    assert "ask_applicant_for_password_otp_or_authentication_takeover" in (
        policy.forbidden_actions(mode="dry_run")
    )
    assert any(
        "Do not ask the applicant" in rule
        for rule in policy.handling_rules(mode="dry_run")
    )


def test_application_handoff_auth_can_be_disabled_and_rejects_onepassword() -> None:
    disabled = BrowserInterventionPolicy.for_application_handoff(
        autonomous_auth=False
    )
    assert disabled.account_creation is False
    assert disabled.email_otp is False
    assert disabled.credential_tool["allowed_operations"] == [
        "autofill_existing_login"
    ]
    with pytest.raises(ValueError, match="onepassword is deprecated"):
        BrowserInterventionPolicy.for_application_handoff(
            credential_provider="onepassword"
        )


def test_authentication_blocker_is_structured_and_never_a_prompt() -> None:
    policy = BrowserInterventionPolicy.for_application_handoff()

    policy.validate_response(
        {
            "status": "blocked",
            "auth_blocker_code": "human_only_authentication_required",
        },
        mode="dry_run",
    )
    with pytest.raises(ValueError, match="invalid authentication blocker"):
        policy.validate_response(
            {"status": "blocked", "auth_blocker_code": "please_ask_the_user"},
            mode="dry_run",
        )


def test_account_creation_cannot_be_reported_without_completion_evidence() -> None:
    policy = BrowserInterventionPolicy.for_application_handoff()

    with pytest.raises(ValueError, match="exact value-free evidence"):
        policy.validate_response(
            {
                "status": "dry_run_verified",
                "performed_interventions": [
                    "create_job_site_account_with_password_manager_generated_password_and_continue"
                ],
            },
            mode="dry_run",
        )


def test_default_submission_policy_keeps_unapproved_sensitive_gates_forbidden(
    tmp_path: Path,
) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        approval = store.create_approval(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
            max_submissions=1,
        )
        request_path = store.create_submission_request(
            approval_id=approval["approval_id"],
            form_fact_digest=FORM_FACT_DIGEST,
        )
        assert request_path is not None
        request = json.loads(request_path.read_text(encoding="utf-8"))

        assert "sign_in_with_browser_managed_credentials_without_export" in request["allowed_actions"]
        assert "dismiss_non_permission_browser_or_extension_popups" in request["allowed_actions"]
        assert "create_account" in request["forbidden_actions"]
        assert "retrieve_or_enter_email_otp" in request["forbidden_actions"]
        assert "accept_certification_privacy_or_other_legal_terms" in request["forbidden_actions"]
        assert not request["action_policy"]["account_creation"]
        assert not request["action_policy"]["email_otp"]
        assert request["action_policy"]["applicant_confirmations"] == []
    finally:
        store.close()


def test_dry_run_can_authorize_account_and_email_otp_without_submission(
    tmp_path: Path,
) -> None:
    store, _run_dir = prepared_store(tmp_path)
    try:
        policy = BrowserInterventionPolicy.create(
            allow_account_creation=True,
            allow_email_otp=True,
        )
        request_path = store.create_dry_run_requests(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
            action_policy=policy,
        )[0]
        request = json.loads(request_path.read_text(encoding="utf-8"))

        assert request["action_policy"] == policy.to_dict()
        assert "create_job_site_account_with_password_manager_generated_password_and_continue" in request["allowed_actions"]
        assert "retrieve_current_job_site_email_otp_read_only" in request["allowed_actions"]
        assert "submit_application" in request["forbidden_actions"]
        assert "accept_certification_privacy_or_other_legal_terms" in request["forbidden_actions"]
    finally:
        store.close()


def test_browser_response_rejects_an_unapproved_intervention(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        approval = store.create_approval(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
            max_submissions=1,
        )
        request_path = store.create_submission_request(
            approval_id=approval["approval_id"],
            form_fact_digest=FORM_FACT_DIGEST,
        )
        assert request_path is not None
        request = json.loads(request_path.read_text(encoding="utf-8"))
        response_path = tmp_path / "unauthorized-intervention.response.json"
        write_json(
            response_path,
            {
                "schema_version": request["schema_version"],
                "request_id": request["request_id"],
                "run_id": RUN_ID,
                "candidate_id": CANDIDATE_ID,
                "mode": "submit",
                "material_digest": request["material_digest"],
                "form_fact_digest": FORM_FACT_DIGEST,
                "status": "blocked",
                "final_submission_performed": False,
                "performed_interventions": [
                    "enter_and_verify_current_job_site_email_otp_once"
                ],
                "evidence_artifacts": [],
            },
        )

        with pytest.raises(WorkflowError, match="unapproved browser intervention"):
            store.import_browser_response(
                request_path=request_path,
                input_path=response_path,
            )
    finally:
        store.close()


def test_browser_request_cannot_self_authorize_email_otp(tmp_path: Path) -> None:
    store, _run_dir = prepared_store(tmp_path)
    try:
        request_path = store.create_dry_run_requests(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
        )[0]
        request = json.loads(request_path.read_text(encoding="utf-8"))
        tampered_policy = BrowserInterventionPolicy.create(allow_email_otp=True)
        request["action_policy"] = tampered_policy.to_dict()
        request["allowed_actions"] = [
            "navigate_visible_chrome",
            "fill_confirmed_fields",
            "upload_bound_materials",
            "reach_review_page",
            "capture_local_evidence",
            *tampered_policy.allowed_interventions(mode="dry_run"),
        ]
        request["forbidden_actions"] = [
            "submit_application",
            *tampered_policy.forbidden_actions(mode="dry_run"),
        ]
        request["intervention_rules"] = list(
            tampered_policy.handling_rules(mode="dry_run")
        )
        write_json(request_path, request)
        response_path = tmp_path / "tampered-policy.response.json"
        write_json(
            response_path,
            {
                "schema_version": request["schema_version"],
                "request_id": request["request_id"],
                "run_id": RUN_ID,
                "candidate_id": CANDIDATE_ID,
                "mode": "dry_run",
                "material_digest": request["material_digest"],
                "form_fact_digest": FORM_FACT_DIGEST,
                "status": "blocked",
                "final_submission_performed": False,
                "evidence_artifacts": [],
            },
        )

        with pytest.raises(WorkflowError, match="action policy binding mismatch"):
            store.import_browser_response(
                request_path=request_path,
                input_path=response_path,
            )
    finally:
        store.close()


def test_legacy_v1_browser_request_remains_importable(tmp_path: Path) -> None:
    store, _run_dir = prepared_store(tmp_path)
    try:
        request_path = store.create_dry_run_requests(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
        )[0]
        request = json.loads(request_path.read_text(encoding="utf-8"))
        request["schema_version"] = "applypilot-browser-action-v1"
        for key in (
            "action_policy",
            "intervention_rules",
            "response_requirements",
        ):
            request.pop(key)
        request["allowed_actions"] = [
            "navigate_visible_chrome",
            "fill_confirmed_fields",
            "upload_bound_materials",
            "reach_review_page",
            "capture_local_evidence",
        ]
        request["forbidden_actions"] = [
            "submit_application",
            "create_account",
            "send_email",
            "solve_captcha",
            "complete_mfa",
            "provide_identity_tax_payment_or_ssn_data",
        ]
        write_json(request_path, request)
        evidence = tmp_path / "legacy-v1.png"
        evidence.write_bytes(b"legacy evidence")
        response_path = tmp_path / "legacy-v1.response.json"
        write_json(
            response_path,
            {
                "schema_version": "applypilot-browser-action-v1",
                "request_id": request["request_id"],
                "run_id": RUN_ID,
                "candidate_id": CANDIDATE_ID,
                "mode": "dry_run",
                "material_digest": request["material_digest"],
                "form_fact_digest": FORM_FACT_DIGEST,
                "status": "dry_run_verified",
                "final_submission_performed": False,
                "review_page_reached": True,
                "evidence_artifacts": [str(evidence)],
            },
        )

        result = store.import_browser_response(
            request_path=request_path,
            input_path=response_path,
        )
        assert result["state"] == "dry_run_ready"
    finally:
        store.close()


def test_campaign_replacement_is_durable_and_does_not_count_as_submitted(tmp_path: Path) -> None:
    store, _ = prepared_store(tmp_path)
    try:
        store.create_campaign(campaign_id="replacement-ledger", summer_target=80, fall_target=20)

        campaign = store.record_campaign_replacement(
            campaign_id="replacement-ledger",
            run_id=RUN_ID,
            candidate_id=CANDIDATE_ID,
            season="summer_2027",
            category="blocked",
            reason="required transcript is absent from the verified profile",
        )

        assert campaign["confirmed"] == {"summer_2027": 0, "fall_2026": 0}
        assert campaign["total_confirmed"] == 0
        assert campaign["failed_or_blocked"] == 1
        assert campaign["duplicate"] == 0
        assert campaign["replacement_needed"] == 1
        assert campaign["entries"] == []
        assert campaign["replacements"][0]["official_application_url"] == URL.split("?")[0]
        assert campaign["replacements"][0]["category"] == "blocked"

        repeated = store.record_campaign_replacement(
            campaign_id="replacement-ledger",
            run_id=RUN_ID,
            candidate_id=CANDIDATE_ID,
            season="summer_2027",
            category="blocked",
            reason="required transcript is absent from the verified profile",
        )
        assert repeated["replacement_needed"] == 1
    finally:
        store.close()


def test_ambiguous_submission_is_terminal_and_not_retried(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        approval = store.create_approval(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
            max_submissions=1,
        )
        request_path = store.create_submission_request(
            approval_id=approval["approval_id"],
            form_fact_digest=FORM_FACT_DIGEST,
        )
        assert request_path is not None
        request = json.loads(request_path.read_text(encoding="utf-8"))
        evidence = tmp_path / "ambiguous.png"
        evidence.write_bytes(b"ambiguous state")
        response_path = tmp_path / "ambiguous.response.json"
        write_json(
            response_path,
            {
                "schema_version": BROWSER_ACTION_SCHEMA_VERSION,
                "request_id": request["request_id"],
                "run_id": RUN_ID,
                "candidate_id": CANDIDATE_ID,
                "mode": "submit",
                "material_digest": request["material_digest"],
                "form_fact_digest": FORM_FACT_DIGEST,
                "status": "submitted_unconfirmed",
                "final_submission_performed": True,
                "evidence_artifacts": [str(evidence)],
            },
        )
        result = store.import_browser_response(request_path=request_path, input_path=response_path)
        assert result["state"] == "submitted_unconfirmed"
        assert (
            store.create_submission_request(
                approval_id=approval["approval_id"],
                form_fact_digest=FORM_FACT_DIGEST,
            )
            is None
        )
    finally:
        store.close()


def test_submission_request_rejects_fact_drift_after_approval(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        approval = store.create_approval(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
            max_submissions=1,
        )
        store.persist_fact_snapshot(RUN_ID, OTHER_FACT_LEDGER.to_dict())

        with pytest.raises(WorkflowError, match="approved candidate changed"):
            store.create_submission_request(
                approval_id=approval["approval_id"],
                form_fact_digest=OTHER_FACT_LEDGER.digest,
            )
    finally:
        store.close()


def test_approval_fails_when_form_facts_changed_after_dry_run(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        store.persist_fact_snapshot(RUN_ID, OTHER_FACT_LEDGER.to_dict())

        with pytest.raises(WorkflowError, match="form facts changed"):
            store.create_approval(
                run_id=RUN_ID,
                candidate_ids=[CANDIDATE_ID],
                form_fact_digest=OTHER_FACT_LEDGER.digest,
                max_submissions=1,
            )
    finally:
        store.close()


def test_approval_fails_when_reviewed_material_changed(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        (run_dir / CANDIDATE_ID / "cover.md").write_text(
            "Changed after review.\n",
            encoding="utf-8",
        )

        with pytest.raises(WorkflowError, match="materials changed"):
            store.create_approval(
                run_id=RUN_ID,
                candidate_ids=[CANDIDATE_ID],
                form_fact_digest=FORM_FACT_DIGEST,
                max_submissions=1,
            )
    finally:
        store.close()


def test_tampered_browser_request_is_rejected(tmp_path: Path) -> None:
    store, _ = prepared_store(tmp_path)
    try:
        request_path = store.create_dry_run_requests(
            run_id=RUN_ID,
            candidate_ids=[CANDIDATE_ID],
            form_fact_digest=FORM_FACT_DIGEST,
        )[0]
        request = json.loads(request_path.read_text(encoding="utf-8"))
        request["official_url"] = "https://jobs.example.com/different"
        write_json(request_path, request)
        response_path = tmp_path / "unused-response.json"
        write_json(response_path, {})

        with pytest.raises(WorkflowError, match="URL binding"):
            store.import_browser_response(
                request_path=request_path,
                input_path=response_path,
            )
    finally:
        store.close()


def test_legacy_applied_row_blocks_new_approval(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    try:
        dry_run_candidate(store, run_dir, tmp_path)
        legacy = sqlite3.connect(tmp_path / "applypilot.db")
        legacy.execute(
            "CREATE TABLE jobs(url TEXT, application_url TEXT, apply_status TEXT, applied_at TEXT)"
        )
        legacy.execute(
            "INSERT INTO jobs VALUES(?, '', 'applied', '2026-07-15T00:00:00+00:00')",
            (URL.split("?")[0],),
        )
        legacy.commit()
        legacy.close()

        with pytest.raises(WorkflowError, match="legacy submission state applied"):
            store.create_approval(
                run_id=RUN_ID,
                candidate_ids=[CANDIDATE_ID],
                form_fact_digest=FORM_FACT_DIGEST,
                max_submissions=1,
            )
    finally:
        store.close()


def test_private_candidate_urls_are_rejected() -> None:
    with pytest.raises(WorkflowError, match="private address"):
        canonicalize_url("http://127.0.0.1/apply")
    with pytest.raises(WorkflowError, match="public HTTP"):
        canonicalize_url("https://user:secret@jobs.example.com/apply")


def test_copilot_plan_is_bound_to_approval_and_changed_plan_cannot_execute(tmp_path):
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.copilot.service import write_private_json
    from applypilot.profile_v2 import ProfileV2
    from applypilot.autofill import FieldState
    store, run_dir = prepared_store(tmp_path)
    assistant = FormAssistant()
    field = FieldState('email', URL, '#email', 'input', 'email', 'Email', True)
    profile = ProfileV2.model_validate({'contact': {'email': 'example@example.test'}})
    plan = assistant.plan([field], profile, JobContext(URL, 'Example', 'Intern'), source_fact_digest=FORM_FACT_LEDGER.digest)
    path = run_dir / 'copilot' / f'{CANDIDATE_ID}.plan.json'
    write_private_json(path, plan.to_dict())
    dry_run_candidate(store, run_dir, tmp_path)
    approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_LEDGER.digest, max_submissions=1)
    assert approval['bindings'][CANDIDATE_ID]['copilot_plan_digest'] == plan.to_dict()['sha256']
    profile.contact.email = 'changed@example.test'
    changed = assistant.plan([field], profile, plan.job, source_fact_digest=FORM_FACT_LEDGER.digest)
    write_private_json(path, changed.to_dict())
    with pytest.raises(WorkflowError, match='form plan changed'):
        store.create_submission_request(approval_id=approval['approval_id'], form_fact_digest=FORM_FACT_LEDGER.digest)
    store.close()


def test_unresolved_required_copilot_field_blocks_all_approval_routes(tmp_path):
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.copilot.service import write_private_json
    from applypilot.profile_v2 import ProfileV2
    from applypilot.autofill import FieldState
    store, run_dir = prepared_store(tmp_path)
    dry_run_candidate(store, run_dir, tmp_path)
    field = FieldState('sponsor', URL, '#sponsor', 'select', 'select-one', 'Will you require sponsorship?', True, ('Yes', 'No'))
    plan = FormAssistant().plan([field], ProfileV2(), JobContext(URL, 'Example', 'Intern'), source_fact_digest=FORM_FACT_LEDGER.digest)
    write_private_json(run_dir / 'copilot' / f'{CANDIDATE_ID}.plan.json', plan.to_dict())
    with pytest.raises(WorkflowError, match='still need review'):
        store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_LEDGER.digest, max_submissions=1)
    store.close()


def test_new_plan_after_browser_review_requires_a_fresh_review(tmp_path):
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    from applypilot.autofill import FieldState
    store, run_dir = prepared_store(tmp_path)
    dry_run_candidate(store, run_dir, tmp_path)
    plan = FormAssistant().plan([FieldState('email', URL, '#email', 'input', 'email', 'Email', True)],
                               ProfileV2.model_validate({'contact': {'email':'example@example.test'}}),
                               JobContext(URL, 'Example', 'Intern'), source_fact_digest=FORM_FACT_DIGEST)
    store.save_copilot_plan(RUN_ID, CANDIDATE_ID, plan.to_dict())
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)['state'] == 'materials_ready'
    with pytest.raises(WorkflowError, match='lacks a verified dry-run'):
        store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    dry_run_candidate(store, run_dir, tmp_path)
    approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    request = json.loads(store.create_submission_request(approval_id=approval['approval_id'], form_fact_digest=FORM_FACT_DIGEST).read_text())
    assert request['copilot_plan_digest'] == plan.to_dict()['sha256']
    store.close()


def test_pending_response_cannot_be_relabelled_as_a_new_form_plan(tmp_path):
    from applypilot.autofill import FieldState
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    store, run_dir = prepared_store(tmp_path)
    assistant = FormAssistant()
    profile = ProfileV2.model_validate({'contact': {'email':'one@example.test'}})
    field = FieldState('email', URL, '#email', 'input', 'email', 'Email', True)
    job = JobContext(URL, 'Example', 'Intern')
    plan = assistant.plan([field], profile, job, source_fact_digest=FORM_FACT_DIGEST)
    store.save_copilot_plan(RUN_ID, CANDIDATE_ID, plan.to_dict())
    request_path = store.create_dry_run_requests(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST)[0]
    old = json.loads(request_path.read_text())
    profile.contact.email = 'two@example.test'
    changed = assistant.plan([field], profile, job, source_fact_digest=FORM_FACT_DIGEST)
    store.save_copilot_plan(RUN_ID, CANDIDATE_ID, changed.to_dict())
    store.create_dry_run_requests(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST)
    new = json.loads(request_path.read_text())
    assert new['request_id'] != old['request_id']
    evidence = tmp_path/'pending.png'
    evidence.write_bytes(b'synthetic evidence')
    response = {key:old[key] for key in ['schema_version','request_id','run_id','candidate_id','mode','material_digest','form_fact_digest','copilot_plan_digest']}
    response.update(status='dry_run_verified', final_submission_performed=False, review_page_reached=True, evidence_artifacts=[str(evidence)])
    path = tmp_path/'old-response.json'
    write_json(path,response)
    with pytest.raises(WorkflowError, match='request_id binding mismatch'):
        store.import_browser_response(request_path=request_path,input_path=path)
    response['request_id'] = new['request_id']
    write_json(path,response)
    with pytest.raises(WorkflowError, match='form-plan binding mismatch'):
        store.import_browser_response(request_path=request_path,input_path=path)
    store.close()


def test_cli_explicit_check_resolves_a_standalone_required_checkbox(tmp_path, monkeypatch):
    from typer.testing import CliRunner
    from applypilot import config, cli
    from applypilot.answers import AnswerBank
    from applypilot.autofill import FieldState
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    store, run_dir = prepared_store(tmp_path)
    field = FieldState('certify', URL, '#certify', 'input', 'checkbox', 'I certify this statement', True)
    job = JobContext(URL,'Example','Intern')
    plan = FormAssistant().plan([field], ProfileV2(), job, source_fact_digest=FORM_FACT_DIGEST)
    store.save_copilot_plan(RUN_ID,CANDIDATE_ID,plan.to_dict())
    monkeypatch.setattr(config,'APP_DIR',tmp_path)
    monkeypatch.setattr(cli,'_bootstrap_config_only',lambda:None)
    result = CliRunner().invoke(cli.app,['copilot','answer','--run-id',RUN_ID,'--candidate',CANDIDATE_ID,'--field-id','certify','--check'])
    assert result.exit_code == 0, result.output
    updated = FormAssistant(answer_bank=AnswerBank(tmp_path/'answers.json')).plan([field],ProfileV2(),job,source_fact_digest=FORM_FACT_DIGEST)
    assert updated.fields[0].state == 'held_for_approval'
    assert updated.fields[0].value is None
    assert updated.to_dict()['required_unresolved'] == ['certify']
    store.close()


def history_submission_packet(store: WorkflowStore, run_dir: Path, tmp_path: Path) -> tuple[dict, Path, Path]:
    """Create a synthetic approved request and local response, never a browser action."""
    dry_run_candidate(store, run_dir, tmp_path)
    approval = store.create_approval(
        run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1,
    )
    request_path = store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    assert request_path is not None
    request = json.loads(request_path.read_text())
    evidence = tmp_path / "synthetic-receipt.html"
    evidence.write_text("Synthetic receipt for this exact offline test")
    response = {key: request[key] for key in (
        "schema_version", "request_id", "run_id", "candidate_id", "mode", "material_digest", "form_fact_digest",
    )}
    if request.get("copilot_plan_digest"):
        response["copilot_plan_digest"] = request["copilot_plan_digest"]
    response.update(
        status="submitted_confirmed", final_submission_performed=True, confirmation_kind="ats_receipt",
        confirmation_text="Synthetic exact-attempt receipt", evidence_artifacts=[str(evidence)],
    )
    response_path = tmp_path / "synthetic-receipt.response.json"
    write_json(response_path, response)
    return approval, request_path, response_path


def test_canonical_receipt_survives_crash_and_tracker_failure(tmp_path: Path, monkeypatch) -> None:
    from applypilot.tracker import ApplicationRecord, ApplicationTracker, DocumentVersion

    store, run_dir = prepared_store(tmp_path)
    approval, request, response = history_submission_packet(store, run_dir, tmp_path)
    store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
    outcome = store.import_browser_response(request_path=request, input_path=response)
    identity = outcome["posting_id"]
    receipt = outcome["attempts"][0]
    assert outcome["stage"] == "ats_confirmed"
    store.close()  # Crash/restart before any tracker delivery.

    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    with WorkflowStore(tmp_path / "workflow.sqlite3") as reopened:
        assert reopened.candidate_status(RUN_ID, CANDIDATE_ID)["attempts"] == [receipt]
        apply = tracker._apply_workflow_projection

        def interrupted(*args) -> None:
            apply(*args)
            raise OSError("synthetic tracker failure")

        with monkeypatch.context() as patch:
            patch.setattr(tracker, "_apply_workflow_projection", interrupted)
            with pytest.raises(OSError, match="tracker failure"):
                reopened.project_tracker(tracker)
        assert reopened.candidate_status(RUN_ID, CANDIDATE_ID)["stage"] == "ats_confirmed"
        assert tracker.list() == []
        assert reopened.project_tracker(tracker)["projected_events"] > 0
        projected = tracker.get(identity)
        assert projected["stage"] == "ats_confirmed" and projected["has_ats_receipt"] is True
        assert projected["current_status"] == "drafted"
        assert projected["submission_snapshots"] == []  # Never fabricate a manual sent payload.
        assert projected["attempts"][0]["attempt_id"] == receipt["attempt_id"]
        tracker.record(ApplicationRecord(
            employer="Example", role="Business Analytics Intern", requisition_id="123", canonical_url=URL,
            documents=(DocumentVersion("resume", "late-draft"),),
        ))
        assert tracker.get(identity)["stage"] == "ats_confirmed"
        assert tracker.get(identity)["attempts"] == projected["attempts"]
        reopened.import_browser_response(request_path=request, input_path=response)
        assert reopened.project_tracker(tracker)["projected_events"] == 0
        assert reopened.approval_status(approval["approval_id"])["consumed_count"] == 1
        assert len(tracker.get(identity)["attempts"]) == 1
        reopened.sync_batch_result(run_dir=run_dir, result={"run_id": RUN_ID, "discoveries": [{
            "candidate_id": "late-draft", "company": "Example", "title": "Business Analytics Intern",
            "official_url": URL, "requisition_id": "123",
        }]})
        late = reopened.candidate_history(RUN_ID, "late-draft")
        assert late["stage"] == "ats_confirmed" and late["attempts"][0]["attempt_id"] == receipt["attempt_id"]
        assert late["attempts"][0]["candidate_id"] == CANDIDATE_ID
        assert any(item["candidate_id"] == CANDIDATE_ID for item in late["history"])
        reopened.project_tracker(tracker)
        assert len(tracker.get(identity)["attempts"]) == 1


def test_reserved_attempted_unconfirmed_and_receipt_are_distinct(tmp_path: Path) -> None:
    from applypilot.tracker import ApplicationTracker

    store, run_dir = prepared_store(tmp_path)
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["stage"] == "preparing"
    approval, request, response = history_submission_packet(store, run_dir, tmp_path)
    reserved = store.candidate_status(RUN_ID, CANDIDATE_ID)
    assert reserved["stage"] == "filled" and reserved["attempts"][0]["status"] == "reserved"
    acknowledged = store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
    assert acknowledged["stage"] == "attempted"
    store.close()
    with WorkflowStore(tmp_path / "workflow.sqlite3") as reopened:
        with pytest.raises(WorkflowError, match="acknowledged"):
            reopened.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
        with pytest.raises(WorkflowError, match="acknowledged"):
            reopened.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
        tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
        reopened.project_tracker(tracker)
        assert tracker.list()[0]["stage"] == "attempted" and tracker.list()[0]["has_ats_receipt"] is False
        payload = json.loads(response.read_text())
        payload.update(status="submitted_unconfirmed", confirmation_kind="", confirmation_text="")
        write_json(response, payload)
        assert reopened.import_browser_response(request_path=request, input_path=response)["stage"] == "unconfirmed"
        reopened.project_tracker(tracker)
        assert tracker.list()[0]["stage"] == "unconfirmed" and tracker.list()[0]["has_ats_receipt"] is False
        assert reopened.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST) is None


def test_changed_duplicate_receipt_is_an_explicit_conflict(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    _, request, response = history_submission_packet(store, run_dir, tmp_path)
    store.import_browser_response(request_path=request, input_path=response)
    retained = store.candidate_history(RUN_ID, CANDIDATE_ID)
    payload = json.loads(response.read_text())
    payload["confirmation_text"] = "Different purported receipt for an already finalized attempt"
    write_json(response, payload)
    with pytest.raises(WorkflowError, match="immutable receipt"):
        store.import_browser_response(request_path=request, input_path=response)
    assert store.candidate_history(RUN_ID, CANDIDATE_ID) == retained
    store.close()


def test_stale_thank_you_without_final_action_cannot_make_receipt(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    _, request, response = history_submission_packet(store, run_dir, tmp_path)
    payload = json.loads(response.read_text())
    payload["final_submission_performed"] = False
    write_json(response, payload)
    with pytest.raises(WorkflowError, match="performed final action"):
        store.import_browser_response(request_path=request, input_path=response)
    result = store.candidate_status(RUN_ID, CANDIDATE_ID)
    assert result["stage"] == "filled" and result["attempts"][0]["receipt_digest"] == ""
    store.close()


def test_explicit_legacy_requisition_correction_invalidates_unreserved_review(tmp_path: Path) -> None:
    from applypilot.autofill import FieldState
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    from applypilot.tracker import ApplicationTracker

    store, run_dir = prepared_store(tmp_path)
    plan = FormAssistant().plan(
        [FieldState("email", URL, "#email", "input", "email", "Email", True)],
        ProfileV2.model_validate({"contact": {"email": "synthetic@example.test"}}),
        JobContext(URL, "Example", "Business Analytics Intern", requisition_id="123"), source_fact_digest=FORM_FACT_DIGEST,
    )
    store.save_copilot_plan(RUN_ID, CANDIDATE_ID, plan.to_dict())
    dry_run_candidate(store, run_dir, tmp_path)
    approval = store.create_approval(
        run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1,
    )
    old = store.candidate_history(RUN_ID, CANDIDATE_ID)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    store.project_tracker(tracker)
    with pytest.raises(WorkflowError, match="exact old ID"):
        store.correct_legacy_requisition(run_id=RUN_ID, candidate_id=CANDIDATE_ID, legacy_requisition_id="wrong", requisition_id="REQ-actual")
    corrected = store.correct_legacy_requisition(
        run_id=RUN_ID, candidate_id=CANDIDATE_ID, legacy_requisition_id="123", requisition_id="REQ-actual",
    )
    assert corrected["posting_id"] == old["posting_id"]
    assert corrected["requisition_id"] == "REQ-actual" and corrected["stage"] == "preparing"
    assert old["posting_id"] in corrected["posting_aliases"]
    assert corrected["attempts"][0]["bindings"] == old["attempts"][0]["bindings"]
    assert corrected["attempts"][0]["status"] == "invalidated"
    assert store.approval_status(approval["approval_id"])["status"] == "invalidated"
    with pytest.raises(WorkflowError, match="not active"):
        store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    with pytest.raises(WorkflowError, match="predates.*correction"):
        store.create_dry_run_requests(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST)
    store.project_tracker(tracker)
    assert tracker.get(old["posting_id"])["requisition_id"] == "REQ-actual"
    assert tracker.get(old["posting_id"])["attempts"][0]["bindings"]["requisition_id"] == "123"
    # A restored/new tracker may already contain the corrected public record
    # before replaying the source's older, explicitly corrected history.
    from applypilot.tracker import ApplicationRecord
    fresh = ApplicationTracker(tmp_path / "fresh-tracker.sqlite3")
    preserved_tracker_id = fresh.record(ApplicationRecord(
        employer="Example", role="Business Analytics Intern", canonical_url=URL, requisition_id="REQ-actual",
    ))
    store.project_tracker(fresh)
    assert fresh.get(old["posting_id"])["application_id"] == preserved_tracker_id
    assert fresh.get(old["posting_id"])["posting_id"] == old["posting_id"]
    assert fresh.get(old["posting_id"])["requisition_id"] == "REQ-actual"
    store.close()


def test_requisition_correction_cannot_reassign_a_reserved_or_acknowledged_attempt(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    approval, _, _ = history_submission_packet(store, run_dir, tmp_path)
    for acknowledged in (False, True):
        if acknowledged:
            store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
        retained = store.candidate_history(RUN_ID, CANDIDATE_ID)
        with pytest.raises(WorkflowError, match="reconciliation"):
            store.correct_legacy_requisition(run_id=RUN_ID, candidate_id=CANDIDATE_ID, legacy_requisition_id="123", requisition_id="other")
        assert store.candidate_history(RUN_ID, CANDIDATE_ID) == retained
    store.close()


def test_posting_metadata_survives_late_updates_without_metadata(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    metadata = {"deadline": "2027-02-01", "deadline_source": "public employer page", "publisher_id": "public-uuid"}
    store.sync_batch_result(run_dir=run_dir, result={"run_id": RUN_ID, "discoveries": [{"candidate_id": CANDIDATE_ID, "metadata": metadata}]})
    store.sync_batch_result(run_dir=run_dir, result={"run_id": RUN_ID, "discoveries": [{"candidate_id": CANDIDATE_ID, "description": "Late description"}]})
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["metadata"] == metadata
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["deadline"]["certainty"] == "unknown"
    assert store.candidate_history(RUN_ID, CANDIDATE_ID)["metadata"] == metadata
    assert store.shortlist(RUN_ID)[0]["metadata"] == metadata
    store.close()


def test_copilot_cli_round_trip_reviews_apply_navigation_and_binds_approval(tmp_path,monkeypatch):
    from typer.testing import CliRunner
    from applypilot import cli,config
    store,run_dir=prepared_store(tmp_path)
    monkeypatch.setattr(config,'APP_DIR',tmp_path)
    monkeypatch.setattr(config,'DB_PATH',tmp_path/'synthetic-tracker.sqlite3')
    monkeypatch.setattr(cli,'_bootstrap_config_only',lambda:None)
    monkeypatch.setattr(cli,'_confirmed_form_fact_snapshot',lambda *_:(FORM_FACT_DIGEST,FORM_PROFILE))
    official=URL.split('?')[0]
    application=official+'/apply'
    evidence=tmp_path/'apply-navigation.txt'
    evidence.write_text('Observed Apply navigation from '+official+' to '+application)
    snapshot=tmp_path/'form.json'
    write_json(snapshot,{'url':application,'fields':[{'field_id':'phone','frame_url':application,
        'selector':'#phone','tag':'input','control_type':'tel','label':'Phone','required':True}]})
    runner=CliRunner()
    args=['copilot','fields','--run-id',RUN_ID,'--candidate',CANDIDATE_ID,'--snapshot',str(snapshot)]
    rejected=runner.invoke(cli.app,args)
    assert rejected.exit_code!=0 and '--reviewed-application-url' in rejected.output
    result=runner.invoke(cli.app,args+['--reviewed-application-url',application,'--navigation-evidence',str(evidence)])
    assert result.exit_code==0,result.output
    plan=json.loads((run_dir/'copilot'/f'{CANDIDATE_ID}.plan.json').read_text())
    assert plan['job']['url']==official
    assert plan['application_binding']['application_url']==application
    assert plan['fields'][0]['value']=='555-0100'
    request_result=runner.invoke(cli.app,['copilot','dry-run','--run-id',RUN_ID,'--candidate',CANDIDATE_ID])
    assert request_result.exit_code==0,request_result.output
    request_path=run_dir/'workflow-handoff'/f'dry-run.{CANDIDATE_ID}.request.json'
    request=json.loads(request_path.read_text())
    assert request['action_policy']['account_creation'] is False
    assert request['action_policy']['email_otp'] is False
    review=tmp_path/'review.png'
    review.write_bytes(b'isolated synthetic browser evidence')
    response={k:request[k] for k in ['schema_version','request_id','run_id','candidate_id','mode','material_digest','form_fact_digest','copilot_plan_digest']}
    response.update(status='dry_run_verified',final_submission_performed=False,review_page_reached=True,evidence_artifacts=[str(review)])
    response_path=tmp_path/'response.json'
    write_json(response_path,response)
    forged=dict(request, copilot_plan_path=str(tmp_path/'unrelated-plan.json'))
    write_json(request_path,forged)
    with pytest.raises(WorkflowError,match='form-plan path binding mismatch'):
        store.import_browser_response(request_path=request_path,input_path=response_path)
    write_json(request_path,request)
    imported=runner.invoke(cli.app,['copilot','dry-run','--run-id',RUN_ID,'--candidate',CANDIDATE_ID,'--request',str(request_path),'--response',str(response_path)])
    assert imported.exit_code==0,imported.output
    queue=runner.invoke(cli.app,['copilot','queue','--run-id',RUN_ID])
    assert queue.exit_code==0 and 'reviewed_apply_navigation' in queue.output
    approval=runner.invoke(cli.app,['copilot','approve','--run-id',RUN_ID,'--candidate',CANDIDATE_ID,'--plan-digest',plan['sha256']])
    assert approval.exit_code==0,approval.output
    assert store.connection.execute('SELECT COUNT(*) FROM workflow_submission_registry').fetchone()[0]==0
    approval_id=store.connection.execute('SELECT approval_id FROM workflow_approvals').fetchone()[0]
    evidence.write_text('Changed navigation terms or destination')
    with pytest.raises(WorkflowError,match='navigation changed'):
        store.create_submission_request(approval_id=approval_id,form_fact_digest=FORM_FACT_DIGEST)
    store.close()


def test_copilot_execute_rejects_cross_approval_response_before_transport(tmp_path,monkeypatch):
    from typer.testing import CliRunner
    from applypilot import cli
    called=[]
    monkeypatch.setattr(cli,'execute_workflow_batch',lambda **kw:called.append(kw))
    request=tmp_path/'submit.request.json'
    response=tmp_path/'submit.response.json'
    write_json(request,{'approval_id':'other-approval','mode':'submit'})
    write_json(response,{})
    result=CliRunner().invoke(cli.app,['copilot','execute','--approval-id','reviewed-approval','--request',str(request),'--response',str(response)])
    assert result.exit_code!=0 and 'another approval' in result.output
    assert called==[]


def test_expired_confirmed_deadline_blocks_new_actions_but_retains_receipt(tmp_path: Path) -> None:
    store, run_dir = prepared_store(tmp_path)
    approval, request, response = history_submission_packet(store, run_dir, tmp_path)
    with store.connection:
        store.connection.execute("UPDATE workflow_candidates SET posting_metadata_json=? WHERE run_id=? AND candidate_id=?", (
            json.dumps({"deadline": {"kind": "DATE", "value": "2020-01-01", "certainty": "confirmed", "time_zone": ""}}),
            RUN_ID, CANDIDATE_ID))
    assert store.shortlist(RUN_ID) == []
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["next_action"] == "retain_expired_history"
    with pytest.raises(WorkflowError, match="requires review"):
        store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
    # An existing exact request may still produce a receipt after its deadline.
    assert store.import_browser_response(request_path=request, input_path=response)["state"] == "submitted_confirmed"
    assert store.candidate_history(RUN_ID, CANDIDATE_ID)["stage"] == "ats_confirmed"
    assert store.queue(RUN_ID) == []
    history = store.queue(RUN_ID, history=True)
    assert history[0]["stage"] == "ats_confirmed" and history[0]["attempts"]
    store.close()


def test_actual_copilot_begin_attempt_halts_on_restored_source_conflict(tmp_path: Path, monkeypatch) -> None:
    from typer.testing import CliRunner
    from applypilot import config, cli
    from applypilot.tracker import ApplicationTracker
    store, run_dir = prepared_store(tmp_path)
    approval, _, _ = history_submission_packet(store, run_dir, tmp_path)
    checkpoint = sqlite3.connect(tmp_path / "checkpoint.sqlite3")
    store.connection.backup(checkpoint)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    store.project_tracker(tracker)
    store.add_posting_alias(run_id=RUN_ID, candidate_id=CANDIDATE_ID, alias_url="https://careers.example.test/123")
    store.project_tracker(tracker)
    checkpoint.backup(store.connection)
    checkpoint.close()
    store.close()
    tracker.connection.close()
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    monkeypatch.setattr(cli, "_bootstrap_config_only", lambda: None)
    result = CliRunner().invoke(cli.app, ["copilot", "begin-attempt", "--approval-id", approval["approval_id"], "--candidate", CANDIDATE_ID])
    assert result.exit_code != 0
    assert "reconcile" in str(result.exception)
    with WorkflowStore(tmp_path / "workflow.sqlite3") as reopened:
        assert reopened.candidate_status(RUN_ID, CANDIDATE_ID)["attempts"][0]["status"] == "reserved"


def test_canonical_consent_choices_survive_handoff_and_reject_unapproved_grants(tmp_path: Path):
    from applypilot.autofill import FieldState
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    store, run_dir = prepared_store(tmp_path)
    row = store.shortlist(RUN_ID)[0]
    field = FieldState("certify", row["official_url"], "#certify", "input", "checkbox", "I certify this statement is true", True)
    plan = FormAssistant().plan([field], ProfileV2(), JobContext(row["official_url"], row["company"], row["title"]), source_fact_digest=FORM_FACT_DIGEST)
    store.save_copilot_plan(RUN_ID, CANDIDATE_ID, plan.to_dict())
    dry_run_candidate(store, run_dir, tmp_path)
    with pytest.raises(WorkflowError, match="every held field"):
        store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
    approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST,
        max_submissions=1, consent_choices={CANDIDATE_ID: {"certify": True}})
    assert approval["bindings"][CANDIDATE_ID]["consent_holds"] == {"certify": True}
    path = store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    packet = json.loads(path.read_text())
    assert plan.approved_hold_values(packet["consent_approval"]) == {"certify": True}
    packet["consent_approval"]["bindings"][CANDIDATE_ID]["consent_holds"]["certify"] = False
    # Validate the request directly; no browser/final action is performed.
    with pytest.raises(WorkflowError, match="consent approval binding"):
        store._validate_browser_request(request_path=path, request=packet, row=store._candidate(RUN_ID, CANDIDATE_ID))
    store.close()


def test_cli_exact_consent_choice_is_required_before_canonical_approval(tmp_path: Path, monkeypatch):
    from typer.testing import CliRunner
    from applypilot import config, cli
    from applypilot.autofill import AutofillEngine, AutofillSettings
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    store, run_dir = prepared_store(tmp_path)
    row = store.shortlist(RUN_ID)[0]
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.fulfill(status=200, content_type="text/html", body=
            '<label for="certify">I certify this information is true</label><input id="certify" type="checkbox" required>'))
        query_url = row["official_url"] + ("&" if "?" in row["official_url"] else "?") + "for=example"
        page.goto(query_url)
        field = AutofillEngine(page, AutofillSettings(dry_run=False)).discover()[0]
        browser.close()
    assert "for=example" in field.field_id
    plan = FormAssistant().plan([field], ProfileV2(), JobContext(row["official_url"], row["company"], row["title"]), source_fact_digest=FORM_FACT_DIGEST)
    store.save_copilot_plan(RUN_ID, CANDIDATE_ID, plan.to_dict())
    dry_run_candidate(store, run_dir, tmp_path)
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "synthetic-tracker.sqlite3")
    monkeypatch.setattr(cli, "_bootstrap_config_only", lambda: None)
    monkeypatch.setattr(cli, "_confirmed_form_fact_snapshot", lambda *_: (FORM_FACT_DIGEST, FORM_PROFILE))
    args = ["copilot", "approve", "--run-id", RUN_ID, "--candidate", CANDIDATE_ID, "--plan-digest", plan.to_dict()["sha256"]]
    runner = CliRunner()
    missing = runner.invoke(cli.app, args)
    assert missing.exit_code != 0 and "every held field id" in missing.output
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
    result = runner.invoke(cli.app, [*args, "--consent-choice", field.field_id + "=true"])
    assert result.exit_code == 0, result.output
    approval = json.loads(result.stdout)
    assert approval["bindings"][CANDIDATE_ID]["consent_holds"] == {field.field_id: True}
    assert approval["tracker_projection"]["pending"] is False
    assert not list(run_dir.rglob("submit.*.request.json"))
    store.close()
