# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline employer application identities; recognition is not qualification.

This registry grants neither source provenance nor account/submission authority.
A recipe can suggest selectors without establishing an application identity.
Unknown employer sites require an explicitly reviewed source binding, and retain
an exact URL allowlist rather than acquiring trust from their hostname.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from typing import Literal
from urllib.parse import SplitResult, parse_qsl, unquote, urlencode, urljoin, urlsplit, urlunsplit

_SEGMENT = r"[A-Za-z0-9][A-Za-z0-9_.-]*"
_TENANT = r"[A-Za-z0-9][A-Za-z0-9_-]*"
_ASHBY_TENANT = rf"{_TENANT}(?:%20{_TENANT})*"
_UUID = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
_TRACKING = frozenset({"source", "gh_src", "lever-source", "lever-origin", "ref", "referrer"})
_REDIRECT_KEYS = frozenset({
    "redirect", "redirecturl", "redirecturi", "return", "returnurl", "returnto", "next",
    "continue", "url", "destination", "target", "callback", "callbackurl", "relaystate",
})
_JOB_KEYS = frozenset({"job", "jobid", "ghjid", "reqid", "requisitionid", "careerjobreqid", "postingid", "positionid"})
_BOARD_HOSTS = frozenset({
    "linkedin.com", "indeed.com", "indeed.co.uk", "indeed.ca", "indeed.com.au", "indeed.de",
    "indeed.fr", "indeed.nl", "indeed.co.in", "indeed.co.jp", "indeed.com.br", "indeed.es",
    "indeed.it", "indeed.com.mx", "indeed.com.sg", "indeed.ie", "indeed.ch", "indeed.se",
})


def _key(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def _https_url(url: str) -> SplitResult | None:
    if not isinstance(url, str) or not url or any(ord(c) <= 32 or ord(c) == 127 for c in url):
        return None
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        if (parsed.scheme != "https" or parsed.username is not None or parsed.password is not None
                or parsed.port not in {None, 443} or not host or host.endswith(".")
                or not re.fullmatch(r"[a-zA-Z0-9.-]+", host) or "\\" in url
                or any(not label or label.startswith("-") or label.endswith("-") for label in host.split("."))):
            return None
        if parsed.fragment and not re.fullmatch(r"[A-Za-z0-9_-]+", parsed.fragment):
            return None
        decoded = parsed.path
        for _ in range(3):
            if re.search(r"%(?:2f|5c|00)", decoded, re.IGNORECASE):
                return None
            changed = unquote(decoded)
            if changed == decoded:
                break
            decoded = changed
        if any(part in {".", ".."} for part in decoded.split("/")) or "//" in parsed.path:
            return None
        if any(ord(c) < 32 or ord(c) == 127 for c in decoded):
            return None
        pairs = parse_qsl(parsed.query, keep_blank_values=True, max_num_fields=100)
        if len({_key(k) for k, _ in pairs}) != len(pairs):
            return None
        if any(not k or any(ord(c) < 32 or ord(c) == 127 for c in k + v) for k, v in pairs):
            return None
        return parsed._replace(netloc=host.lower())
    except (ValueError, UnicodeError):
        return None


def https_origin(url: str) -> str:
    """Return a strict HTTPS origin, or an empty string for an unsafe URL."""
    parsed = _https_url(url)
    return f"https://{parsed.hostname}" if parsed else ""


def _job_board(host: str) -> bool:
    return any(host == suffix or host.endswith("." + suffix) for suffix in _BOARD_HOSTS)


def is_excluded_application(url: str) -> bool:
    """Distinguish excluded native job boards from unknown employer websites."""
    try:
        return _job_board((urlsplit(url).hostname or "").lower().rstrip("."))
    except (TypeError, ValueError):
        return False


def _query(parsed: SplitResult) -> dict[str, str]:
    return dict(parse_qsl(parsed.query, keep_blank_values=True, max_num_fields=100))


def _url_key(url: str) -> str:
    parsed = _https_url(url)
    if parsed is None:
        return ""
    pairs = [(k, v) for k, v in _query(parsed).items() if not k.lower().startswith("utm_") and k not in _TRACKING]
    return urlunsplit(("https", parsed.netloc, parsed.path.rstrip("/") or "/", urlencode(sorted(pairs)), ""))


@dataclass(frozen=True)
class ReviewedSourceBinding:
    """A caller's explicit review of one employer posting and its exact routes.

    Construct this only from reviewed source provenance; a selector recipe,
    observed redirect or arbitrary page content is not such a review.
    """

    employer_id: str
    posting_id: str
    canonical_job_url: str
    application_urls: tuple[str, ...] = ()
    auth_urls: tuple[str, ...] = ()
    reviewed: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "application_urls", tuple(self.application_urls))
        object.__setattr__(self, "auth_urls", tuple(self.auth_urls))


@dataclass(frozen=True)
class PlatformMatch:
    platform_id: str
    tenant: str
    posting_id: str
    canonical_job_url: str
    application_origins: tuple[str, ...]
    auth_origins: tuple[str, ...]
    _application_urls: tuple[str, ...] = field(default=(), repr=False)
    _auth_urls: tuple[str, ...] = field(default=(), repr=False)
    _auth_prefix: str = field(default="", repr=False)
    publication_id: str = field(default="", repr=False)

    def __post_init__(self) -> None:
        for name in ("application_origins", "auth_origins", "_application_urls", "_auth_urls"):
            object.__setattr__(self, name, tuple(getattr(self, name)))

    @property
    def identity(self) -> tuple[str, str, str]:
        return self.platform_id, self.tenant, self.posting_id

    @property
    def employer_id(self) -> str:
        return self.tenant

    @property
    def allowed_application_origins(self) -> tuple[str, ...]:
        return self.application_origins

    @property
    def allowed_auth_origins(self) -> tuple[str, ...]:
        return self.auth_origins

    @property
    def recipe_name(self) -> str | None:
        return None if self.platform_id == "employer" else {"oracle": "oracle_hcm"}.get(self.platform_id, self.platform_id)

    def same_application(self, url: str) -> bool:
        parsed = _https_url(url)
        if parsed is None or https_origin(url) not in self.application_origins:
            return False
        if not _bound_query_matches(parsed, self):
            return False
        if any(_key(k) in _REDIRECT_KEYS for k in _query(parsed)):
            return False
        candidate = _known_match(url)
        if candidate is not None:
            if self.platform_id == 'smartrecruiters' and self.publication_id:
                publication_path = f'/oneclick-ui/company/{self.tenant}/publication/{self.publication_id}'
                if (parsed.path.rstrip('/').casefold() == publication_path.casefold()
                        and candidate.identity == (self.platform_id, self.tenant, self.publication_id)):
                    return True
            return candidate.identity == self.identity
        return _url_key(url) in self._application_urls

    def permits(self, url: str, phase: Literal["application", "auth"] = "application") -> bool:
        """Bound application routes, or tenant-scoped authentication for that job."""
        if phase not in {"application", "auth"}:
            return False
        if self.same_application(url):
            return True
        if phase != "auth":
            return False
        parsed = _https_url(url)
        if parsed is None or https_origin(url) not in self.auth_origins or not _bound_query_matches(parsed, self):
            return False
        # An account redirect cannot launder a second requisition or origin.
        for k, value in _query(parsed).items():
            if _key(k) in _REDIRECT_KEYS and not self.same_application(urljoin(url, value)):
                return False
        candidate = _known_match(url)
        if candidate is not None:
            return candidate.identity == self.identity
        application = _application_before_auth(parsed)
        if application is not None and application.identity != self.identity:
            return False
        if _url_key(url) in self._auth_urls:
            return True
        return _auth_path(self, parsed.path)


def _query_matches(parsed: SplitResult, posting_id: str) -> bool:
    return all(value == posting_id for k, value in _query(parsed).items() if _key(k) in _JOB_KEYS)


def _bound_query_matches(parsed: SplitResult, match: PlatformMatch) -> bool:
    query = _query(parsed)
    if not _query_matches(parsed, match.posting_id):
        return False
    if match.platform_id == "smartrecruiters" and query.get("dcr_ci", match.tenant).casefold() != match.tenant:
        return False
    if match.platform_id == "successfactors" and "company" in query:
        return query["company"].casefold() == match.tenant.split("/", 1)[-1]
    return True


def _match(platform: str, tenant: str, posting: str, parsed: SplitResult, *, path: str | None = None,
           query: str = "", auth_prefix: str = "", origins: tuple[str, ...] = ()) -> PlatformMatch | None:
    if not _query_matches(parsed, posting) or any(_key(k) in _REDIRECT_KEYS for k in _query(parsed)):
        return None
    origin = f"https://{parsed.hostname}"
    allowed = origins or (origin,)
    return PlatformMatch(platform, tenant, posting,
                         urlunsplit(("https", parsed.netloc, path or parsed.path.rstrip("/"), query, "")),
                         allowed, (origin,), _auth_prefix=auth_prefix)


def _known_match(url: str) -> PlatformMatch | None:
    parsed = _https_url(url)
    if parsed is None:
        return None
    host, path, query = parsed.hostname or "", parsed.path.rstrip("/"), _query(parsed)
    greenhouse = re.fullmatch(r"(?:job-boards|boards)(\.eu)?\.greenhouse\.io", host)
    if greenhouse:
        found = re.fullmatch(rf"/({_TENANT})/jobs/(\d+)(?:/(?:apply|application))?", path)
        if found:
            tenant, posting = found.groups()
        elif path in {"/embed/job_app", "/job_app"} and re.fullmatch(_TENANT, query.get("for", "")) and query.get("token", "").isdigit():
            tenant, posting = query["for"], query["token"]
        else:
            return None
        region = greenhouse.group(1) or ""
        origins = tuple(f"https://{prefix}{region}.greenhouse.io" for prefix in ("boards", "job-boards"))
        return _match("greenhouse", tenant.casefold(), posting, parsed, path=f"/{tenant}/jobs/{posting}", origins=origins)
    if host in {"jobs.lever.co", "jobs.eu.lever.co", "jobs.ashbyhq.com"}:
        family = "ashby" if host == "jobs.ashbyhq.com" else "lever"
        suffix = "application" if family == "ashby" else "apply"
        tenant_pattern = _ASHBY_TENANT if family == "ashby" else _TENANT
        found = re.fullmatch(rf"/({tenant_pattern})/({_UUID})(?:/{suffix})?", path)
        if found:
            tenant, posting = found.groups()
            return _match(family, tenant.casefold(), posting.lower(), parsed, path=f"/{tenant}/{posting.lower()}")
        return None
    if re.fullmatch(r"[a-z0-9-]+(?:\.wd\d+)?\.myworkday(?:jobs|site)\.com", host):
        parts = path.strip("/").split("/")
        if parts.count("job") != 1:
            return None
        position = parts.index("job")
        prefix, tail = parts[:position], parts[position + 1:]
        if "apply" in tail:
            end = tail.index("apply")
            if any(part not in {"apply", "applyManually", "useMyLastApplication", "autofillWithResume"} for part in tail[end:]):
                return None
            tail = tail[:end]
        if not tail or not all(re.fullmatch(_SEGMENT, part) for part in prefix) or any(not part for part in tail):
            return None
        posting = unquote(tail[-1]).rsplit("_", 1)[-1]
        # An account/search route without a requisition is never an application.
        if not re.fullmatch(r"[A-Za-z]*-?\d[A-Za-z0-9.-]*", posting):
            return None
        board = prefix[1:] if prefix and re.fullmatch(r"[a-z]{2}-[A-Z]{2}", prefix[0]) else prefix
        if not board:
            return None
        tenant = host + "/" + "/".join(board)
        return _match("workday", tenant, posting, parsed, path="/" + "/".join(prefix + ["job"] + tail),
                      auth_prefix="/" + "/".join(prefix))
    if host == "jobs.smartrecruiters.com":
        found = re.fullmatch(rf"/oneclick-ui/company/({_TENANT})/publication/({_SEGMENT})", path)
        if found:
            tenant, posting = found.groups()
            prefix = f"/oneclick-ui/company/{tenant}"
            canonical = path
        else:
            found = re.fullmatch(rf"/({_TENANT})/(\d+)(?:-[^/]+)?", path)
            if not found:
                return None
            tenant, posting = found.groups()
            prefix, canonical = f"/oneclick-ui/company/{tenant}", f"/{tenant}/{posting}"
        if query.get("dcr_ci", tenant).casefold() != tenant.casefold():
            return None
        return _match("smartrecruiters", tenant.casefold(), posting, parsed, path=canonical, auth_prefix=prefix)
    if host == "apply.workable.com":
        found = re.fullmatch(rf"/({_TENANT})/j/([A-Za-z0-9-]+)(?:/apply)?", path)
        if found:
            tenant, posting = found.groups()
            return _match("workable", tenant.casefold(), posting, parsed, path=f"/{tenant}/j/{posting}", auth_prefix=f"/{tenant}")
    workable = re.fullmatch(r"([a-z0-9-]+)\.workable\.com", host)
    if workable and workable.group(1) != "apply":
        found = re.fullmatch(r"/jobs/(\d+)(?:/apply)?", path)
        if found:
            return _match("workable", workable.group(1), found.group(1), parsed, path=f"/jobs/{found.group(1)}")
    bamboo = re.fullmatch(r"([a-z0-9-]+)\.bamboohr\.com", host)
    if bamboo:
        found = re.fullmatch(rf"/careers/(?:{_SEGMENT}/job/)?(\d+)(?:/apply)?", path)
        posting = found.group(1) if found else query.get("id", "") if path == "/jobs/view.php" else ""
        if posting.isdigit():
            return _match("bamboohr", bamboo.group(1), posting, parsed, path=f"/careers/{posting}")
    if host == "jobs.jobvite.com":
        found = re.fullmatch(rf"/({_TENANT})/job/({_SEGMENT})(?:/(?!apply$){_SEGMENT})?(?:/apply)?", path)
        if found and path.split("/")[-1].casefold() not in {"contact", "signup", "login", "register", "search"}:
            tenant, posting = found.groups()
            return _match("jobvite", tenant.casefold(), posting, parsed, path=f"/{tenant}/job/{posting}", auth_prefix=f"/{tenant}")
    if re.fullmatch(r"[a-z0-9-]+\.icims\.com", host):
        found = re.fullmatch(rf"/jobs/(\d+)(?:/(?:{_SEGMENT}/)?(?:job|apply|application))?", path)
        if found:
            posting = found.group(1)
            return _match("icims", host, posting, parsed, path=f"/jobs/{posting}", auth_prefix=f"/jobs/{posting}")
    if re.fullmatch(r"[a-z0-9.-]+\.oraclecloud\.com", host):
        found = re.fullmatch(rf"(/hcmUI/CandidateExperience/{_SEGMENT}/sites/({_SEGMENT}))/(?:job|apply)/(\d+)(?:/application)?", path)
        if found:
            prefix, site, posting = found.groups()
            return _match("oracle", host + "/" + site, posting, parsed, path=f"{prefix}/job/{posting}", auth_prefix=prefix)
    if re.fullmatch(r"[a-z0-9-]+\.taleo\.net", host):
        found = re.fullmatch(rf"(/careersection/({_SEGMENT}))/(?:jobapply|jobdetail)\.ftl", path)
        posting = query.get("job", "")
        if found and re.fullmatch(_SEGMENT, posting):
            prefix, site = found.groups()
            return _match("taleo", host + "/" + site, posting, parsed, path=f"{prefix}/jobdetail.ftl",
                          query=urlencode({"job": posting}), auth_prefix=prefix)
    if re.fullmatch(r"[a-z0-9.-]+\.successfactors\.(?:com|eu)", host):
        found = re.fullmatch(rf"/career(?:/{_SEGMENT})*/job/{_SEGMENT}/(\d+)(?:/apply)?", path)
        if found:
            return _match("successfactors", host, found.group(1), parsed, path=path.removesuffix("/apply"), auth_prefix="/career")
        posting, company = query.get("career_job_req_id", ""), query.get("company", "")
        if (path == "/career" and posting.isdigit() and re.fullmatch(_TENANT, company)
                and query.get("career_ns") in {"job_listing", "job_application"}):
            return _match("successfactors", host + "/" + company.casefold(), posting, parsed,
                          query=urlencode({"company": company, "career_ns": "job_listing", "career_job_req_id": posting}),
                          auth_prefix="/career")
    return None


def _auth_path(match: PlatformMatch, path: str) -> bool:
    prefix = re.escape(match._auth_prefix)
    if match.platform_id == "workday" and prefix:
        return bool(re.fullmatch(prefix + r"/(?:login|signIn|createAccount|forgotPassword|userHome)", path.rstrip("/")))
    if match.platform_id == "smartrecruiters" and prefix:
        return bool(re.fullmatch(prefix + r"/(?:login|sign-in|signin|signup|register|create-account)", path.rstrip("/")))
    if match.platform_id == "icims" and prefix:
        return bool(re.fullmatch(prefix + rf"(?:/{_SEGMENT})?/(?:login|register)", path.rstrip("/")))
    if match.platform_id == "oracle" and prefix:
        return bool(re.fullmatch(prefix + r"/(?:login|sign-in|register)", path.rstrip("/")))
    if match.platform_id == "taleo" and prefix:
        return bool(re.fullmatch(prefix + r"/(?:login|register|candidateprofile)\.ftl", path.rstrip("/")))
    return False


def _application_before_auth(parsed: SplitResult) -> PlatformMatch | None:
    if not re.search(r"/(?:login|sign-in|signin|signup|register|create-account)/?$", parsed.path):
        return None
    prefix = parsed.path.rstrip("/").rsplit("/", 1)[0]
    for path in (prefix, prefix + "/job"):
        candidate = _known_match(urlunsplit(parsed._replace(path=path)))
        if candidate is not None:
            return candidate
    return None


def _source_binding(value: ReviewedSourceBinding | Mapping[str, object]) -> ReviewedSourceBinding | None:
    if isinstance(value, ReviewedSourceBinding):
        result = value
    elif isinstance(value, Mapping):
        if value.get("reviewed") is not True:
            return None
        applications, auth = value.get("application_urls", ()), value.get("auth_urls", ())
        if not isinstance(applications, (tuple, list)) or not isinstance(auth, (tuple, list)):
            return None
        if not all(isinstance(url, str) for url in (*applications, *auth)):
            return None
        result = ReviewedSourceBinding(str(value.get("employer_id") or ""), str(value.get("posting_id") or ""),
                                       str(value.get("canonical_job_url") or ""), tuple(applications), tuple(auth), True)
    else:
        return None
    return result if result.reviewed is True and result.employer_id.strip() and result.posting_id.strip() else None


def _custom_job_url(url: str) -> bool:
    parsed = _https_url(url)
    if parsed is None or is_excluded_application(url):
        return False
    parts = parsed.path.strip("/").split("/")
    forbidden = {"contact", "contact-us", "signup", "sign-up", "login", "register", "talent-community", "talent-network"}
    if any(part.casefold() in forbidden for part in parts):
        return False
    if parts[-1].casefold() in {"apply", "application"}:
        parts = parts[:-1]
    return (len(parts) >= 2 and any(re.fullmatch(r"jobs?|careers?|positions?|openings?|opportunities|apply|applications?", p, re.IGNORECASE) for p in parts[:-1])
            and parts[-1].casefold() not in {"jobs", "careers", "search", "contact", "register", "signup"})


def _contains_posting(url: str, posting_id: str) -> bool:
    parsed = _https_url(url)
    return bool(parsed and (posting_id in unquote(parsed.path).split("/")
                            or any(_key(k) in _JOB_KEYS and value == posting_id for k, value in _query(parsed).items())))


def _custom_alias(canonical: str, candidate: str, posting_id: str) -> bool:
    if _url_key(canonical) == _url_key(candidate):
        return True
    if _contains_posting(canonical, posting_id):
        return _contains_posting(candidate, posting_id)
    source, target = _https_url(canonical), _https_url(candidate)
    return bool(source and target and (target.path.startswith(source.path.rstrip("/") + "/")
                                       or _contains_posting(candidate, posting_id)))


def resolve_platform(url: str, source_binding: PlatformMatch | ReviewedSourceBinding | Mapping[str, object] | None = None) -> PlatformMatch | None:
    """Recognize one exact posting, optionally pinned by reviewed source identity."""
    parsed = _https_url(url)
    if parsed is None or is_excluded_application(url):
        return None
    if isinstance(source_binding, PlatformMatch):
        return source_binding if source_binding.permits(url, phase="auth") else None
    known = _known_match(url)
    if source_binding is None:
        return known
    binding = _source_binding(source_binding)
    if binding is None:
        return None
    source = _known_match(binding.canonical_job_url)
    if source is not None:
        # A reviewed alias cannot turn another known requisition into this one.
        if source.posting_id != binding.posting_id:
            return None
        if any(https_origin(item) not in source.auth_origins for item in binding.auth_urls):
            return None
        if any(_known_match(item) is not None and not source.same_application(item) for item in binding.auth_urls):
            return None
        source = replace(source, _auth_urls=tuple(_url_key(item) for item in binding.auth_urls))
        return source if source.permits(url, phase="auth") else None
    if not _custom_job_url(binding.canonical_job_url):
        return None
    origin = https_origin(binding.canonical_job_url)
    applications = (binding.canonical_job_url, *binding.application_urls)
    if any(not _custom_job_url(item) or https_origin(item) != origin
           or not _custom_alias(binding.canonical_job_url, item, binding.posting_id) for item in applications):
        return None
    if any(https_origin(item) != origin or _job_board(urlsplit(item).hostname or "") for item in binding.auth_urls):
        return None
    if any(re.search(r"/(?:jobs?|careers?|positions?|openings?)/", urlsplit(item).path, re.IGNORECASE)
           and not _custom_alias(binding.canonical_job_url, item, binding.posting_id) for item in binding.auth_urls):
        return None
    match = PlatformMatch("employer", binding.employer_id, binding.posting_id, _url_key(binding.canonical_job_url),
                          (origin,), (origin,), tuple(_url_key(item) for item in applications),
                          tuple(_url_key(item) for item in binding.auth_urls))
    return match if match.permits(url, phase="auth") else None


def public_board_source(url: str) -> tuple[str, str] | None:
    """Core public-board API routing only; never source-provenance approval."""
    parsed = _https_url(url)
    if parsed is None or parsed.query or parsed.fragment:
        return None
    found = re.fullmatch(rf"/({_TENANT})/?", parsed.path)
    if found is None:
        return None
    host = parsed.hostname or ""
    if host in {"boards.greenhouse.io", "job-boards.greenhouse.io"}:
        return "greenhouse", found.group(1)
    if host == "jobs.lever.co":
        return "lever", found.group(1)
    if host == "jobs.ashbyhq.com":
        return "ashby", found.group(1)
    return None
