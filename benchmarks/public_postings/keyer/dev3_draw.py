# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""DEV-3 draw (review 11-01 night: a fresh unseen check set). Committed and pushed before any board is read.

The rules, seed and order are `confirm97_draw.py`'s, unchanged (pinned `64264a16…`). Only these change:
the counts, the ids, CONFIRM-97's captured postings added to the exclusions, and a wider Lever board list.

    dev3_draw.py fetch <out-dir>
    dev3_draw.py draw <out-dir>
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import confirm97_draw as base  # noqa: E402

base.COUNTS = {"greenhouse": 25, "ashby": 31, "lever": 27}
base.PREFIX = {"greenhouse": "d3-g", "ashby": "d3-a", "lever": "d3-l"}
base.EXCLUDED_SETS = base.EXCLUDED_SETS + [f"confirm97/{a}/captures.json" for a in ("greenhouse", "lever", "ashby")]
# Lever: CONFIRM-97's list plus boards named in public search results for Lever-hosted early-career postings
# (11-01 night), staffing aggregators and Lever demo boards left out. Greenhouse and Ashby keep CONFIRM-97's lists.
base.BOARDS["lever"] = sorted(set(base.BOARDS["lever"]) | set("""
    anchorage aprio avante cgsfederal clio color dremio egnyte erg fi flex gatik getwingapp gmo hive ibility instrumentl
    ionq lyrahealth milltownpartners nauto nuna olo optimizely outrider peoplegrove pingwind reveneer saildrone sambatv
    shyftlabs snapdocs spire symbotic totalsystech unisoninfra versapay via virtus weloglobal""".split()))

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"fetch", "draw"}:
        sys.exit(__doc__)
    {"fetch": base.fetch, "draw": base.draw}[sys.argv[1]](Path(sys.argv[2]))
