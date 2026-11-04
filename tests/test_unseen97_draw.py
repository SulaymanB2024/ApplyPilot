import copy
import importlib.util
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


def manifest():
    return {
        "named_sets": {
            name: {"provenance": f"curator record for {name}", "employers": [], "aliases": [], "board_tokens": []}
            for name in draw_module.REQUIRED_PRIOR_SETS
        }
    }


def posting(ats, number, *, employer=None, title="Software Engineer", repo=0, url=None):
    hosts = {
        "greenhouse": f"https://job-boards.greenhouse.io/g{number}/jobs/{1000 + number}",
        "lever": f"https://jobs.lever.co/l{number}/role-{number}",
        "ashby": f"https://jobs.ashbyhq.com/a{number}/role-{number}",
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


def test_primary_reserve_ids_and_best_posting_are_stable():
    data = pool(extra=2)
    data["postings"].append(posting("greenhouse", 2, title="Intern", url="https://job-boards.greenhouse.io/g2/jobs/9999"))
    first = draw_module.draw(data, manifest())
    second = draw_module.draw(copy.deepcopy(data), copy.deepcopy(manifest()))
    assert identities(first) == identities(second)
    for ats in draw_module.ATS_ORDER:
        rows = first["ats"][ats]["ordered"]
        assert len([row for row in rows if row["role"] == "primary"]) == 60
        assert len([row for row in rows if row["role"] == "reserve"]) == 2
        assert [row["rank"] for row in rows] == list(range(1, 63))
    chosen = next(row for row in first["ats"]["greenhouse"]["ordered"] if row["employer"] == "greenhouse employer 2")
    assert chosen["title"] == "Intern"


def test_shortage_below_production_60_fails_clearly():
    data = pool()
    data["postings"].pop()
    with pytest.raises(draw_module.DrawError, match=r"ashby has 59 eligible employers; production draw requires 60"):
        draw_module.draw(data, manifest())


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


def test_module_has_no_network_or_applypilot_imports(monkeypatch):
    forbidden = {"socket", "urllib.request", "requests", "httpx", "applypilot"}
    source = MODULE_PATH.read_text(encoding="utf-8")
    assert not any(f"import {name}" in source or f"from {name}" in source for name in forbidden)
    assert "subprocess" not in source
    assert not any(name == "applypilot" or name.startswith("applypilot.") for name in sys.modules)
