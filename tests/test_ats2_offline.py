# SPDX-License-Identifier: AGPL-3.0-only
"""Browser-free checks for the lead's ATS2 handoff and retained hosted evidence.

These test Python routing, gates, CSS selector readiness and fixture structure.
They do not claim to execute browser JavaScript or establish hosted fill rates.
"""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from types import SimpleNamespace

from bs4 import BeautifulSoup
import pytest

from applypilot.autofill import AutofillEngine, FieldState
from applypilot.autofill.adapters import _GATE, adapter_for_url
from applypilot.autofill.engine import _DISCOVER_SCRIPT
from applypilot.recipes import RecipeExecutor, load_recipe
from applypilot.recipes.models import AtsRecipe
from ats2_support import FIXTURES, PROFILE, public_fixtures, selector_readiness

EXPECTED = {
    "first-name-input": "Morgan",
    "last-name-input": "Example",
    "email-input": "morgan@example.test",
    "confirm-email-input": "morgan@example.test",
    "linkedin-input": "https://www.linkedin.com/in/example-fixture",
    "website-input": "https://example.test",
    "spl-form-element_5": "+15125550123",
}


@pytest.mark.parametrize("record", public_fixtures("smartrecruiters"), ids=lambda r: r["benchmark_id"])
def test_selector_readiness_before_and_after_on_identical_public_metadata(record):
    original = json.loads((FIXTURES / "smartrecruiters/recipe.before.json").read_text())
    before = AtsRecipe.from_dict(original["recipe"])
    assert selector_readiness(record, before) == {}
    assert selector_readiness(record, load_recipe("smartrecruiters")) == EXPECTED


@pytest.mark.parametrize("record", public_fixtures("workday"), ids=lambda r: r["benchmark_id"])
def test_workday_gate_is_a_tenant_named_plan_outcome_without_account_actions(record):
    snapshot = {"account_required": True, "application_controls": 0, "frame_urls": []}

    class Frame:
        parent_frame = None
        url = record["url"]

        def evaluate(self, script, *args):
            if script == _DISCOVER_SCRIPT:
                return []
            assert script == _GATE
            return snapshot

    frame = Frame()
    page = SimpleNamespace(url=record["url"], frames=[frame], main_frame=frame)
    gate = adapter_for_url(record["url"]).plan_gate(frame)
    assert asdict(gate) == {
        "code": "account_required",
        "tenant": "nvidia",
        "url": record["url"],
        "message": "account required at nvidia",
    }
    assert record["plan_gate"]["message"] == gate.message
    engine = AutofillEngine(page)
    assert engine.discover() == []
    assert engine.discovery_errors == [gate.message]
    outcomes = RecipeExecutor(page, load_recipe("workday")).execute(PROFILE)
    assert len(outcomes) == 1
    assert outcomes[0].operation == "plan_gate" and outcomes[0].target == "nvidia"
    assert outcomes[0].reason == gate.message and outcomes[0].state == "needs_review"


def test_all_six_hosted_empty_smartrecruiters_surfaces_have_provider_challenge_frames():
    source = Path(__file__).parents[1] / "docs/validation/public-postings/hosted-results.synthetic.json"
    records = [r for r in json.loads(source.read_text())["postings"] if r["ats"] == "smartrecruiters"]
    assert len(records) == 6
    for record in records:
        frames = [f["origin_path"] for f in record["submit_guard"]["frames"]]
        assert record["observed_controls"] == 0 and record["blocked"] == "no_visible_application_controls"
        assert "https://geo.captcha-delivery.com/captcha/" in frames
        adapter = adapter_for_url(record["url"])
        gate = adapter.classify_surface(record["url"], {"application_controls": 0, "frame_urls": frames})
        assert gate.code == "challenge_requires_user_action"
        assert gate.message == "challenge requires user action at jobs.smartrecruiters.com"


@pytest.mark.parametrize(
    "count,visible,url,expected",
    [
        (0, False, "https://geo.captcha-delivery.com/captcha/", "challenge_requires_user_action"),
        (14, False, "https://geo.captcha-delivery.com/captcha/", None),
        (14, True, "https://geo.captcha-delivery.com/captcha/", "challenge_requires_user_action"),
        (0, False, "https://geo.captcha-delivery.com.evil.test/captcha/", None),
        (0, False, "http://geo.captcha-delivery.com/captcha/", None),
        (0, False, "https://[invalid", None),
    ],
)
def test_challenge_detection_distinguishes_a_blocked_surface_from_background_captcha(count, visible, url, expected):
    adapter = adapter_for_url(public_fixtures("smartrecruiters")[0]["url"])
    result = adapter.classify_surface(
        "https://jobs.smartrecruiters.com/Example/123-job",
        {"application_controls": count, "visible_challenge": visible, "frame_urls": [url]},
    )
    assert (result.code if result else None) == expected


def test_fixture_preserves_actual_nested_shadow_ids_and_next_is_non_submitting():
    fixture = BeautifulSoup((FIXTURES / "smartrecruiters/nested-shadow.synthetic.html").read_text(), "html.parser")
    # Inspect the authored tree, including inert nested template contents.
    # CSS traversal of those contents differs between SoupSieve versions.
    assert len(fixture.find_all("template", attrs={"shadowrootmode": "open"})) == 5
    for ident, depth in (
        ("first-name-input", 1),
        ("email-input", 1),
        ("spl-form-element_5", 2),
        ("spl-form-element_12", 2),
    ):
        native = fixture.find_all("input", id=ident)
        assert len(native) == 1
        assert sum(p.name == "template" for p in native[0].parents) == depth
    button = fixture.select_one("button")
    assert button.get_text() == "Next" and button["type"] == "button"
    challenge = BeautifulSoup(
        (FIXTURES / "smartrecruiters/provider-challenge.synthetic.html").read_text(), "html.parser"
    )
    assert not challenge.select("input, textarea, select")
    assert challenge.select_one("iframe")["src"] == "https://geo.captcha-delivery.com/captcha/"


@pytest.mark.parametrize(
    "label,accepted",
    [
        ("Phone number", True),
        ("Phone number*", True),
        ("Emergency contact phone number", False),
        ("Country code", False),
        ("Referrer's phone", False),
    ],
)
def test_phone_selector_cannot_fill_a_third_partys_contact(label, accepted):
    field = FieldState("id", public_fixtures("smartrecruiters")[0]["url"], "#phone", "input", "tel", label)
    assert adapter_for_url(field.frame_url).compatible("phone", field) is accepted
