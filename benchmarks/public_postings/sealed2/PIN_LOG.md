<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Sealed-2 pin log

Sealed-2 replaces the spent Sealed-1 (`../sealed/`) as the only set that can
lift an ATS's auto-submit hold. The review session approved it on 10-30 at
06:58. This log is written before any Sealed-2 posting is chosen or captured,
and nothing in the commitment below changes after that.

## Commitment

**Layout.** One directory per ATS, so the three builds never touch the same
file: `greenhouse/`, `lever/` and `ashby/`, each with `postings.json`,
`captures.json` and `expectations.py` in the format of `../dev/`. Benchmark
ids are `s2g-01`…, `s2l-01`… and `s2a-01`….

**Employers.** Every employer is new to ApplyPilot. A posting is excluded when
its employer name (case-insensitive, ignoring punctuation and suffixes such as
Inc or Labs) or its board token matches any posting in the tuning set
(`../captures.json`), the old DEV set (`../dev/captures.json`) or Sealed-1
(`../sealed/captures.json`), or one of the employers ApplyPilot has planned
for Sulayman's own applications: Enova, Figma, TPG, AccuWeather, Waabi,
Instawork, Anthropic, Datadog and Scale AI. At most 2 postings per employer.
Postings gated by a CAPTCHA, an account or an applicant challenge are skipped.
Lever pages that submit on load are kept.

**Stopping rule.** The review asked for at least 300 claims per ATS: with 0 to
3 errors in 300, 99% means something. Claims are what ApplyPilot fills, and
they can't be counted before a run without running it, so the rule is set in
the key's expected claims, scaled by S3's ratio of claims to expected claims
(Greenhouse 177/263 and Lever 259/387, both 0.67; Ashby 333/251, 1.33):

| ATS | Expected claims (`validate_key.py`, submit-on-load included) | And at least | Claims this predicts |
| --- | ---: | ---: | ---: |
| Greenhouse | 500 | 24 postings | about 335 |
| Lever | 500 | 31 postings | about 335 |
| Ashby | 300 | 17 postings | about 400 |

Postings are added one at a time, in the order each board's public API returns
them, and the build stops at the first posting where both columns hold. A
captured posting is never dropped. If a build runs out of time or postings
first, it reports the shortfall, and a follow-up build continues under the
same rule.

**Keying.** The first key is written by each build, from the captured question
text, `../synthetic-applicant-v2.json`, `../key_rules.py` and each posting's
location only. A second key is then written independently by a separate task,
which gets the captures and the same rules but never the first key.
Disagreements go to a third task, which settles each one by the written rules
and records the rule it used. Then the captures and the final key are hashed
here, and the set is frozen.

**Who sees what.** No task building Sealed-2 runs or imports ApplyPilot's
planner, FormAssistant, classifier or screening code, or any runner. The
ApplyPilot lane sees totals only: posting, employer and claim counts, the
validator's totals, disjointness checks and hashes. It never reads a Sealed-2
question, answer or key row.

**Spending it.** Sealed-2 is spent only after a candidate clears 99% of claims
per ATS on DEV-2 check and the review gives its go. Then each ATS gets one
attempt, and the first completed result is accepted, with the existing pins
and safety flags. The 99% bar is unchanged.

## Builds

| Build | ATS | Task | Launched | Outcome |
| --- | --- | --- | --- | --- |
| SS2a | Ashby | `task_e_6ae491ceb7488333aeb4655e6dfc6908` | 07:47, ready 08:03 | Stopping rule reached: 33 postings, 22 employers (at most 2 each), 302 expected claims, 0 submit-on-load; 0 overlap with tuning, old DEV, Sealed-1 or his 9 employers; validator clean (0 unkeyed, 0 groups without member states, 0 wrong types). Postings and captures committed; the first key is held off the branch until the second keying is done. |
| SS2l | Lever | `task_e_6ae491cb537883338b19f559fce93a1b` | 07:47, ready 08:06 | Short of the stopping rule: 19 postings, 12 employers (at most 2 each), 197 expected claims (114 without submit-on-load), submit-on-load 7 of 19; 0 overlap with tuning, old DEV, Sealed-1, his 9 or the Ashby part; validator clean. It stopped after 19 of its 100 minutes, so eligible Lever boards ran out, not time. Postings and captures committed; first key held back. A follow-up build continues under the same rule (500 expected claims and 31 postings in all). |
| SS2a-key2 | Ashby | `task_e_6ae4961ded748333952edfb61b7f84f0` | 08:05, ready 08:11 | Independent second key, from the captures and rules only: 446 rows, the same 446 keys as the first. Identical on 287 rows (64.3%). Of the 159 that differ, 117 give an answer on one side only, 11 differ by a prefix, and 39 differ in category (37 drafted in the first and expected in the second, 2 the reverse); members 26, blank 17, by_label 7, decline 7. Both keys are committed as `expectations_k1.py` and `expectations_k2.py` for the settling task. |
| SS2a-settle | Ashby | `task_e_6ae497dfe1008333b7bd52636aa598ca` | 08:13, ready 08:17 | Final key: 446 rows. 287 kept because both keys agreed; 159 settled by the written rules (86 match the first key, 46 the second, 27 neither). By deciding rule: EEO 68, screening 36, work authorization 15, consents 11, links 9, education 6, members 5, experience 5, contact 2, applicant-only 2. Validator clean; 364 expected claims (rule needed 300); categories expected 418, drafted 28. |
| SS2l-grow | Lever | `task_e_6ae4969d6c54833382d16618ef441880` | 08:07, ready 08:25 | Short again: 12 new postings (`s2l-20` to `s2l-31`), so 31 postings and 18 employers in all, at most 2 each; 373 expected claims in all (201 without submit-on-load), submit-on-load 13 of 31. The first 19 postings are unchanged. Its key rows are merged with the first build's off the branch (512 rows), and the validator is clean. Lever boards for the narrow role kinds are running out, so the next follow-up widens to entry-level US roles in any function. The commitment fixes the claims rule, not the role kinds, and nothing about any result informed the change. |
| SS2l-grow2 | Lever | `task_e_6ae49b32556c8333affbcef1cc4dda95` | 08:27, ready 08:41 | Stopping rule reached, with the role kind widened to entry-level US roles in any function: 11 new postings (`s2l-32` to `s2l-42`), so 42 postings and 25 employers in all, at most 2 each; 517 expected claims in all (281 without submit-on-load), submit-on-load 17 of 42. The first 31 are unchanged. The three builds' key rows are merged off the branch (718 rows), and the validator is clean. Postings and captures committed; the second keying follows. |
| SS2l-key2 | Lever | `task_e_6ae49ec3e9208333bb0ba4919d0b41cf` | 08:42, ready 08:48 | Independent second key over all 42 postings: 718 rows, the same 718 keys as the merged first key. Identical on 501 rows (69.8%); 217 differ (answer 172, category 99 of which 80 drafted→expected and 19 expected→drafted, members 76, by_label 44, blank 41, decline 36). Both keys committed as `expectations_k1.py` (the three builds' rows, merged) and `expectations_k2.py`. |
| SS2g | Greenhouse | `task_e_6ae491c8cc5c8333bf2c1e3e61a10f35` | 07:47, ready by 08:48 | Stopping rule reached: 29 postings, 16 employers (at most 2 each), 503 expected claims, 0 submit-on-load; 0 overlap with tuning, old DEV, Sealed-1, his 9 or the other parts; validator clean. Postings and captures committed; first key held back. |
| SS2l-settle | Lever | `task_e_6ae4a07f9cec833397c84c855a2bc71a` | 08:49, ready 08:54 | Final key: 718 rows. 501 kept because both keys agreed; 217 settled by the written rules (26 match the first key, 76 the second, 115 neither). By deciding rule: EEO 40, work authorization 35, screening 35, applicant-only 31, contact 27, posting location 11, education 9, optional fields 9, consents 9, links 6, experience 3, essays 1, e-signatures 1. Validator clean; 578 expected claims (306 without submit-on-load; rule needed 500); categories expected 549, drafted 164, held 5. |
| SS2g-key2 | Greenhouse | `task_e_6ae4a07ca0c083338f7f557f5da71d76` | 08:49, ready 08:56 | Independent second key: 720 rows, the same 720 keys as the first. Identical on 541 rows (75.1%); 179 differ (answer 135, category 98 of which 75 drafted→expected, 21 expected→drafted and 2 drafted→held; by_label 42, blank 21, decline 6, members 2). Both keys committed as `expectations_k1.py` and `expectations_k2.py` for settling. |
| SS2g-settle | Greenhouse | `task_e_6ae4a234f610833391bc47fc2524ecbf` | 08:57, ready 09:01 | Final key: 720 rows. 541 kept because both keys agreed; 179 settled by the written rules (92 match the first key, 77 the second, 10 neither). By deciding rule: education 27, experience 23, screening 22, work authorization 17, optional fields 15, consents 11, contact 9, applicant-only 7, links 6, EEO 6, members 2. 34 settled rows of grouped controls (`by_label`) kept the source label "reviewed: grouped controls keyed by label" instead of "settled: <rule>"; only the label differs, not the rows. Validator clean; 556 expected claims (rule needed 500); categories expected 562, drafted 154, held 4. |

## Frozen parts

A part is frozen when its postings, captures and final key are hashed here.
After that nothing in it changes, and ApplyPilot sees only its totals.

| Part | Frozen | Postings | Employers | Expected claims | postings.json | captures.json | expectations.py |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| Ashby | 10-30 08:17 | 33 | 22 | 364 | `e2110f2c2a56f1b417b7d0c8337df3517fad9588f489624cd349ff2de88a9a60` | `742eb3010a56ae37d7892d6f3d0cb39c861f4d906e26a1684f7483068582b207` | `4e0d9cfe3063ec6c4168f7a56ff10d31ec6f707ea36e19376033a549d7a122b1` |
| Lever | 10-30 08:55 | 42 | 25 | 578 | `5b5f404199a499e03b6d4eb8ed0461baddc9ab1622fd12f5cb07f825ae1662f7` | `f41fcc1a013e150f1a7ef307d8b8212e5c2ef461d3264b30ea8f4abeccf4badd` | `21234b4d571cd36a912017ca8d32c610fcfa12eaa0aaf99639d6d95137f04241` |
| Greenhouse | 10-30 09:02 | 29 | 16 | 556 | `9fac35c0643f003d7af566a01ad5d2019be1173ae7ca2e2268cb6186db8dd80f` | `42fecf24e9e6856cf93b2ecb905ad32df5d6b2801cfc3cacd6b798bc9f2c0d54` | `12b01afdd55081a8260a5cd8d06ebe99cee9722ac8b98592521c1f8dbac98385` |

**Sealed-2 is frozen** (10-30 09:02): 104 postings from 63 employers, every one new to ApplyPilot and none shared between parts. Each part reached its stopping rule and was keyed twice independently, with every disagreement settled by the written rules. Nothing in it changes from here. The runner does not read it yet: pointing the runner at it, with these hashes pinned, comes with the first run, which needs a candidate that clears 99% of claims per ATS on DEV-2 check and the review's go.

Stopping-rule check, after the freeze (counts only, re-running the validator on each part's postings in order with the first key as built): Greenhouse met its rule at posting 29 of 29 (503 expected claims), Lever at 42 of 42 (517), Ashby at 33 of 33 (302). No part overshot.

## Third-keying audit

The review session set a condition at 08:50: a third independent keying of 20%
of rows, at least 98% agreement with the settled key, before Lever and
Greenhouse froze. Lever froze at 08:55 and Greenhouse at 09:02 without it,
because the condition didn't reach this lane in time. At 09:12 the review kept
the freeze and turned the check into an audit of all three parts. A part at 98%
or more is a valid 99% gate. A part below 98% is retired as a gate, keeps its
hash, and is replaced by a fresh part built under tightened written rules, with
employers new to every set. Sealed-2 is not spent until all three parts pass.

Fixed before any third key exists:
- **Sample.** `../audit_keys.py sample` takes a seeded 20% of each settled
  key's rows, by row key only (seed: the first 16 hex digits of the settled
  key's SHA-256), in `audit/sample-<ats>.json`. Greenhouse: 144 of 720 rows.
  Lever: 144 of 718. Ashby: 90 of 446. Passing needs at most 2 disagreeing rows
  for Greenhouse and Lever, and at most 1 for Ashby.
- **Third key.** One cloud task per part keys only the sampled rows, from the
  captures and the written rules. Before reading anything, it deletes the
  part's first, second and settled keys from its working copy, never opening
  them.
- **Score.** `../audit_keys.py score` (SHA-256
  `8e0a6bd2e8d28c1ceb0a7f5509f2eaf52ce36bf3f25f65752310dc93df29dbf9`)
  reports one number per part: agreement with the settled key after
  normalization. Its docstring defines a matching row. The lane sees that
  number only.

| Part | Third-keying task | Agreement | Verdict |
| --- | --- | ---: | --- |
| Greenhouse | `task_e_6ae4ad89683883338906215ab11e44dc` | 103 of 144 (71.5%) | **Retired as a gate** |
| Lever | `task_e_6ae4ad8cc5f483339f31fb0a26916dfc` | 99 of 144 (68.8%) | **Retired as a gate** |
| Ashby | `task_e_6ae4ad9094148333880aa775013a55f3` | 79 of 90 (87.8%) | **Retired as a gate** |

Kinds of disagreement (counts only, by `audit_keys.py`'s fields):

| Kind | Greenhouse | Lever | Ashby | All |
| --- | ---: | ---: | ---: | ---: |
| Category: settled drafted, third key expected | 19 | 17 | 0 | 36 |
| Category: settled expected, third key drafted | 1 | 8 | 0 | 9 |
| Optional field: answered in one key, blank in the other | 9 | 3 | 6 | 18 |
| Answer text, same category | 8 | 6 | 1 | 15 |
| Group structure (`by_label` / `members`) | 4 | 11 | 4 | 19 |
| Total disagreeing rows | 41 | 45 | 11 | 97 |

Result: all three parts are retired as gates. They keep their hashes here and are
never spent. The written rules leave too much open, chiefly drafted against
expected, when an optional field stays blank, and how grouped controls are
recorded, so independent keyers disagree on about a fifth of rows. Replacement
parts need tightened written rules and employers new to every set.
