import pytest

from applypilot.config import normalize_search_config
from applypilot.database import close_connection, init_db
from applypilot.discovery import direct_ats
from applypilot.discovery.direct_ats import _filter_jobs, _store_jobs, infer_source_from_url, load_direct_ats_sources


def test_direct_ats_sources_infer_platform_and_slug():
    cfg = {
        "direct_ats_sources": [
            {"name": "Example Greenhouse", "url": "https://job-boards.greenhouse.io/example"},
            {"name": "Example Lever", "url": "https://jobs.lever.co/example"},
            {"name": "Example Ashby", "url": "https://jobs.ashbyhq.com/example"},
        ]
    }

    sources = load_direct_ats_sources(cfg)

    assert [(source["ats"], source["slug"]) for source in sources] == [
        ("greenhouse", "example"),
        ("lever", "example"),
        ("ashby", "example"),
    ]
    assert infer_source_from_url({"url": "https://boards.greenhouse.io/acme"})["slug"] == "acme"


def test_direct_ats_filter_uses_title_and_location_boundaries():
    cfg = normalize_search_config({
        "queries": [{"query": "product analyst intern", "tier": 1}],
        "locations": [{"location": "Remote", "remote": True}],
        "location": {
            "accept_patterns": ["Remote", "Austin"],
            "reject_patterns": ["London", "United Kingdom"],
        },
        "exclude_titles": ["senior"],
    })

    jobs = _filter_jobs(
        [
            {"title": "Product Analyst Intern", "location": "Remote"},
            {"title": "Senior Product Analyst", "location": "Remote"},
            {"title": "Product Analyst Intern", "location": "London"},
            {"title": "Product Analyst Intern", "location": "United Kingdom (Remote)"},
            {"title": "Support Specialist", "location": "Remote"},
        ],
        cfg,
    )

    assert jobs == [{"title": "Product Analyst Intern", "location": "Remote"}]


def test_direct_ats_title_keyword_does_not_match_inside_another_word():
    cfg = normalize_search_config({
        "queries": [{"query": "intern", "tier": 1}],
        "direct_ats_title_keywords": ["intern"],
        "direct_ats_location_filter": False,
    })

    jobs = _filter_jobs(
        [
            {"title": "Software Engineering Intern", "location": "Remote"},
            {"title": "Internal Mobility Analyst", "location": "Remote"},
        ],
        cfg,
    )

    assert jobs == [{"title": "Software Engineering Intern", "location": "Remote"}]


def test_direct_ats_location_filter_does_not_match_us_inside_australia():
    cfg = normalize_search_config({
        "queries": [{"query": "customer success analyst", "tier": 1}],
        "location": {
            "accept_patterns": ["United States", "US", "USA", "Remote"],
            "reject_patterns": [],
        },
        "direct_ats_title_keywords": ["analyst", "success"],
    })

    jobs = _filter_jobs(
        [
            {"title": "Customer Success Analyst", "location": "Sydney, Australia"},
            {"title": "Customer Success Analyst", "location": "Denver, Colorado, USA"},
        ],
        cfg,
    )

    assert jobs == [{"title": "Customer Success Analyst", "location": "Denver, Colorado, USA"}]


def test_direct_ats_store_sets_canonical_and_apply_domain(tmp_path):
    db_path = tmp_path / "applypilot.db"
    conn = init_db(db_path)

    new, existing = _store_jobs(
        conn,
        {"name": "Example Greenhouse", "ats": "greenhouse", "slug": "example"},
        [
            {
                "url": "https://boards.greenhouse.io/example/jobs/123?gh_src=abc",
                "application_url": "https://boards.greenhouse.io/example/jobs/123",
                "title": "Product Analyst Intern",
                "location": "Remote",
                "description": "Internship role",
                "full_description": "Internship role with detailed description",
            }
        ],
    )
    row = conn.execute(
        "SELECT site, strategy, canonical_job_id, apply_domain, full_description FROM jobs"
    ).fetchone()
    close_connection(db_path)

    assert (new, existing) == (1, 0)
    assert row["site"] == "Example Greenhouse"
    assert row["strategy"] == "direct_greenhouse"
    assert row["canonical_job_id"] == "greenhouse:123"
    assert row["apply_domain"] == "boards.greenhouse.io"
    assert row["full_description"] == "Internship role with detailed description"


def test_ashby_query_uses_current_job_posting_schema(monkeypatch):
    captured_payload = {}

    def fake_request(url, *, method="GET", payload=None, timeout=30):
        captured_payload.update(payload or {})
        return {
            "data": {
                "jobBoard": {
                    "jobPostings": [
                        {
                            "id": "posting-123",
                            "title": "Product Analyst Intern",
                            "locationName": "Remote",
                            "employmentType": "Intern",
                        }
                    ]
                }
            }
        }

    monkeypatch.setattr(direct_ats, "_request_json", fake_request)

    jobs = direct_ats._ashby_jobs({"ats": "ashby", "slug": "example"})

    assert "isListed" not in captured_payload["query"]
    assert jobs[0]["url"] == "https://jobs.ashbyhq.com/example/posting-123"


ASHBY_SOURCE = {"ats": "ashby", "slug": "example"}
ASHBY_BOARD = "https://api.ashbyhq.com/posting-api/job-board/example?includeCompensation=false"
ASHBY_URL = "https://jobs.ashbyhq.com/example/00000000-0000-4000-8000-000000000001"
ASHBY_SECOND_URL = "https://jobs.ashbyhq.com/example/00000000-0000-4000-8000-000000000002"
ASHBY_UNLISTED_URL = "https://jobs.ashbyhq.com/example/00000000-0000-4000-8000-000000000003"


def _ashby_posting(url=ASHBY_URL, **changes):
    return {
        "jobUrl": url,
        "applyUrl": f"{url}/application",
        "title": "Product Analyst Intern",
        "location": "Remote",
        "employmentType": "Intern",
        "isListed": True,
        **changes,
    }


def test_ashby_official_feed_keeps_exact_job_base_and_description_lines(monkeypatch):
    schedule = "Internship schedule:\nStart date: 2028-01-10\nEnd date: 2028-04-28"
    html_schedule = "<p>Internship schedule:</p><ul><li>Start date: 2028-06-01</li><li>End date: 2028-08-15</li></ul>"
    other_tenant = ASHBY_URL.replace("/example/", "/different/")

    def fake_request(url, *, method="GET", payload=None, timeout=30):
        assert (url, method, payload) == (ASHBY_BOARD, "GET", None)
        return {"jobs": [
            _ashby_posting(other_tenant, descriptionPlain="Other tenant's schedule"),
            _ashby_posting(applyUrl=f"{ASHBY_SECOND_URL}/application", descriptionPlain="Other job's schedule"),
            _ashby_posting(ASHBY_UNLISTED_URL, isListed=False, descriptionPlain="Unlisted job's schedule"),
            _ashby_posting(
                jobUrl=f"{ASHBY_URL}?utm_source=board", applyUrl=f"{ASHBY_URL}/application?source=board",
                descriptionPlain=schedule, descriptionHtml="<p>Plain description takes precedence.</p>",
            ),
            _ashby_posting(ASHBY_SECOND_URL, descriptionPlain="  ", descriptionHtml=html_schedule),
        ]}

    monkeypatch.setattr(direct_ats, "_request_json", fake_request)
    jobs = direct_ats._fetch_source_jobs(ASHBY_SOURCE)

    assert jobs == [
        {"url": url, "application_url": url, "title": "Product Analyst Intern", "location": "Remote",
         "description": description, "full_description": description}
        for url, description in [
            (ASHBY_URL, schedule),
            (ASHBY_SECOND_URL, "Internship schedule:\nStart date: 2028-06-01\nEnd date: 2028-08-15"),
        ]
    ]


@pytest.mark.parametrize("official", [
    OSError("unavailable"),
    ValueError("invalid JSON"),
    {"jobs": "invalid list"},
    {"jobs": [_ashby_posting(applyUrl=f"{ASHBY_SECOND_URL}/application", descriptionPlain="Wrong requisition")]},
    {"jobs": [_ashby_posting(applyUrl=f"{ASHBY_URL}/application?redirect=https://example.test/")]},
    {"jobs": [_ashby_posting(applyUrl=ASHBY_URL.replace("/example/", "/different/"))]},
    {"jobs": [_ashby_posting(applyUrl=None)]},
])
def test_ashby_unavailable_or_unbound_official_feed_falls_back_without_description(monkeypatch, official):
    calls = []

    def fake_request(url, *, method="GET", payload=None, timeout=30):
        calls.append(method)
        if method == "GET":
            assert url == ASHBY_BOARD
            if isinstance(official, Exception):
                raise official
            return official
        assert payload["variables"] == {"organizationHostedJobsPageName": "example"}
        return {"data": {"jobBoard": {"jobPostings": [{
            "id": ASHBY_URL.rsplit("/", 1)[1], "title": "Product Analyst Intern", "employmentType": "Intern",
        }]}}}

    monkeypatch.setattr(direct_ats, "_request_json", fake_request)

    assert direct_ats._ashby_jobs(ASHBY_SOURCE) == [{
        "url": ASHBY_URL, "application_url": ASHBY_URL, "title": "Product Analyst Intern",
        "location": None, "description": "Intern", "full_description": None,
    }]
    assert calls == ["GET", "POST"]


@pytest.mark.parametrize("postings", [[], [_ashby_posting(isListed=False), {"invalid": True}]])
def test_ashby_empty_or_unlisted_official_feed_does_not_fall_back(monkeypatch, postings):
    def fake_request(url, *, method="GET", payload=None, timeout=30):
        assert (url, method) == (ASHBY_BOARD, "GET")
        return {"jobs": postings}

    monkeypatch.setattr(direct_ats, "_request_json", fake_request)
    assert direct_ats._ashby_jobs(ASHBY_SOURCE) == []


def test_ashby_listed_job_without_description_preserves_employment_type(monkeypatch):
    monkeypatch.setattr(direct_ats, "_request_json", lambda url: {"jobs": [_ashby_posting()]})

    job, = direct_ats._ashby_jobs(ASHBY_SOURCE)
    assert job["description"] == "Intern"
    assert job["full_description"] is None


@pytest.mark.parametrize("slug", [None, "", "../example", "example/", "example?x=1", "example#other", "example%2Fother"])
def test_ashby_unsafe_board_slug_is_rejected_before_a_request(monkeypatch, slug):
    monkeypatch.setattr(direct_ats, "_request_json", lambda *args, **kwargs: pytest.fail("unexpected request"))

    with pytest.raises(ValueError, match="Invalid Ashby board slug"):
        direct_ats._ashby_jobs({**ASHBY_SOURCE, "slug": slug})


def test_direct_ats_counts_top_level_ashby_graphql_errors(monkeypatch):
    def fake_request(url, *, method="GET", payload=None, timeout=30):
        if method == "GET":
            raise OSError("public feed unavailable")
        slug = payload["variables"]["organizationHostedJobsPageName"]
        if slug == "broken":
            return {"errors": [{"message": "upstream resolver failed"}]}
        return {"data": {"jobBoard": {"jobPostings": []}}}

    monkeypatch.setattr(direct_ats, "_request_json", fake_request)
    monkeypatch.setattr(direct_ats.config, "load_search_config", lambda: {})
    monkeypatch.setattr(direct_ats, "init_db", lambda: None)
    monkeypatch.setattr(direct_ats, "get_connection", object)
    monkeypatch.setattr(direct_ats, "_store_jobs", lambda conn, source, jobs: (0, 0))

    result = direct_ats.run_direct_ats_discovery(
        sources=[
            {"name": "Broken Ashby", "ats": "ashby", "slug": "broken"},
            {"name": "Working Ashby", "ats": "ashby", "slug": "working"},
        ]
    )

    with pytest.raises(RuntimeError, match="Ashby GraphQL error: upstream resolver failed"):
        direct_ats._ashby_jobs({"ats": "ashby", "slug": "broken"})
    assert result["sources"] == 2
    assert result["errors"] == 1
