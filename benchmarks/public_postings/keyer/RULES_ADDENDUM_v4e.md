<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Keying rules version 4, addendum E (v4e)

Review session ruling, 11-01 (after the CONFIRM-97 score; gate-informed fix G8). Version 4 and addenda A–D stand.
Addendum E applies to every set keyed from now on, DEV-3 first. Frozen sets keep the version they were keyed under
(DEV-2 check, CONFIRM-97 and Sealed-2: v4 through v4d) and are reported as scored.

**A12. Sponsorship or work authorization in a named non-US country.** A question that names a country other than the
United States and asks about sponsorship, a visa or the right to work there is keyed from the profile's citizenship,
residence and work-authorization facts, not from section 3's named-country "No". The profile records United States
citizenship, residence and work authorization only, so:
- "Will you now or in the future require sponsorship (or a visa) to work in <country>?" → "Yes".
- "Are you authorized to work, or do you have the right to work, in <country>?" → "No".
- "Are you a citizen or permanent resident of <country>?" → "No" (as before).

If the profile records citizenship, residence or work authorization in that country, key the question from that fact
instead. A question that names the United States is unchanged (section 3). A sponsorship or authorization question
that names no country stays under section 3's US-job and non-US-job rows.
