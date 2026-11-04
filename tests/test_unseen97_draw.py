# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
import copy
import importlib.util
import inspect
import sys
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).parents[1] / "benchmarks/public_postings/keyer/unseen97_draw.py"
SPEC = importlib.util.spec_from_file_location("unseen97_draw", MODULE_PATH)
draw_module = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(draw_module)

REPOS = draw_module.SOURCE_REPOS
COMMITS = ("1" * 40, "2" * 40)


def uuid(number):
    return f"00000000-0000-4000-8000-{number:012d}"


def manifest():
    return {
        "named_sets": {
            name: {
                "provenance": f"curator record for {name}",
                "employers": [f"prior employer {number}"],
                "aliases": [],
                "board_tokens": [{"ats": "greenhouse", "token": f"prior-board-{number}"}],
            }
            for number, name in enumerate(draw_module.REQUIRED_PRIOR_SETS)
        }
    }


def posting(ats, number, *, employer=None, title="Software Engineer", repo=0, url=None):
    hosts = {
        "greenhouse": f"https://job-boards.greenhouse.io/g{number}/jobs/{1000 + number}",
        "lever": f"https://jobs.lever.co/l{number}/{uuid(number)}",
        "ashby": f"https://jobs.ashbyhq.com/a{number}/{uuid(1000 + number)}",
    }
    return {
        "employer": employer or f"{ats} employer {number}",
        "title": title,
        "url": url or hosts[ats],
        "source_repo": REPOS[repo],
        "source_commit": COMMITS[repo],
    }


def pool(extra=0):
    rows = []
    for ats in draw_module.ATS_ORDER:
        for number in range(60 + extra):
            title = "Product Intern" if number % 3 == 0 else "New Grad Engineer" if number % 3 == 1 else "Designer"
            rows.append(posting(ats, number, title=title, repo=number % 2))
    return {"sources": [{"repo": repo, "commit": commit} for repo, commit in zip(REPOS, COMMITS)], "postings": rows}


def identities(result):
    return {
        ats: [(row["benchmark_id"], row["role"], row["employer"], row["url"]) for row in result["ats"][ats]["ordered"]]
        for ats in draw_module.ATS_ORDER
    }


def test_reordered_and_exact_duplicate_pool_are_invariant():
    original = pool(extra=2)
    expected = draw_module.draw(original, manifest())
    changed = copy.deepcopy(original)
    changed["postings"] = list(reversed(changed["postings"])) + [copy.deepcopy(changed["postings"][7])]
    actual = draw_module.draw(changed, manifest())
    assert actual["seed"] == expected["seed"]
    assert identities(actual) == identities(expected)


def test_both_feed_duplicate_uses_fixed_provenance_and_is_order_invariant():
    original = pool(extra=1)
    duplicate = copy.deepcopy(original["postings"][0])
    duplicate["source_repo"] = REPOS[1]
    duplicate["source_commit"] = COMMITS[1]
    original["postings"].append(duplicate)
    expected = draw_module.draw(original, manifest())
    original["postings"].reverse()
    actual = draw_module.draw(original, manifest())
    expected_row = next(row for row in expected["ats"]["greenhouse"]["ordered"] if row["url"] == duplicate["url"])
    actual_row = next(row for row in actual["ats"]["greenhouse"]["ordered"] if row["url"] == duplicate["url"])
    assert actual == expected
    assert actual_row["source_repo"] == expected_row["source_repo"] == REPOS[0]


@pytest.mark.parametrize(("field", "value"), [("employer", "conflicting employer"), ("title", "Conflicting title")])
def test_both_feed_duplicate_rejects_conflicting_metadata(field, value):
    data = pool()
    duplicate = copy.deepcopy(data["postings"][0])
    duplicate["source_repo"] = REPOS[1]
    duplicate["source_commit"] = COMMITS[1]
    duplicate[field] = value
    data["postings"].append(duplicate)
    with pytest.raises(draw_module.DrawError, match="conflicting normalized metadata"):
        draw_module.draw(data, manifest())


def test_explicit_employer_alias_and_board_token_are_excluded():
    data = pool(extra=2)
    exclusions = manifest()
    first = exclusions["named_sets"]["original30"]
    first["employers"] = ["known company"]
    first["aliases"] = [{"alias": "known co", "employer": "known company"}]
    first["board_tokens"] = [{"ats": "lever", "token": "l1"}]
    data["postings"][0]["employer"] = "known co"
    result = draw_module.draw(data, exclusions)
    all_rows = [row for value in result["ats"].values() for row in value["ordered"]]
    assert "known company" not in {row["employer"] for row in all_rows}
    assert not any(row["url"].startswith("https://jobs.lever.co/l1/") for row in all_rows)


def test_cross_ats_employer_duplicate_belongs_to_fixed_first_ats():
    data = pool(extra=1)
    data["postings"][0]["employer"] = "shared employer"
    data["postings"][61]["employer"] = "shared employer"
    result = draw_module.draw(data, manifest())
    assert any(row["employer"] == "shared employer" for row in result["ats"]["greenhouse"]["ordered"])
    assert not any(row["employer"] == "shared employer" for row in result["ats"]["lever"]["ordered"])


def test_seed_changes_when_eligible_canonical_pool_changes():
    data = pool(extra=1)
    first = draw_module.draw(data, manifest())
    data["postings"][0]["url"] = "https://job-boards.greenhouse.io/g0/jobs/999999"
    second = draw_module.draw(data, manifest())
    assert first["seed"] != second["seed"]


def test_seed_changes_for_non_selected_alternate_posting():
    data = pool(extra=1)
    first = draw_module.draw(data, manifest())
    data["postings"].append(
        posting("greenhouse", 0, title="Designer", url="https://job-boards.greenhouse.io/g0/jobs/999999")
    )
    second = draw_module.draw(data, manifest())
    assert first["seed"] != second["seed"]
    first_row = next(row for row in first["ats"]["greenhouse"]["ordered"] if row["employer"] == "greenhouse employer 0")
    second_row = next(row for row in second["ats"]["greenhouse"]["ordered"] if row["employer"] == "greenhouse employer 0")
    assert first_row["url"] == second_row["url"]


@pytest.mark.parametrize(
    "query",
    [
        "utm_source=Simplify&utm_medium=email&utm_campaign=fall&utm_content=card&utm_term=engineer",
        "ref=SiMpLiFy",
        "ref=simplifyjobs",
        "utm_source=one&utm_source=two&ref=simplify",
    ],
)
def test_allowed_tracking_queries_are_discarded(query):
    value = f"https://jobs.lever.co/CaseBoard/{uuid(999)}?{query}"
    ats, token, canonical = draw_module.canonical_url(value)
    assert (ats, token) == ("lever", "caseboard")
    assert canonical == f"https://jobs.lever.co/CaseBoard/{uuid(999)}"


def test_source_and_query_order_do_not_change_identity_or_draw():
    first = pool(extra=1)
    second = copy.deepcopy(first)
    first["postings"][0]["url"] += "?utm_source=a&utm_medium=b&ref=simplify"
    second["postings"][0]["url"] += "?ref=simplify&utm_medium=b&utm_source=a"
    second["sources"].reverse()
    assert draw_module.canonical_url(first["postings"][0]["url"])[2] == draw_module.canonical_url(
        second["postings"][0]["url"]
    )[2]
    assert draw_module.draw(first, manifest()) == draw_module.draw(second, manifest())


@pytest.mark.parametrize("suffix", ["", "/", "/application", "/application/"])
def test_ashby_embed_true_is_retained_with_complete_observed_path(suffix):
    path = f"/CaseBoard/{uuid(999)}{suffix}"
    value = f"https://jobs.ashbyhq.com{path}?utm_source=x&embed=true&ref=simplify"
    ats, token, canonical = draw_module.canonical_url(value)
    assert (ats, token) == ("ashby", "caseboard")
    assert canonical == f"https://jobs.ashbyhq.com{path}?embed=true"


def test_ashby_bare_and_embedded_urls_remain_distinct_seed_inputs_but_one_employer():
    data = pool(extra=1)
    bare = data["postings"][-1]
    embedded = copy.deepcopy(bare)
    embedded["url"] += "?embed=true"
    data["postings"].append(embedded)
    with_embed = draw_module.draw(data, manifest())
    data["postings"].pop()
    bare_only = draw_module.draw(data, manifest())
    assert with_embed["seed"] != bare_only["seed"]
    assert with_embed["ats"]["ashby"]["eligible_employers"] == bare_only["ats"]["ashby"]["eligible_employers"]


def test_ashby_embed_tracking_order_is_invariant():
    first = f"https://jobs.ashbyhq.com/board/{uuid(999)}/?utm_medium=a&embed=true&ref=simplify"
    second = f"https://jobs.ashbyhq.com/board/{uuid(999)}/?ref=simplify&embed=true&utm_medium=a"
    assert draw_module.canonical_url(first) == draw_module.canonical_url(second)


@pytest.mark.parametrize(
    "url",
    [
        f"https://jobs.ashbyhq.com/board/{uuid(999)}?embed=true&embed=true",
        f"https://jobs.ashbyhq.com/board/{uuid(999)}?embed=false",
        f"https://jobs.ashbyhq.com/board/{uuid(999)}?embed=True",
        f"https://jobs.lever.co/board/{uuid(999)}?embed=true",
        f"https://jobs.ashbyhq.com/board/{uuid(999)}?embed=true&unknown=x",
        f"https://jobs.ashbyhq.com/board/{uuid(999)}?embed=true&draft=true",
        f"https://jobs.ashbyhq.com/board/{uuid(999)}?embed=true&gh_jid=123",
    ],
)
def test_embed_rejects_duplicates_unsafe_values_other_hosts_and_mixed_parameters(url):
    with pytest.raises(draw_module.DrawError):
        draw_module.canonical_url(url)


@pytest.mark.parametrize("identity", ["société générale, s.a.", "東京（日本）", "o’brien & sons—group"])
def test_identity_retains_normalized_unicode_and_punctuation(identity):
    assert draw_module._identity(identity, "employer") == identity


@pytest.mark.parametrize(
    "identity",
    ["", "   ", "ACME", "e\u0301quipe", "name\u200bcorp", "name\x00corp", "---", "x" * 201],
)
def test_identity_rejects_malformed_control_only_or_not_explicitly_normalized(identity):
    with pytest.raises(draw_module.DrawError, match="explicitly normalized"):
        draw_module._identity(identity, "employer")


@pytest.mark.parametrize(
    "query",
    [
        "ref=",
        "ref=other",
        "source=simplify",
        "gh_src=abc",
        "lever-source=simplify",
        "draft=true",
        "application=123",
        "applicant_id=123",
        "token=secret",
        "utm_source=simplify&draft=true",
        "%64raft=true",
        "utm_source",
        "",
        "utm_source=%ZZ",
    ],
)
def test_unknown_dangerous_and_malformed_queries_are_rejected(query):
    value = f"https://jobs.ashbyhq.com/board/{uuid(999)}?{query}"
    with pytest.raises(draw_module.DrawError):
        draw_module.canonical_url(value)


@pytest.mark.parametrize(
    "url",
    [
        f"https://jobs.lever.co/board/{uuid(999)}#apply",
        f"https://user@jobs.lever.co/board/{uuid(999)}",
        f"https://jobs.lever.co/board/{uuid(999)}/extra",
        f"https://jobs.lever.co/Board/{uuid(999)}?UTM_source=x",
    ],
)
def test_tracking_amendment_does_not_relax_fragment_credentials_path_or_key_case(url):
    with pytest.raises(draw_module.DrawError):
        draw_module.canonical_url(url)


def test_primary_reserve_ids_and_best_posting_are_stable():
    data = pool(extra=2)
    data["postings"].append(posting("greenhouse", 2, title="Intern", url="https://job-boards.greenhouse.io/g2/jobs/9999"))
    first = draw_module.draw(data, manifest())
    second = draw_module.draw(copy.deepcopy(data), copy.deepcopy(manifest()))
    assert identities(first) == identities(second)
    assert first["rule"] == "unseen97-draw-v4"
    assert first["primary_count"] == 60
    for ats in draw_module.ATS_ORDER:
        rows = first["ats"][ats]["ordered"]
        assert first["ats"][ats]["primary_count"] == 60
        assert first["ats"][ats]["selection_mode"] == "nominal"
        assert len([row for row in rows if row["role"] == "primary"]) == 60
        assert len([row for row in rows if row["role"] == "reserve"]) == 2
        assert [row["rank"] for row in rows] == list(range(1, 63))
    chosen = next(row for row in first["ats"]["greenhouse"]["ordered"] if row["employer"] == "greenhouse employer 2")
    assert chosen["title"] == "Intern"


@pytest.mark.parametrize("count", [37, 59])
def test_undersupply_uses_entire_population_as_census_primaries(count):
    data = pool()
    data["postings"] = [
        row for row in data["postings"]
        if row["employer"].startswith("greenhouse") or int(row["employer"].rsplit(" ", 1)[1]) < count
    ]
    result = draw_module.draw(data, manifest())
    for ats in ("lever", "ashby"):
        summary = result["ats"][ats]
        assert summary["eligible_employers"] == summary["primary_count"] == count
        assert summary["selection_mode"] == "census"
        assert len(summary["ordered"]) == count
        assert {row["role"] for row in summary["ordered"]} == {"primary"}


def test_exactly_60_is_nominal_and_61_has_one_reserve():
    exact = draw_module.draw(pool(), manifest())
    surplus = draw_module.draw(pool(extra=1), manifest())
    for ats in draw_module.ATS_ORDER:
        assert exact["ats"][ats]["primary_count"] == 60
        assert exact["ats"][ats]["selection_mode"] == "nominal"
        assert {row["role"] for row in exact["ats"][ats]["ordered"]} == {"primary"}
        assert surplus["ats"][ats]["primary_count"] == 60
        assert surplus["ats"][ats]["selection_mode"] == "nominal"
        assert [row["role"] for row in surplus["ats"][ats]["ordered"]].count("reserve") == 1


def test_zero_eligible_employers_remains_a_hard_error():
    data = pool()
    data["postings"] = [row for row in data["postings"] if not row["employer"].startswith("ashby")]
    with pytest.raises(draw_module.DrawError, match="ashby has zero eligible employers"):
        draw_module.draw(data, manifest())


def test_census_is_deterministic_under_reordering_duplicates_and_alternate_seed_input():
    data = pool()
    data["postings"] = [row for row in data["postings"] if int(row["employer"].rsplit(" ", 1)[1]) < 37]
    expected = draw_module.draw(data, manifest())
    changed = copy.deepcopy(data)
    changed["postings"] = list(reversed(changed["postings"])) + [copy.deepcopy(changed["postings"][0])]
    assert draw_module.draw(changed, manifest()) == expected
    alternate = copy.deepcopy(data)
    alternate["postings"].append(
        posting("greenhouse", 0, title="Designer", url="https://job-boards.greenhouse.io/g0/jobs/999999")
    )
    assert draw_module.draw(alternate, manifest())["seed"] != expected["seed"]


def test_draw_has_no_runtime_count_or_mode_knob():
    assert tuple(inspect.signature(draw_module.draw).parameters) == ("pool_doc", "manifest_doc")


def test_missing_prior_set_coverage_fails():
    exclusions = manifest()
    del exclusions["named_sets"]["overnight-sweep"]
    with pytest.raises(draw_module.DrawError, match="missing prior-set coverage: overnight-sweep"):
        draw_module.draw(pool(), exclusions)


@pytest.mark.parametrize(
    "url",
    [
        "https://user:secret@jobs.lever.co/board/role",
        "https://jobs.lever.co/board/role?draft=true",
        "https://jobs.lever.co/board/draft",
        "https://jobs.lever.co/board/login",
        "https://jobs.ashbyhq.com/board/application",
        "https://jobs.lever.co/board",
        "https://example.com/board/role",
        "http://jobs.ashbyhq.com/board/role",
        "https://job-boards.greenhouse.io/board/jobs/role/ambiguous",
    ],
)
def test_malformed_credentials_draft_and_non_ats_urls_are_rejected(url):
    data = pool()
    data["postings"][0]["url"] = url
    with pytest.raises(draw_module.DrawError):
        draw_module.draw(data, manifest())


def test_malformed_source_and_manifest_alias_are_rejected():
    data = pool()
    data["sources"][0]["commit"] = "main"
    with pytest.raises(draw_module.DrawError, match="immutable"):
        draw_module.draw(data, manifest())
    exclusions = manifest()
    exclusions["named_sets"]["dev2"]["aliases"] = [{"alias": "old name", "employer": "absent company"}]
    with pytest.raises(draw_module.DrawError, match="same set"):
        draw_module.draw(pool(), exclusions)


@pytest.mark.parametrize("field", ["employers", "board_tokens"])
def test_each_prior_set_requires_nonempty_identities(field):
    exclusions = manifest()
    exclusions["named_sets"]["dev2"][field] = []
    with pytest.raises(draw_module.DrawError, match="nonempty employers and board_tokens"):
        draw_module.draw(pool(), exclusions)


def test_board_case_is_preserved_in_url_but_normalized_for_exclusion():
    value = f"https://jobs.lever.co/CaseSensitiveBoard/{uuid(999)}"
    _, token, canonical = draw_module.canonical_url(value)
    assert token == "casesensitiveboard"
    assert canonical == value

    data = pool(extra=1)
    data["postings"][61]["url"] = value
    exclusions = manifest()
    exclusions["named_sets"]["dev2"]["board_tokens"].append(
        {"ats": "lever", "token": "casesensitiveboard"}
    )
    result = draw_module.draw(data, exclusions)
    assert not any(row["url"] == value for row in result["ats"]["lever"]["ordered"])


def test_module_has_no_network_or_applypilot_imports(monkeypatch):
    forbidden = {"socket", "urllib.request", "requests", "httpx", "applypilot"}
    source = MODULE_PATH.read_text(encoding="utf-8")
    assert not any(f"import {name}" in source or f"from {name}" in source for name in forbidden)
    assert "subprocess" not in source
    assert not any(name == "applypilot" or name.startswith("applypilot.") for name in sys.modules)
