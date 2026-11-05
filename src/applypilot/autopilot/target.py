# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Narrow discovery to one explicit job without granting execution authority."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from copy import deepcopy
from dataclasses import dataclass

from applypilot.identity import canonical_posting_url

from .runner import DiscoveryBatch, Posting


class TargetSelectionError(ValueError):
    """The requested ID and URL do not identify exactly one discovered job."""


def _text(value: str | None) -> bool:
    return isinstance(value, str) and bool(value.strip()) and not any(
        ord(character) < 32 or ord(character) == 127 for character in value
    )


@dataclass(frozen=True)
class ApplicationTarget:
    job_id: str
    url: str

    def __post_init__(self) -> None:
        if not _text(self.job_id) or not _text(self.url):
            raise TargetSelectionError("--only-job-id and --only-job-url require nonempty values together")
        try:
            canonical = canonical_posting_url(self.url)
        except ValueError:
            raise TargetSelectionError("--only-job-url must be an absolute HTTP(S) URL without credentials") from None
        object.__setattr__(self, "job_id", self.job_id.strip())
        object.__setattr__(self, "url", canonical)

    @classmethod
    def from_options(cls, job_id: str | None, url: str | None) -> ApplicationTarget | None:
        if job_id is None and url is None:
            return None
        if not isinstance(job_id, str) or not isinstance(url, str):
            raise TargetSelectionError("--only-job-id and --only-job-url require nonempty values together")
        return cls(job_id, url)


def scope_discovery(
    discover: Callable[[], DiscoveryBatch | Iterable[Posting]], target: ApplicationTarget | None,
) -> Callable[[], DiscoveryBatch | Iterable[Posting]]:
    """Keep all normal runner guards; exhaust discovery before returning a job.

    A matching URL under another ID, or a matching ID under another URL, is an
    identity conflict even if an otherwise matching row is also present.
    """
    if target is None:
        return discover

    def scoped() -> DiscoveryBatch:
        discovered = discover()
        batch = discovered if isinstance(discovered, DiscoveryBatch) else DiscoveryBatch(list(discovered))
        matches: list[Posting] = []
        for job in batch.postings:
            if not isinstance(job, Posting):
                raise TargetSelectionError("target discovery requires typed postings")
            same_id = job.job_id == target.job_id
            try:
                same_url = canonical_posting_url(job.url) == target.url
            except (ValueError, AttributeError, TypeError):
                if same_id:
                    raise TargetSelectionError("the requested job has an invalid application URL") from None
                continue
            if same_id != same_url:
                raise TargetSelectionError("the requested job ID and URL identify conflicting postings")
            if same_id:
                declared = job.metadata.get("posting_id")
                if declared is not None and declared != job.job_id:
                    raise TargetSelectionError("the requested job conflicts with its posting identity")
                matches.append(job)
        if not matches:
            raise TargetSelectionError("the requested job ID and URL were not found in discovery")
        if len(matches) != 1:
            raise TargetSelectionError("the requested job ID and URL are ambiguous in discovery")
        # Retain the exact Posting, including criteria, approval, material and
        # actor metadata. Source accounting remains separate from job scope.
        return DiscoveryBatch(matches, deepcopy(batch.sources))

    return scoped
