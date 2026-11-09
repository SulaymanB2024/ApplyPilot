# SPDX-License-Identifier: AGPL-3.0-only
"""Reviewed account policy and posting provenance for runtime assembly.

Only this non-secret policy document and the two opt-in behavior settings enter
the execution fingerprint. Credential vaults, mailbox settings and session
contents are deliberately outside that read boundary.
"""
from __future__ import annotations

import hashlib
import json
import fcntl
import os
import re
import stat
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from applypilot.accounts.email_verify import VerificationLinkRule
from applypilot.accounts.signup import AccountError, AccountPolicy
from applypilot.aggregation.timing import Deadline, instant
from applypilot.copilot.settings import CopilotSettings
from applypilot.platforms import PlatformMatch, ReviewedSourceBinding, https_origin, resolve_platform

SCHEMA = "applypilot.account-policies.v1"
_POLICY_FIELDS = {"sender_domains", "verification_links", "allowed_terms", "otp_pattern", "subject_pattern", "auth_endpoints"}
_DEFAULT_SUBJECT = AccountPolicy().verification_subject_pattern
_DOMAIN = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+")


def account_namespace(match: PlatformMatch) -> str:
    return match.platform_id + ":" + match.tenant


def posting_source_binding(job: Any) -> PlatformMatch | None:
    """Use exact ATS identity, or an actual qualified/reviewed inbox observation.

    Fit/matched flags are never source review. Unknown employer paths inherit
    only the exact destination retained by a reviewed capture or qualified
    public release; discovery cannot manufacture broader account paths.
    """
    known = resolve_platform(job.url)
    if known is not None:
        return known
    row = job.metadata
    if (not isinstance(row, Mapping) or row.get("actionable") is not True or row.get("advanceable") is not True
            or row.get("verification_state") != "first_party_resolved"
            or row.get("opportunity_kind") != "posted_employment" or not row.get("posting_id")):
        return None
    now = datetime.now(UTC)
    observations = row.get("observations") or []
    if not isinstance(observations, (list, tuple)):
        return None
    try:
        if Deadline.from_dict(row.get("deadline") or {}).expired(now):
            return None
    except (ValueError, TypeError):
        return None
    for observation in reversed(observations):
        if not isinstance(observation, Mapping):
            continue
        evidence = observation.get("metadata") or {}
        if (not isinstance(evidence, Mapping) or not observation.get("source_job_id")
                or observation.get("verification_state") != "first_party_resolved"
                or observation.get("opportunity_kind") != "posted_employment"
                or https_origin(str(observation.get("application_url") or "")) != https_origin(job.url)
                or str(observation.get("application_url") or "").rstrip("/") != job.url.rstrip("/")):
            continue
        source = observation.get("source")
        reviewed = source == "reviewed_capture" and evidence.get("capture_reviewed") is True
        qualified = (source == "internshipdeadlines" and bool(evidence.get("release_id"))
                     and bool(evidence.get("release_expires_at")) and bool(evidence.get("validation_provenance")))
        if not (reviewed or qualified) or evidence.get("availability") in {"closed", "withdrawn"}:
            continue
        try:
            if instant(str(observation.get("observed_at") or "")) > now:
                continue
            if any(evidence.get(key) and instant(str(evidence[key])) <= now for key in (
                "release_expires_at", "publication_permission_expires_at", "source_fresh_until",
            )):
                continue
        except (ValueError, TypeError):
            continue
        binding = ReviewedSourceBinding(str(job.employer).casefold().strip(), str(row.get("requisition_id") or row["posting_id"]),
                                        job.url, reviewed=True)
        return resolve_platform(job.url, binding)
    return None


def _duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise AccountError("verification_policy_unconfigured")
        result[key] = value
    return result


def _strings(value: Any, *, maximum: int = 100) -> list[str]:
    if (not isinstance(value, list) or len(value) > maximum
            or any(not isinstance(item, str) or not item.strip() or item != item.strip() or len(item) > 2048
                   for item in value) or len(set(value)) != len(value)):
        raise ValueError("invalid policy list")
    return value


def _read_policy_document(app_dir: Path) -> dict[str, Any]:
    path = Path(app_dir) / "accounts" / "policies.json"
    try:
        if path.stat().st_size > 1_048_576:
            raise ValueError("policy document too large")
        document = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_duplicates)
    except FileNotFoundError:
        return {"schema_version": SCHEMA, "policies": {}}
    except (OSError, ValueError, UnicodeError):
        raise AccountError("verification_policy_unconfigured") from None

    return document


def _validate_policy_document(document: Any) -> dict[str, Any]:
    try:
        if (not isinstance(document, dict) or set(document) != {"schema_version", "policies"}
                or document["schema_version"] != SCHEMA or not isinstance(document["policies"], dict)
                or len(document["policies"]) > 500):
            raise ValueError("invalid policy schema")
        policies = {}
        for namespace, entry in document["policies"].items():
            if (not isinstance(namespace, str) or not namespace or ":" not in namespace
                    or namespace != namespace.strip() or any(ord(char) < 32 for char in namespace)
                    or not isinstance(entry, dict) or set(entry) - _POLICY_FIELDS
                    or not {"sender_domains", "verification_links", "allowed_terms"}.issubset(entry)):
                raise ValueError("invalid policy entry")
            senders = _strings(entry["sender_domains"])
            if not senders or any(not _DOMAIN.fullmatch(domain) for domain in senders):
                raise ValueError("invalid sender domain")
            terms = _strings(entry["allowed_terms"])
            links = entry["verification_links"]
            if not isinstance(links, list) or len(links) > 100:
                raise ValueError("invalid verification rules")
            canonical_links = []
            for rule in links:
                if (not isinstance(rule, dict) or set(rule) != {"host", "path_pattern"}
                        or not isinstance(rule["host"], str) or not _DOMAIN.fullmatch(rule["host"])
                        or not isinstance(rule["path_pattern"], str) or len(rule["path_pattern"]) > 2048
                        or not rule["path_pattern"].lstrip("^").startswith("/")
                        or not re.search(r"verify|verification|confirm|activat|validat|auth", rule["path_pattern"], re.IGNORECASE)):
                    raise ValueError("invalid verification rule")
                re.compile(rule["path_pattern"])
                canonical_links.append({"host": rule["host"], "path_pattern": rule["path_pattern"]})
            otp, subject = entry.get("otp_pattern"), entry.get("subject_pattern", _DEFAULT_SUBJECT)
            if ((otp is not None and (not isinstance(otp, str) or not otp or len(otp) > 2048))
                    or not isinstance(subject, str) or not subject or len(subject) > 2048):
                raise ValueError("invalid verification pattern")
            if otp:
                re.compile(otp)
            re.compile(subject)
            if not links and not otp:
                raise ValueError("verification method missing")
            policies[namespace] = {"sender_domains": sorted(senders), "allowed_terms": sorted(terms),
                                   "verification_links": sorted(canonical_links, key=lambda rule: (rule["host"], rule["path_pattern"])),
                                   "otp_pattern": otp, "subject_pattern": subject}
            # Omission preserves the canonical fingerprint of existing v1 policies.
            if "auth_endpoints" in entry:
                endpoints = _strings(entry["auth_endpoints"])
                if any(not https_origin(endpoint) or urlsplit(endpoint).query or urlsplit(endpoint).fragment
                       for endpoint in endpoints):
                    raise ValueError("invalid auth endpoint")
                policies[namespace]["auth_endpoints"] = sorted(endpoints)
        return {"schema_version": SCHEMA, "policies": policies}
    except (KeyError, TypeError, ValueError, re.error):
        raise AccountError("verification_policy_unconfigured") from None


def _policy_document(app_dir: Path) -> dict[str, Any]:
    return _validate_policy_document(_read_policy_document(app_dir))


def _auth_endpoint_allowed(match: PlatformMatch, endpoint: str) -> bool:
    """Bind an explicitly configured auth POST without granting page navigation.

    A shared API or arbitrary same-host path is not tenant evidence. Endpoints
    require a known auth operation and the exact posting's tenant/site prefix.
    Workday's separate auth gateway is scoped by its employer host and key.
    """
    if (not https_origin(endpoint) or https_origin(endpoint) not in match.auth_origins
            or match.same_application(endpoint)):
        return False
    parsed = urlsplit(endpoint)
    if parsed.query or parsed.fragment or not re.search(
        r"/(?:login|sign[-_]?in|register|sign[-_]?up|create[-_]?account|verify[-_]?email|confirm[-_]?email|graphql)(?:\.ftl)?/?$",
        parsed.path, re.IGNORECASE,
    ):
        return False
    if match.permits(endpoint, phase="auth"):
        return True
    if match.platform_id == "workday":
        employer = (urlsplit(match.canonical_job_url).hostname or "").split(".", 1)[0]
        if re.fullmatch(r"/wday/authgwy/" + re.escape(employer) + r"/(?:login|register|createAccount|verifyEmail)", parsed.path):
            return True
    return bool(match._auth_prefix and parsed.path.startswith(match._auth_prefix.rstrip("/") + "/")
                and _verification_tenant(match, endpoint))


def _policy_for_entry(match: PlatformMatch, entry: dict[str, Any]) -> AccountPolicy:
    origins = set(match.application_origins) | set(match.auth_origins)
    if (any("https://" + rule["host"] not in origins for rule in entry["verification_links"])
            or any(not _auth_endpoint_allowed(match, endpoint) for endpoint in entry.get("auth_endpoints", []))):
        raise AccountError("verification_policy_unconfigured")
    links = tuple(_TenantVerificationRule(rule["host"], rule["path_pattern"], match) for rule in entry["verification_links"])
    return AccountPolicy(
        application_hosts=tuple(urlsplit(origin).hostname for origin in match.application_origins),
        auth_hosts=tuple(urlsplit(origin).hostname for origin in match.auth_origins),
        sender_domains=tuple(entry["sender_domains"]), verification_links=links,
        allowed_terms=tuple(entry["allowed_terms"]), otp_pattern=entry["otp_pattern"],
        verification_subject_pattern=entry["subject_pattern"], tenant_namespace=account_namespace(match),
        url_validator=lambda url, phase: match.permits(url, phase=phase),
        auth_endpoints=tuple(entry.get("auth_endpoints", ())),
    )


def configure_account_policy(app_dir: Path, match: PlatformMatch, entry: Mapping[str, Any]) -> AccountPolicy:
    """Validate one tenant policy and atomically retain every other v1 entry."""
    namespace = account_namespace(match)
    checked = _validate_policy_document({"schema_version": SCHEMA, "policies": {namespace: dict(entry)}})
    policy = _policy_for_entry(match, checked["policies"][namespace])
    directory = Path(app_dir) / "accounts"
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid():
        raise AccountError("account_policy_directory_invalid")
    os.chmod(directory, 0o700)
    descriptor = os.open(directory / "policy.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        lock = os.fstat(descriptor)
        if not stat.S_ISREG(lock.st_mode) or lock.st_uid != os.getuid() or stat.S_IMODE(lock.st_mode) != 0o600:
            raise AccountError("account_policy_permissions_invalid")
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        document = _read_policy_document(app_dir)
        _validate_policy_document(document)
        document["policies"][namespace] = checked["policies"][namespace]
        encoded = json.dumps(document, indent=2, sort_keys=True) + "\n"
        if len(encoded.encode()) > 1_048_576:
            raise AccountError("verification_policy_unconfigured")
        temporary_descriptor, temporary = tempfile.mkstemp(prefix=".policy-", dir=directory)
        try:
            with os.fdopen(temporary_descriptor, "w", encoding="utf-8") as output:
                output.write(encoded)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, directory / "policies.json")
        finally:
            Path(temporary).unlink(missing_ok=True)
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)
    return policy


def _verification_tenant(match: PlatformMatch, url: str) -> bool:
    parsed = urlsplit(url)
    query = parse_qs(parsed.query)
    if any(values != [match.posting_id] for key, values in query.items()
           if re.sub(r"[^a-z0-9]", "", key.casefold()) in {"job", "jobid", "reqid", "requisitionid", "careerjobreqid"}):
        return False
    if match.platform_id == "successfactors" and "/" in match.tenant:
        return [value.casefold() for value in query.get("company", [])] == [match.tenant.split("/", 1)[1]]
    prefix = match._auth_prefix
    if prefix and match.platform_id in {"workday", "smartrecruiters", "oracle", "taleo"}:
        return parsed.path.startswith(prefix.rstrip("/") + "/")
    if match.platform_id in {"greenhouse", "lever", "ashby", "workable", "jobvite"}:
        return parsed.path.split("/")[1:2] == [match.tenant]
    if match.platform_id == "employer" and re.search(r"/(?:jobs?|careers?|positions?)/", parsed.path):
        return parsed.path.startswith(urlsplit(match.canonical_job_url).path.rstrip("/") + "/")
    return True


@dataclass(frozen=True)
class _TenantVerificationRule(VerificationLinkRule):
    match: PlatformMatch = field(repr=False, compare=False)

    def allows(self, link: str) -> bool:
        return bool(https_origin(link) and super().allows(link) and _verification_tenant(self.match, link))


def load_account_policy(app_dir: Path, match: PlatformMatch) -> AccountPolicy:
    """Resolve a reviewed tenant entry without inventing email-provider trust."""
    entry = _policy_document(app_dir)["policies"].get(account_namespace(match))
    if entry is None:
        raise AccountError("verification_policy_unconfigured")
    return _policy_for_entry(match, entry)


def execution_policy_fingerprint(app_dir: Path) -> str:
    """Hash only behavior opt-ins and canonical reviewed account policies."""
    settings = CopilotSettings.load(Path(app_dir))
    payload = {"automatic_grounded_narratives": settings.automatic_grounded_narratives,
               "automatic_employer_accounts": settings.automatic_employer_accounts,
               "account_policies": _policy_document(Path(app_dir))}
    if settings.automatic_application_answers:
        from applypilot.answers.response_policy import load_response_policy

        policy = load_response_policy(Path(app_dir), settings=settings)
        payload["autonomous_response_policy"] = {"enabled": policy.enabled, "fingerprint": policy.fingerprint}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
