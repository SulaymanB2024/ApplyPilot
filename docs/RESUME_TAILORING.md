# Local résumé tailoring

For each posting, ApplyPilot can upload a copy of your résumé whose content is
chosen and ordered for that posting. Everything runs on this computer. No hosted
model or API is called.

## What it changes, and what it never changes

It changes:

- the order of bullets within each job, project and activity, most relevant first;
- the order of projects and activities;
- the order of items within each skills line, with skills the posting names first;
- which of your own stored wordings a bullet uses, if you stored alternatives;
- which low-relevance units are left out, but only when needed to keep one page
  (at most four bullets show per entry).

It never changes any word you wrote, the order of your jobs and schools (they
stay as you dated them), or your name and contact line. Before a PDF is written,
every rendered string is checked against your source. If anything is not
verbatim yours, tailoring stops and the base résumé is uploaded.

## How it scores relevance

Each bullet, project header and skill gets three local signals:

| Signal | What it is | Weight |
|---|---|---:|
| Similarity | `sentence-transformers/all-MiniLM-L6-v2` (Apache-2.0, int8 ONNX, 23 MB) compares the unit with the posting's lines | 0.50 |
| Keywords | Posting terms and two-word phrases, weighted TF-IDF style by where they appear | 0.25 |
| Named skills | Your own skills and project tech stacks that the posting names outright | 0.25 |

Requirements lines count most and duties next. The company pitch, benefits, pay
and legal notices count least. Without the model, the keyword and named-skill
signals share its weight (0.6 and 0.4), and the record says so.

The model is the same pinned artifact as `ml/decision/REPORT-embedding.md`
(revision `1110a243`, SHA-256 `4278337f…`). It runs with ONNX Runtime on the CPU.
A tailoring takes about 2–6 seconds, mostly the headless Chromium render.

## Setup

```bash
pip install -e '.[tailor]'        # onnxruntime + tokenizers (about 85 MB installed)
applypilot resume model           # downloads the pinned model (23.5 MB) and checks its hash
```

Without these two steps it still works, with keyword and named-skill scores only.

The source is a file with the same stem beside the résumé PDF: `resume.json` if
present, else `resume.txt`. `resume.txt` is the text layout of a one-page
résumé: name, contact line, ALL-CAPS headings, entry lines with right-aligned
dates, `•` bullets and `Label: a, b, c` skills lines. To add bullets that won't
all fit on one page, or alternative wordings, convert it once and edit the JSON:

```bash
applypilot resume import          # resume.txt → resume.json beside it
```

In `resume.json` a bullet can carry `"variants": ["…another wording you wrote…"]`
and `"pinned": true` (always kept). The schema is in
`src/applypilot/resume_tailor/source.py`, and a fictional example is in
`examples/resume-tailor/`.

## Commands

```bash
applypilot resume tailor https://job-boards.greenhouse.io/<board>/jobs/<id>
applypilot resume tailor posting.txt --title "Data Analyst Intern" --out ./out
applypilot copilot settings set tailor_resume false   # upload the base résumé again
```

`tailor` reads Greenhouse, Lever and Ashby postings from their public JSON APIs,
other URLs from the page, or a text file or stdin. It writes the PDF (same file
name as the base résumé) and `tailoring.json` into `tailored/<employer>-<key>/`
beside the source.

## In the fill path

`FormAssistant.plan` swaps the selected résumé for its tailored copy when
`tailor_resume` is on (the default) and:

- the résumé PDF has a same-stem `.json` or `.txt` source beside it;
- the source's name line is the applicant's name in the profile;
- the posting text is available (the job's description, or a fetch of its URL).

Documents without a source, such as the benchmark's fictional applicant, pass
through untouched. Any failure uploads the base résumé and logs one warning.
Results are cached by content, so a rebuilt plan binds the same file and
SHA-256, and an approval of the first plan still holds. Rendering runs on its
own thread, so it works while a fill holds the sync Playwright API.

## The record

`tailoring.json` lists the posting's top keywords and whether each is already
on the résumé, and the skills it names. For every unit it gives the old and new
position, whether it was kept, its scores, the posting line it matched best,
and which wording was used. It also records the lead-bullet relevance in your
order and tailored order, the units left out for one page, and the PDF's
SHA-256.

Bump `TAILOR_VERSION` in `tailor.py` whenever selection or rendering changes,
so cached PDFs from older logic are not reused.
