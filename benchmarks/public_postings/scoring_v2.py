# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Score guarded hosted-result controls with the reviewed v2 expectations."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import statistics
from typing import Any, Mapping

try:  # Supports both ``python file.py`` and package-style test imports.
    from .expectations_v2 import EXPECTATIONS, normalize_question
except ImportError:
    from expectations_v2 import EXPECTATIONS, normalize_question

CATEGORIES = ("correct", "correct_unselected", "held_for_approval", "drafted", "gated", "missed")
_HERE = Path(__file__).resolve().parent


def expectations_for(benchmark_set: str) -> Mapping[tuple[str, str], Mapping[str, Any]]:
    """The reviewed answer key for the tuning postings, the dev set or the sealed set."""
    if benchmark_set == "tuning":
        return EXPECTATIONS
    if benchmark_set not in {"dev", "sealed"}:
        raise ValueError(f"unknown benchmark set {benchmark_set!r}")
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"applypilot_{benchmark_set}_expectations",
                                                  _HERE / benchmark_set / "expectations.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return {(benchmark_id, _key(question)): _rekey(row) for (benchmark_id, question), row in module.EXPECTATIONS.items()}


def _rekey(row: Mapping[str, Any]) -> dict[str, Any]:
    """Apply _key to the label maps inside one expectation row."""
    out = dict(row)
    if isinstance(row.get("members"), Mapping):
        out["members"] = {_key(label): state for label, state in row["members"].items()}
    if isinstance(row.get("by_label"), Mapping):
        out["by_label"] = {_key(label): _rekey(value) for label, value in row["by_label"].items()}
    return out
DECLINE_PHRASES = (
    "Decline to self-identify",
    "Decline To Self Identify",
    "I don't wish to answer",
    "I do not wish to answer",
    "I prefer not to say",
    "Prefer not to say",
    "Choose not to disclose",
    "I decline to self-identify for protected veteran status",
    "Decline to answer",
    "I do not want to answer",
    "I don't want to answer",
    "Prefer not to answer",
    "I prefer not to answer",
    "Decline to state",
)


def _key(text: Any) -> str:
    """normalize_question, minus the random per-load id some boards append ("email (required) 2279566d")."""
    value = normalize_question(str(text or ""))
    match = re.search(r"\s+([0-9a-f]{8})$", value)
    # An id has a digit; one that happens to be all digits ("37671015", DEV 7)
    # is still an id. Letters only ("deadbeef") is a word.
    if match and re.search(r"\d", match.group(1)):
        value = value[:match.start()]
    return value


def _question(control: Mapping[str, Any]) -> str:
    return _key(control.get("section_heading") or control.get("label") or "")


def _same(actual: Any, expected: Any) -> bool:
    if actual == expected:
        return True
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        try:
            return float(actual) == float(expected)
        except (TypeError, ValueError):
            return False
    left, right = normalize_question(str(actual)), normalize_question(str(expected))
    if left == right:
        return True
    # Hosted telephone widgets may present the same E.164 number punctuation-formatted.
    if left.startswith("+") and right.startswith("+"):
        return "".join(filter(str.isdigit, left)) == "".join(filter(str.isdigit, right))
    return False


def _range_contains(label: Any, value: Any) -> bool:
    """Whether a human-readable numeric bucket label contains ``value``."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    text = normalize_question(str(label)).replace("–", "-").replace("—", "-")
    match = re.search(r"(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)", text)
    if match:
        return float(match.group(1)) <= number <= float(match.group(2))
    match = re.search(r"(-?\d+(?:\.\d+)?)\s*\+", text)
    return bool(match and number >= float(match.group(1)))


def _observed_options(control: Mapping[str, Any]) -> list[Any]:
    options = control.get("options", [])
    return list(options) if isinstance(options, list) else []


def _identity(field: Mapping[str, Any]) -> str:
    """Join a control to its claim by frame and selector identity.

    ``field_id`` includes the label, which a committed combobox value or an
    uploaded file name can change after the write; the selector does not.
    """
    if field.get("stable_key_sha256"):
        return f"{field.get('frame_index', 0)}|{field['stable_key_sha256']}"
    return str(field.get("field_id_sha256") or "")


def _member_states(posting: Mapping[str, Any]) -> dict[str, bool]:
    """Final checked state of radio/checkbox controls ApplyPilot did not write."""
    return {_identity(item.get("field", {})): item["checked"] for item in posting.get("member_readbacks", [])
            if isinstance(item.get("checked"), bool)}


def _blank_states(posting: Mapping[str, Any]) -> dict[str, bool]:
    """Whether each optional control ApplyPilot did not write read back empty."""
    return {_identity(item.get("field", {})): item["empty"] for item in posting.get("blank_readbacks", [])
            if isinstance(item.get("empty"), bool)}


def _approved_matches(posting: Mapping[str, Any]) -> set[str]:
    """Controls whose final readback holds exactly the value approved for them.

    Approvals are the fictional applicant's exact-job approval of ApplyPilot's
    consent proposals and essay drafts (run_hosted --after-approval). A draft
    that was never approved and written, or a readback that differs from the
    approved value, does not count.
    """
    approved = {_identity(item.get("field", {})): item.get("approved") for item in posting.get("approvals", [])}
    matched: set[str] = set()
    for audit in posting.get("approval_audits", []):
        identity = _identity(audit.get("field", {}))
        readback = audit.get("final_readback")
        if identity not in approved or audit.get("final_verified") is not True or not isinstance(readback, Mapping):
            continue
        want = approved[identity]
        if isinstance(want, bool):
            ok = readback.get("value") is want
        else:
            got = readback.get("selected_label") or readback.get("value")
            ok = isinstance(got, str) and got.strip() == str(want).strip()
        if ok:
            matched.add(identity)
    return matched


def _readbacks(posting: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    rows: dict[str, Mapping[str, Any]] = {}
    for audit in posting.get("audits", []):
        identifier = _identity(audit.get("field", {}))
        readback = audit.get("final_readback")
        # Only a claim that passed the runner's final verification has a usable
        # readback; a stale display value is never credited.
        if identifier and isinstance(readback, Mapping) and audit.get("final_verified") is True:
            rows[str(identifier)] = readback
    return rows


# Questions a board has renamed since capture, keyed both ways: Lever's
# "Full name" field now reads "Name" on some postings.
_RENAMED = {"name": "full name", "full name": "name"}


def expectation_row(expectations: Mapping[tuple[str, str], Mapping[str, Any]],
                    benchmark_id: str, question: str) -> Mapping[str, Any] | None:
    """A question's key row, tolerating one known typo and known renames."""
    expectation = expectations.get((benchmark_id, question))
    if expectation is None:
        # A public posting contains this typo; tolerate either spelling without
        # weakening matching for unrelated questions.
        alias = question.replace("sponorship", "sponsorship")
        if alias == question:
            alias = question.replace("sponsorship", "sponorship")
        if alias == question:
            alias = _RENAMED.get(question, question)
        expectation = expectations.get((benchmark_id, alias))
    return expectation


# Scorer rule (sealed/PIN_LOG.md, "Location identity"), applied identically to the tuning, DEV and sealed keys.
LOCATION_IDENTITY = ("A location typeahead whose key expects the applicant's city is correct when the committed "
                     "option names the applicant's city, state (name or two-letter code) and country (United "
                     "States, USA or US), as exactly three parts compared by identity: no fuzzy or substring "
                     "matching. A city alone, another state, another country, a metro area or a neighbourhood "
                     "label is missed.")
_US_STATE_CODES = {
    "alabama": "al", "alaska": "ak", "arizona": "az", "arkansas": "ar", "california": "ca", "colorado": "co",
    "connecticut": "ct", "delaware": "de", "district of columbia": "dc", "florida": "fl", "georgia": "ga",
    "hawaii": "hi", "idaho": "id", "illinois": "il", "indiana": "in", "iowa": "ia", "kansas": "ks",
    "kentucky": "ky", "louisiana": "la", "maine": "me", "maryland": "md", "massachusetts": "ma",
    "michigan": "mi", "minnesota": "mn", "mississippi": "ms", "missouri": "mo", "montana": "mt",
    "nebraska": "ne", "nevada": "nv", "new hampshire": "nh", "new jersey": "nj", "new mexico": "nm",
    "new york": "ny", "north carolina": "nc", "north dakota": "nd", "ohio": "oh", "oklahoma": "ok",
    "oregon": "or", "pennsylvania": "pa", "rhode island": "ri", "south carolina": "sc", "south dakota": "sd",
    "tennessee": "tn", "texas": "tx", "utah": "ut", "vermont": "vt", "virginia": "va", "washington": "wa",
    "west virginia": "wv", "wisconsin": "wi", "wyoming": "wy",
}
_US = {"united states", "usa", "us"}
_APPLICANT = _HERE / "synthetic-applicant-v2.json"


def _place_parts(text: Any) -> list[str]:
    return [" ".join(re.sub(r"[^a-z0-9]+", " ", part.casefold()).split()) for part in str(text or "").split(",")
            if part.strip()]


def _applicant_place() -> tuple[str, str, str]:
    contact = json.loads(_APPLICANT.read_text())["contact"]
    city, region, country = (_place_parts(contact[key])[0] for key in ("city", "region", "country"))
    return city, region, country


def identifies_place(actual: Any, place: tuple[str, str, str]) -> bool:
    """The committed option names exactly this city, state and country (reviewed aliases only)."""
    city, region, country = place
    regions = {region, _US_STATE_CODES.get(region, region)}
    countries = _US if country in _US else {country}
    parts = _place_parts(actual)
    return len(parts) == 3 and parts[0] == city and parts[1] in regions and parts[2] in countries


def _score_control(benchmark_id: str, control: Mapping[str, Any], readback: Mapping[str, Any] | None,
                   expectations: Mapping[tuple[str, str], Mapping[str, Any]],
                   member_checked: bool | None = None, left_empty: bool | None = None) -> str:
    expectation = expectation_row(expectations, benchmark_id, _question(control)) or {"category": "no_expectation"}
    override = expectation.get("by_label", {}).get(_key(control.get("label")))
    if expectation.get("unscorable") or (override or {}).get("unscorable"):
        # Addendum v4b B1: the right answer depends on menu options the capture did not record.
        return "unscorable"
    if override is not None:
        expectation = override
    category = expectation["category"]
    if category in {"held_for_approval", "drafted", "gated"}:
        return str(category)
    if _key(control.get("label")) in expectation.get("held_members", ()):
        return "held_for_approval"
    if category == "expected" and expectation.get("blank") is True:
        # A reviewed optional field the applicant leaves empty ("Legal name, if
        # different", "If yes, explain"): credited like an unselected option,
        # only when ApplyPilot wrote nothing and the field read back empty.
        untouched = readback is None and left_empty is True and control.get("required") is not True
        return "correct_unselected" if untouched else "missed"
    members = expectation.get("members")
    if category == "expected" and (not readback or not readback.get("found")) and isinstance(members, Mapping):
        # An option ApplyPilot did not write but read back as unchecked. It is
        # credited only if the question's selected answer is verified correct
        # (resolved per question in score_results).
        if members.get(_key(control.get("label"))) == "unselected" and member_checked is False:
            return "pending_unselected"
    if category != "expected" or not readback or not readback.get("found"):
        return "missed"
    if isinstance(members, Mapping):
        state = members.get(_key(control.get("label")))
        if state not in {"selected", "unselected"}:
            return "missed"
        checked = readback.get("value")
        if not isinstance(checked, bool):
            checked = readback.get("checked")
        if isinstance(checked, bool) and checked == (state == "selected"):
            return "correct" if checked else "correct_unselected"
        return "missed"
    if control.get("control_type") == "file":
        files = readback.get("files")
        answer = expectation.get("answer")
        return "correct" if isinstance(files, list) and files == [answer] else "missed"
    actual = readback.get("selected_label")
    if actual is None:
        actual = readback.get("value")
    if control.get("control_type") == "multi-select" and isinstance(actual, (list, tuple)) and len(actual) == 1 and isinstance(actual[0], str):
        # A single committed chip is the same representation as the scalar key.
        # Multiple chips retain their cardinality and cannot match one answer.
        actual = actual[0]
    if expectation.get("decline") is True:
        observed = _observed_options(control)
        is_observed = any(_same(actual, option) for option in observed)
        is_decline = any(_same(actual, phrase) for phrase in DECLINE_PHRASES)
        # Combobox options appear only while the control is open, so a passive
        # rediscovery records none; a verified committed decline value can only
        # have come from one of them.
        if not observed and control.get("control_type") == "custom-dropdown":
            is_observed = True
        return "correct" if is_observed and is_decline else "missed"
    if expectation.get("affirm") is True:
        # A consent combobox whose options were never captured: the committed
        # value must be an affirmative choice and not a decline.
        text = str(actual or "").strip()
        affirmative = re.search(r"\b(?:yes|agree|accept|acknowledge|confirm|consent|certify|understand)\b", text, re.I)
        declining = re.search(r"\b(?:no|not|decline|don't|do not|disagree)\b", text, re.I)
        return "correct" if text and affirmative and not declining else "missed"
    # Location identity (LOCATION_IDENTITY): before any prefix or string comparison.
    if control.get("control_type") == "location-autocomplete":
        keyed = expectation.get("answer") if isinstance(expectation.get("answer"), str) else expectation.get("answer_prefix")
        place = _applicant_place()
        if isinstance(keyed, str) and _place_parts(keyed)[:1] == [place[0]]:
            return "correct" if identifies_place(actual, place) else "missed"
    if "answer_prefix" in expectation:
        return "correct" if str(actual or "").strip().startswith(expectation["answer_prefix"]) else "missed"
    if "numeric_range" in expectation:
        return "correct" if _range_contains(actual, expectation["numeric_range"]) else "missed"
    answer = expectation.get("answer")
    answers = answer if isinstance(answer, list) else [answer]
    return "correct" if any(_same(actual, item) for item in answers) else "missed"


def score_results(data: Mapping[str, Any],
                  expectations: Mapping[tuple[str, str], Mapping[str, Any]] = EXPECTATIONS) -> dict[str, Any]:
    """Return per-control, per-question, category, ATS and overall v2 scores.

    ``after_approval`` reports the same 590-style denominator once the
    fictional applicant's exact-job approvals are applied: a held or drafted
    control counts only when it reads back exactly the approved value.
    """
    controls_out: list[dict[str, Any]] = []
    question_groups: dict[tuple[str, str], list[str]] = defaultdict(list)
    by_ats: dict[str, Counter[str]] = defaultdict(Counter)
    unscorable: Counter[str] = Counter()  # left out of every numerator and denominator, counted per ATS
    needs_review = 0
    timings: list[float] = []
    for posting in data.get("postings", []):
        benchmark_id, ats = str(posting["benchmark_id"]), str(posting["ats"])
        readbacks = _readbacks(posting)
        member_states = _member_states(posting)
        blank_states = _blank_states(posting)
        approved_matches = _approved_matches(posting)
        needs_review += int(posting.get("needs_review", 0))
        total_ms = posting.get("timing_ms", {}).get("total")
        if isinstance(total_ms, (int, float)):
            timings.append(float(total_ms))
        posting_rows: list[dict[str, Any]] = []
        for control in posting.get("controls", []):
            identifier = str(control.get("field_id_sha256") or "")
            joined = _identity(control)
            question = _question(control)
            # Challenge labels are deliberately hashed by the hosted runner. The
            # posting-level observed gate is therefore the only reviewable key.
            category = ("gated" if posting.get("gate") == "applicant_challenge" else
                        _score_control(benchmark_id, control, readbacks.get(joined), expectations,
                                       member_states.get(joined), blank_states.get(joined)))
            after = category
            if category in {"held_for_approval", "drafted"} and joined in approved_matches:
                after = "correct_after_approval"
            posting_rows.append({"benchmark_id": benchmark_id, "ats": ats, "question": question,
                                 "field_id_sha256": identifier, "identity": joined, "category": category,
                                 "after_approval": after})
        answered = {row["question"] for row in posting_rows if row["category"] == "correct"}
        for row in posting_rows:
            if row["category"] == "unscorable":
                unscorable[ats] += 1
                continue
            if row["category"] == "pending_unselected":
                row["category"] = "correct_unselected" if row["question"] in answered else "missed"
                row["after_approval"] = row["category"]
            controls_out.append(row)
            question_groups[(benchmark_id, row["question"])].append(row["category"])
            by_ats[ats][row["category"]] += 1
    questions_out = []
    question_totals: Counter[str] = Counter()
    for (benchmark_id, question), categories in sorted(question_groups.items()):
        if all(category in {"correct", "correct_unselected"} for category in categories):
            category = "correct" if "correct" in categories else "correct_unselected"
        elif len(set(categories)) == 1 and categories[0] in {"held_for_approval", "drafted", "gated"}:
            category = categories[0]
        else:
            category = "missed"
        questions_out.append({"benchmark_id": benchmark_id, "question": question, "category": category,
                              "controls": len(categories)})
        question_totals[category] += 1
    totals = Counter(row["category"] for row in controls_out)
    observed = len(controls_out)
    summary = {name: totals[name] for name in CATEGORIES}
    summary.update({"observed": observed, "unscorable": sum(unscorable.values()),
                    "coverage": (totals["correct"] + totals["correct_unselected"]) / observed if observed else None,
                    "needs_review": needs_review,
                    "needs_review_rate": needs_review / observed if observed else None,
                    "median_time_per_application_ms": statistics.median(timings) if timings else None})
    covered_after = {"correct", "correct_unselected", "correct_after_approval"}
    after_by_ats: dict[str, dict[str, Any]] = {}
    for row in controls_out:
        entry = after_by_ats.setdefault(row["ats"], {"covered": 0, "correct_after_approval": 0, "observed": 0})
        entry["observed"] += 1
        entry["covered"] += row["after_approval"] in covered_after
        entry["correct_after_approval"] += row["after_approval"] == "correct_after_approval"
    for entry in after_by_ats.values():
        entry["coverage"] = entry["covered"] / entry["observed"] if entry["observed"] else None
    after_covered = sum(entry["covered"] for entry in after_by_ats.values())
    after_approval = {"correct_after_approval": sum(e["correct_after_approval"] for e in after_by_ats.values()),
                      "covered": after_covered, "observed": observed,
                      "coverage": after_covered / observed if observed else None,
                      "by_ats": dict(sorted(after_by_ats.items()))}
    return {"schema_version": "applypilot.measurement-v2.2", "summary": summary, "after_approval": after_approval,
            "by_ats": {ats: {name: by_ats[ats][name] for name in CATEGORIES}
                       | {"observed": sum(by_ats[ats].values()), "unscorable": unscorable[ats]}
                       for ats in sorted(set(by_ats) | set(unscorable))},
            "question_summary": {name: question_totals[name] for name in CATEGORIES} | {"observed": len(questions_out)},
            "controls": controls_out, "questions": questions_out}


def score_file(path: Path) -> dict[str, Any]:
    return score_results(json.loads(path.read_text()))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    score = score_file(args.results)
    rendered = json.dumps(score, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    print(json.dumps({key: score[key] for key in ("summary", "by_ats", "question_summary")}, indent=2))


if __name__ == "__main__":
    main()
