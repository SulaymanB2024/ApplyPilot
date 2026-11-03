<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Keying rules version 4, addendum B (v4b)

Review session ruling, 10-30, logged after the key-accuracy measurement finished (that measurement
used version 4 with addendum A only). Addendum B applies to keys used to **score ApplyPilot**: DEV-2
check and the rebuilt Sealed-2.

**B1. Unscorable rows.** A row whose right answer depends on menu options the capture did not record
is unscorable. These are the rows A5 sends to a rule's "otherwise" because no options were captured:
EEO (2.3), referral (2.8), salary (2.9), and section 3 rows with an "if none" outcome. The key keeps the
A5 row and adds `"unscorable": "options not captured"`. Scorers leave unscorable rows out of every
numerator and denominator and report their count per ATS beside each score. (`audit_keys.py` ignores
the field.)

**B2. Captures record menu options.** Captures for DEV-2 check and the Sealed-2 rebuild open every menu
read-only and record its options before keying, so few rows are unscorable. With options captured,
an EEO row is keyed to its declining option when one exists (2.3 as written).
