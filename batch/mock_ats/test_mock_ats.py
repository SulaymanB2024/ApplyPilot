# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The mock ATS serves new-tab links, multi-step forms and in-page tabs, and check.py scores submissions."""
from __future__ import annotations

import io
import json
import shutil
import sys
import threading
import unittest
import urllib.request
from contextlib import redirect_stdout
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402
import server  # noqa: E402


def perfect(job: dict) -> dict[str, list[str]]:
    values = {}
    for field in check.fields_of(job):
        expect = field["expect"]
        if isinstance(expect, dict):
            values[field["name"]] = ([expect["file"]] if "file" in expect else
                                     [expect["prefix"] + "…"] if "prefix" in expect else [])
        else:
            values[field["name"]] = expect if isinstance(expect, list) else [expect]
    return values


def multipart(values: dict[str, list[str]]) -> tuple[bytes, str]:
    boundary = "mockboundary"
    out = io.BytesIO()
    for name, items in values.items():
        for item in items:
            out.write(f"--{boundary}\r\n".encode())
            if item.endswith(".pdf"):
                out.write(f'Content-Disposition: form-data; name="{name}"; filename="{item}"\r\n'
                          "Content-Type: application/pdf\r\n\r\n%PDF-mock\r\n".encode())
            else:
                out.write(f'Content-Disposition: form-data; name="{name}"\r\n\r\n{item}\r\n'.encode())
    out.write(f"--{boundary}--\r\n".encode())
    return out.getvalue(), f"multipart/form-data; boundary={boundary}"


class MockATS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(HERE / "submissions", ignore_errors=True)
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        shutil.rmtree(HERE / "submissions", ignore_errors=True)

    def get(self, path):
        return urllib.request.urlopen(self.base + path).read().decode()

    def post(self, job_id, values):
        body, kind = multipart(values)
        request = urllib.request.Request(f"{self.base}/submit/{job_id}", data=body, headers={"Content-Type": kind})
        return urllib.request.urlopen(request).read().decode()

    def test_pages_need_tabs_and_steps(self):
        listing = self.get("/")
        self.assertEqual(listing.count('target="_blank"'), len(server.JOBS))
        form = self.get("/jobs/gh-1/apply")
        self.assertIn('role="tablist"', form)
        self.assertIn(" hidden>", form)            # a tab panel starts hidden
        self.assertEqual(form.count('class="next"'), 2)
        self.assertIn('id="submit"', form)
        self.assertIn('<iframe id="ats_iframe"', self.get("/jobs/gh-2/apply"))
        embedded = self.get("/embed/gh-2")
        self.assertIn('role="combobox"', embedded)
        self.assertIn('aria-autocomplete="list"', embedded)
        first = self.get("/jobs/wd-1/apply")                 # redirected to step 0 of a page-per-step flow
        self.assertIn('<button type="button" class="continue">Save and Continue</button>', first)
        self.assertNotIn('type="submit"', first)            # as on real Workday, only the final Submit submits
        churn = self.get("/jobs/gh-3/apply")                 # G1: frames attach, navigate and detach after load
        self.assertIn("/captcha/anchor?n=", churn)
        self.assertIn("iframe.churn-blank", churn)
        self.assertIn("reCAPTCHA", self.get("/captcha/anchor?n=0"))

    def test_perfect_submissions_score_100(self):
        for job in server.JOBS:
            self.assertIn("confirmation", self.post(job["id"], perfect(job)))
        with redirect_stdout(io.StringIO()) as out:
            self.assertTrue(check.check([]))
        self.assertIn("automatic: 61/61 (100.0%)", out.getvalue())

    def test_mistakes_are_named(self):
        job = next(j for j in server.JOBS if j["id"] == "ab-1")
        values = perfect(job)
        values["certify"] = ["I certify that the information provided is true and complete"]  # must wait for approval
        values["years"] = ["0-1"]
        self.post("ab-1", values)
        with redirect_stdout(io.StringIO()) as out:
            self.assertFalse(check.check(["ab-1"]))
        self.assertIn("certify", out.getvalue())
        self.assertIn("years", out.getvalue())
        self.post("ab-1", perfect(job))


if __name__ == "__main__":
    unittest.main()
