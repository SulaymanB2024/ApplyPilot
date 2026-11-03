# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""DEV-3 claims projection, from form structure and the key only (PIN_LOG "DEV-3 ... Check after keying").

`confirm97_project.py`'s method with DEV-3's logged numbers: no base set (DEV-3 stands alone), the latest run's claims
per captured scorable control on open pages (CONFIRM-97 at 4c89324), and a 330 floor.

    dev3_project.py <ats> <captures.json> <expectations.py>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import confirm97_project as base  # noqa: E402

base.RUN1 = {"greenhouse": (0, 396 / 809), "ashby": (0, 293 / 483), "lever": (0, 332 / 649)}
base.FLOOR = 330

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    print(json.dumps(base.project(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])), indent=1))
