<!-- Copyright (C) 2026 ApplyPilot contributors; SPDX-License-Identifier: AGPL-3.0-only -->
# Load ApplyPilot as an unpacked Chrome extension

1. Start the local companion with `applypilot serve`.
2. Copy the token from `<APP_DIR>/companion-token`.
3. Load this `extension/` directory from `chrome://extensions` using **Load unpacked**, then add its
   `chrome-extension://<id>` origin to the JSON list in `<APP_DIR>/companion-origins.json`.
4. Open the side panel from the ApplyPilot toolbar action on an application page, paste the token,
   select **Connect**, and then use **Scan page** and **Fill page**.
5. Review every field, then submit the application yourself. ApplyPilot never submits it for you.
