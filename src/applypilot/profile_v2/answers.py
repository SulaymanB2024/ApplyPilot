# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""His one-time questionnaire: a private answers file, and a pure-code importer.

The answers file is markdown he edits himself (mode 600, in his app folder). Each answer sits on
one line: a backticked key, then ``answer:`` and the value. The importer turns the answers that
have a profile field into a private overlay beside ``profile.json``. His legacy profile is never
rewritten. The overlay is merged onto the migrated profile at load time.

It never prints a value, makes no network or model call, and reports only which fields changed.
Answers without a profile field yet stay in his file until the schema has one.

    python -m applypilot.profile_v2.answers template --out PATH   # a blank file; never overwrites
    python -m applypilot.profile_v2.answers import [--answers PATH] [--overlay PATH] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
from datetime import date
from pathlib import Path
from typing import Any, Callable, Mapping

from pydantic import ValidationError

from .models import ProfileV2

ANSWERS_NAME = "questionnaire-answers.md"
OVERLAY_NAME = "profile-answers.json"
_LINE = re.compile(r"^`(q\d\d[a-z]?\.[a-z_]+)`\s+answer:[ \t]*(.*?)\s*$")


def _text(value: str) -> str:
    return value


def _yes_no(value: str) -> bool:
    lowered = value.casefold()
    if lowered in {"yes", "y", "true", "accept", "agree"}:
        return True
    if lowered in {"no", "n", "false", "decline"}:
        return False
    raise ValueError("expected yes or no")


def _count(low: int, high: int) -> Callable[[str], int]:
    def parse(value: str) -> int:
        if not re.fullmatch(r"\d+", value) or not low <= int(value) <= high:
            raise ValueError(f"expected a whole number from {low} to {high}")
        return int(value)
    return parse


def _day(value: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise ValueError("expected a date as YYYY-MM-DD") from None


def _items(value: str) -> list[str]:
    return [item.strip() for item in value.split(";") if item.strip()]


def _disclosure(value: str) -> str:
    return "applicant_provided" if _yes_no(value) else "needs_review"


# key -> (profile path, parser). Keys not listed here stay in his file: no profile field holds them yet.
FIELDS: dict[str, tuple[str, Callable[[str], Any]]] = {
    "q05.pronouns": ("contact.pronouns", _text),
    "q06.latest_end_date": ("screening.latest_end_date", _day),
    "q07.office_days": ("screening.max_in_office_days_per_week", _count(0, 5)),
    "q08.earliest_start": ("start_date.earliest", _day),
    "q08.notice_days": ("start_date.notice_period_days", _count(0, 365)),
    "q09.heard_from_default": ("screening.referral_source", _text),
    "q11.full_program": ("screening.full_program_availability", _yes_no),
    "q12.employers": ("screening.previous_employers", _items),
    "q12.internship_count": ("screening.prior_internships", _count(0, 50)),
    "q17.privacy": ("standing.consents.privacy_acknowledgement", _yes_no),
    "q17a.arbitration": ("standing.consents.arbitration", _yes_no),
    "q18.recording": ("standing.consents.recording_consent", _yes_no),
    "q19.opt_ins": ("standing.consents.marketing_opt_in", _yes_no),
    "q21.anything_else": ("standing.additional_information", _text),
    "q22.destinations": ("relocation.destinations", _items),
    "q22.remote_preference": ("relocation.remote_preference", _text),
    "q25.name_pronunciation": ("contact.name_pronunciation", _text),
    "q32.non_compete": ("screening.bound_by_restrictive_agreement", _yes_no),
    "q32.may_contact_employer": ("screening.may_contact_current_employer", _yes_no),
    "q33.holds_clearance": ("screening.holds_security_clearance", _yes_no),
    "q33.eligible_clearance": ("screening.eligible_for_security_clearance", _yes_no),
    "q35.citizenships": ("screening.citizenships", _items),
    "q35.permanent_residencies": ("screening.permanent_residencies", _items),
    "q36.timezone": ("screening.timezone", _text),
    "q36.languages": ("screening.languages", _items),
    "q37.salary_expectation": ("salary.expectation", _text),
    "q37.give_salary": ("salary.disclosure", _disclosure),
}

TEMPLATE = """# Your ApplyPilot questionnaire answers (private)

This file stays on this Mac. Only you edit it. The importer reads it with plain code: no model and
no network. It shows you only which profile fields changed, never the values.
When you've finished, run this in Terminal (it prints only which fields changed):
    "$HOME/Library/Application Support/applypilot/assist-venv/bin/python" -m applypilot.profile_v2.answers import

How to answer: write after `answer:` on the same line. Leave it empty to skip that question.
- Yes/no questions take `yes` or `no`.
- Dates are YYYY-MM-DD.
- Lists are separated with `;`.

Already in your profile, nothing to do unless it changed: name and preferred name, contact details and
address, education (school, degree, graduation, GPA), work authorization and sponsorship, relocation
willingness, the decline for gender, race or ethnicity, veteran and disability, 18 or older, minimum hourly
pay, and your skills.

## Part 1: the 15 that matter most

1. Essay templates (why this company, why this internship, what you want to learn, a relevant project,
   a challenge, strengths, AI use, the future). ApplyPilot drafts them from your résumé for you to edit,
   following your standing copy rules. Any notes for those drafts:
`q01.essays` answer:
2. A standing yes to job terms the posting states: the pay, the schedule (Saturdays too), contract or
   unpaid days, "can perform the essential functions with or without accommodation". Answer `yes`, or
   `ask` for each job. ("I meet the listed qualifications" is never covered: ApplyPilot drafts that per
   job and holds it for you.)
`q02.job_terms` answer:
3. Skills and domains: for each, yes or no and years (shipped production software, built AI agents, ML
   libraries, customer accounts managed, sales, procedure-heavy operations, anything else). Use `;` between items.
`q03.skills` answer:
4. Give your GPA when a form marks it optional (yes/no)? Test scores (SAT, ACT, GRE), or `n/a`.
`q04.gpa_when_optional` answer:
`q04.test_scores` answer:
5. Pronouns to give (leave empty for none).
`q05.pronouns` answer:
6. Hours per week; weekday schedule; latest end date for a summer internship; planned time off; part-time.
`q06.hours_per_week` answer:
`q06.schedule` answer:
`q06.latest_end_date` answer:
`q06.time_off` answer:
7. Most days a week you can be in an office (0 to 5).
`q07.office_days` answer:
8. Earliest start date (YYYY-MM-DD), and notice period in days if you're employed.
`q08.earliest_start` answer:
`q08.notice_days` answer:
9. How you usually find postings. This is used only when your spreadsheet row doesn't say where you found the job.
`q09.heard_from_default` answer:
10. When a form asks which office: your cities in order, or `any`.
`q10.office_order` answer:
11. Terms you're available for (Summer 2027, co-op lengths); available for the full program (yes/no);
    does the internship count for academic credit.
`q11.terms` answer:
`q11.full_program` answer:
`q11.for_credit` answer:
12. Past employers and internships (`;` between them), how many internships, employed now (yes/no).
`q12.employers` answer:
`q12.internship_count` answer:
`q12.employed_now` answer:
13. Current class year; enrolled during the internship; returning to school after.
`q13.class_year` answer:
14. Memberships and programs: scholarships, fellowships, engineering organisations, athletics (or `none`).
`q14.affiliations` answer:
15. Self-identification beyond the four already set to decline: `decline` or your answer for each.
`q15.lgbtq` answer:
`q15.age_range` answer:
`q15.military_other_than_veteran` answer:
`q15.communities` answer:

## Part 2a: decided by a rule. The default is filled in; change it only if you want to.

16. Sexual orientation and transgender identity.
`q16.sexual_orientation` answer: decline
`q16.transgender_identity` answer: decline
17. AI-use policies, privacy and data-processing notices, "please read the linked document".
`q17.ai_policy` answer: accept
`q17.privacy` answer: accept
`q17.linked_document` answer: accept
17a. Arbitration agreements: this gives up going to court over a dispute. A dispute with that employer
     goes to a private arbitrator instead, and you usually can't join a class action either. Some forms
     require it to apply at all.
`q17a.arbitration` answer: accept
18. Interview recording, transcription or AI note-takers.
`q18.recording` answer: decline
19. Marketing, talent-community, job-alert and SMS or WhatsApp opt-ins.
`q19.opt_ins` answer: no
20. Optional cover letters are left blank. When one is required: `draft` one per job for your review, or `skip` the posting.
`q20.cover_letter_when_required` answer: draft
21. "Anything else we should know?": text to give when it's required (leave empty to answer each time),
    and whether to give it when the question is optional too.
`q21.anything_else` answer:
`q21.when_optional` answer: no

## Part 2b: short answers

22. Your relocation destinations (`;` between them, replacing the four on file), and remote, hybrid or
    on-site preference (or `none`).
`q22.destinations` answer:
`q22.remote_preference` answer:
23. Kinds of work you most want, and your strongest track, in order.
`q23.role_interests` answer:
24. Transcript: `upload` (put the file in your ApplyPilot folder) or `on request`.
`q24.transcript` answer:
25. How to pronounce your name; your legal name in another script, if any.
`q25.name_pronunciation` answer:
`q25.legal_name_other_script` answer:
26. The résumé file to attach, if not the one already in your ApplyPilot folder.
`q26.resume_file` answer:
27. Relatives or people you know at companies, and who referred you, if anyone (or `none`).
`q27.known_contacts` answer:
28. Offers or deadlines to share: `none to share`, or `ask` for each job.
`q28.offers` answer:
29. Willing to take a background check and drug screen (yes/no); any convictions to disclose (`none` or details).
`q29.background_check` answer:
`q29.convictions` answer:
30. Companies you've applied to or interviewed with before (`;` between them, or `none`).
`q30.applied_before` answer:
31. When you turn auto-submit on, may ApplyPilot tick the truthfulness certification on the forms it
    submits? This is decided together with auto-submit, not before.
`q31.tick_certification_on_autosubmit` answer: no
32. Bound by a non-compete or non-solicit (yes/no); may recruiters contact your current employer (yes/no).
`q32.non_compete` answer:
`q32.may_contact_employer` answer:
33. Hold a US security clearance (yes/no); could you get one (yes/no).
`q33.holds_clearance` answer:
`q33.eligible_clearance` answer:
34. Side businesses, board seats, nonprofit roles, investments over 5%, other work during a contract (or `none`).
`q34.outside_activities` answer:
35. Citizenship(s) and permanent residence elsewhere (`;` between them).
`q35.citizenships` answer:
`q35.permanent_residencies` answer:
36. Travel you can take on; your time zone (for example America/Chicago); languages you speak and how well (`;` between them).
`q36.travel` answer:
`q36.timezone` answer:
`q36.languages` answer:
37. Salary expectation (annual and hourly), and whether to give it when a form asks (yes/no).
`q37.salary_expectation` answer:
`q37.give_salary` answer:
38. Publications or research (links, or `none`); recommendation letters to attach, if any.
`q38.publications` answer:
`q38.recommendation_letters` answer:
"""


def parse_answers(text: str) -> dict[str, str]:
    """Every answered key in the file; an empty answer is not an answer."""
    answers = {}
    for line in text.splitlines():
        match = _LINE.match(line.strip())
        if match and match.group(2):
            answers[match.group(1)] = match.group(2)
    return answers


def build_overlay(answers: Mapping[str, str]) -> tuple[dict[str, Any], list[str], list[str]]:
    """The overlay, the keys kept in his file (no profile field yet), and the keys that failed, with why."""
    overlay: dict[str, Any] = {}
    kept, errors = [], []
    for key, raw in answers.items():
        if key not in FIELDS:
            kept.append(key)
            continue
        path, parse = FIELDS[key]
        try:
            value = parse(raw)
        except ValueError as exc:
            errors.append(f"{key}: {exc}")
            continue
        node = overlay
        *parents, leaf = path.split(".")
        for part in parents:
            node = node.setdefault(part, {})
        node[leaf] = value
    return overlay, sorted(kept), errors


def _merge(base: dict[str, Any], overlay: Mapping[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in overlay.items():
        merged[key] = _merge(merged[key], value) if isinstance(value, Mapping) and isinstance(merged.get(key), dict) else value
    return merged


def apply_overlay(profile: ProfileV2, overlay: Mapping[str, Any]) -> ProfileV2:
    """His profile with the questionnaire's answers on top (validated against the schema)."""
    return ProfileV2.model_validate(_merge(profile.model_dump(mode="json"), overlay)) if overlay else profile


def load_overlay(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text()) if path.is_file() else {}


def _paths(tree: Mapping[str, Any], prefix: str = "") -> dict[str, Any]:
    flat = {}
    for key, value in tree.items():
        path = f"{prefix}.{key}" if prefix else key
        flat.update(_paths(value, path) if isinstance(value, Mapping) else {path: value})
    return flat


def _write_private(path: Path, text: str) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as handle:
        handle.write(text)
    os.chmod(path, 0o600)


def write_template(path: Path) -> None:
    """A blank answers file, mode 600. Refuses to overwrite one that exists."""
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as handle:
        handle.write(TEMPLATE)


def import_answers(answers_path: Path, overlay_path: Path, *, dry_run: bool = False) -> dict[str, Any]:
    """Field names only: what changed, what stayed in his file, what failed. Never a value."""
    if answers_path.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO):
        raise PermissionError(f"{answers_path} is readable by others; run: chmod 600 '{answers_path}'")
    overlay, kept, errors = build_overlay(parse_answers(answers_path.read_text()))
    previous = load_overlay(overlay_path)
    merged = _merge(previous, overlay)
    try:
        ProfileV2.model_validate(_merge(ProfileV2().model_dump(mode="json"), merged))
    except ValidationError as exc:  # report where, never what: pydantic's message carries the value
        raise ValueError("answers don't fit the profile at: " + ", ".join(
            ".".join(str(part) for part in error["loc"]) for error in exc.errors())) from None
    before, after = _paths(previous), _paths(merged)
    changed = sorted(path for path in after if before.get(path) != after[path])
    if not dry_run and changed:
        _write_private(overlay_path, json.dumps(merged, indent=2, sort_keys=True) + "\n")
    return {"changed": changed, "kept_in_file": kept, "errors": errors, "written": bool(changed) and not dry_run}


def main(argv: list[str] | None = None) -> int:
    from applypilot.config import APP_DIR
    parser = argparse.ArgumentParser(prog="python -m applypilot.profile_v2.answers")
    commands = parser.add_subparsers(dest="command", required=True)
    template = commands.add_parser("template", help="write a blank answers file (never overwrites)")
    template.add_argument("--out", type=Path, default=APP_DIR / ANSWERS_NAME)
    load = commands.add_parser("import", help="import the answers file into the private overlay")
    load.add_argument("--answers", type=Path, default=APP_DIR / ANSWERS_NAME)
    load.add_argument("--overlay", type=Path, default=APP_DIR / OVERLAY_NAME)
    load.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "template":
        write_template(args.out)
        print(f"wrote {args.out} (mode 600)")
        return 0
    try:
        report = import_answers(args.answers, args.overlay, dry_run=args.dry_run)
    except (OSError, ValueError) as exc:
        print(f"not imported: {exc}")
        return 1
    print(("would change" if args.dry_run else "changed") + f" {len(report['changed'])} field(s): "
          + (", ".join(report["changed"]) or "none"))
    print(f"kept in your answers file until ApplyPilot has a field for them: {len(report['kept_in_file'])}")
    for error in report["errors"]:
        print("not imported, " + error)
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
