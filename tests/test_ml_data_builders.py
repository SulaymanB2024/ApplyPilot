# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "ml" / "data"))
import builders  # noqa: E402


def test_reads_king_maker_json_and_extracts_complete_phrases(tmp_path: Path) -> None:
    export = tmp_path / "postings.json"
    export.write_text(json.dumps({"postings": [{
        "job_id": "synthetic-1", "job_title": "Example Engineer",
        "job_description": "Requirements: complex problem solving and programming.",
        "url": "https://example.invalid/jobs/1",
    }]}))
    taxonomy = tmp_path / "skills.csv"
    taxonomy.write_text("id,preferred,aliases\nskill-1,Programming,coding\nskill-2,Problem,\n"
                        "skill-3,Complex Problem Solving,problem solving\n")

    rows = builders.build_job_pairs(builders.read_records(export),
                                    builders.load_taxonomy(taxonomy))

    assert rows[0]["posting_id"] == "synthetic-1"
    assert [skill["id"] for skill in rows[0]["required_skills"]] == ["skill-3", "skill-2", "skill-1"]
    assert {skill["requirement_signal"] for skill in rows[0]["required_skills"]} == {
        "explicit_clause"
    }


def test_greenhouse_questions_are_normalized_without_answer_inference() -> None:
    fixture = {
        "id": 42,
        "questions": [
            {"label": "Will you now or later require visa sponsorship?", "fields": [
                {"type": "input_text", "required": True, "values": []}
            ]},
            {"label": "Tell us something not represented in your profile", "fields": [
                {"type": "textarea", "required": False}
            ]},
        ],
        "compliance": [{"label": "Veteran status", "type": "select",
                         "required": False, "values": [{"label": "Decline to answer"}]}],
    }

    rows = list(builders.greenhouse_fields(fixture))

    assert [(row["profile_slot"], row["required"]) for row in rows] == [
        ("sponsorship", True), ("free_text", False), ("eeo", False)
    ]
    assert rows[2]["options"] == ["Decline to answer"]
    assert all("answer" not in row for row in rows)


def test_ashby_nested_fields_and_fixed_slot_vocabulary() -> None:
    fixture = {"data": {"id": "posting-1", "applicationForm": {"fields": [
        {"field": {"title": "Email", "type": "Email"}, "isRequired": True},
        {"field": {"title": "Available start date", "type": "Date"}, "isRequired": False},
    ]}}}

    rows = list(builders.ashby_fields(fixture))

    assert rows == [
        {"source": "ashby", "posting_id": "posting-1", "section": "application",
         "label": "Email", "type": "email", "options": [], "required": True,
         "profile_slot": "contact"},
        {"source": "ashby", "posting_id": "posting-1", "section": "application",
         "label": "Available start date", "type": "date", "options": [], "required": False,
         "profile_slot": "start_date"},
    ]
    assert {row["profile_slot"] for row in rows} <= set(builders.SLOTS)


def test_public_fetch_uses_get_on_allowlisted_host(monkeypatch: pytest.MonkeyPatch) -> None:
    observed = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def read(self):
            return b'{"jobs":[{"id":"safe-fixture"}]}'

    def fake_urlopen(request, timeout):
        observed.update(url=request.full_url, method=request.get_method(), timeout=timeout)
        return Response()

    monkeypatch.setattr(builders.urllib.request, "urlopen", fake_urlopen)

    assert builders.fetch_public({"provider": "ashby", "slug": "example"}) == [
        {"id": "safe-fixture"}
    ]
    assert observed == {"url": "https://api.ashbyhq.com/posting-api/job-board/example",
                        "method": "GET", "timeout": 20}


def test_committed_samples_have_exact_counts_and_no_answers() -> None:
    root = Path(__file__).parents[1] / "ml" / "data"
    jobs = [json.loads(line) for line in (root / "job_skill_sample.jsonl").read_text().splitlines()]
    forms = [json.loads(line) for line in (root / "form_field_sample.jsonl").read_text().splitlines()]

    assert len(jobs) == len(forms) == 200
    assert all({"source", "posting_id", "title", "description", "url",
                            "required_skills"} <= set(row) for row in jobs)
    assert all(row["description"] == "" and row["training_eligible"] is False for row in jobs)
    assert all(row["required"] is None and row["training_eligible"] is False for row in forms)
    assert all(row["profile_slot"] in builders.SLOTS and "answer" not in row for row in forms)
    employers = json.loads((root / "employers.json").read_text())
    assert len(employers) == 50


def test_question_required_inheritance_and_sponsorship_precedence() -> None:
    payload = {"id": 1, "questions": [{"label": "Do you need sponsorship to obtain work authorization?",
               "required": True, "fields": [{"type": "text"}, {"type": "text", "required": False}]}]}
    rows = list(builders.greenhouse_fields(payload))
    assert [row["required"] for row in rows] == [True, False]
    assert all(row["profile_slot"] == "sponsorship" for row in rows)
    unknown = list(builders.greenhouse_fields({"questions": [{"label": "Example", "fields": [{"type": "text"}]}]}))
    assert unknown[0]["required"] is None
