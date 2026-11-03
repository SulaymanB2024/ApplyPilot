# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Local résumé tailoring: the applicant's own content, chosen and ordered for each posting.

No hosted model is called. Relevance comes from posting keywords and a small
local sentence-embedding model; the tailor never writes or rewords anything.
"""
from .posting import Posting, read_posting
from .source import ResumeSource, load_source, parse_text
from .tailor import Tailoring, tailor, write_outputs

__all__ = ["Posting", "ResumeSource", "Tailoring", "load_source", "parse_text", "read_posting", "tailor",
           "write_outputs"]
