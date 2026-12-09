import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "job-application-agent", "scripts"))
import dedupe  # noqa: E402

ROWS = [
    ["Date", "Company", "Role", "URL", "Platform", "Resume Used", "Status", "Follow-up Date", "Notes"],
    ["2026-11-01", "Acme", "Software Engineer Intern (Summer 2027)",
     "https://boards.greenhouse.io/acme/jobs/4123456?gh_src=abc", "Greenhouse", "SWE", "Submitted", "", ""],
    ["2026-11-02", "Globex", "Security Intern",
     "https://globex.wd5.myworkdayjobs.com/en-US/Careers/job/NYC/Security-Intern_JR104455/apply",
     "Workday", "Security", "Confirmed", "", ""],
    ["2026-11-03", "Initech", "Data Intern",
     "https://jobs.lever.co/initech/aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "Lever", "General",
     "Skipped - Fit: no sponsorship", "", ""],
]


class DedupeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fd, cls.path = tempfile.mkstemp(suffix=".csv")
        with os.fdopen(fd, "w", newline="") as f:
            csv.writer(f).writerows(ROWS)
        cls.rows = dedupe.load_tracker(cls.path)

    @classmethod
    def tearDownClass(cls):
        os.remove(cls.path)

    def verdict(self, url, company="", role=""):
        return dedupe.check(self.rows, url, company, role)[0]

    def test_same_url_with_tracking_params(self):
        self.assertEqual(self.verdict("https://www.boards.greenhouse.io/acme/jobs/4123456/?utm_source=x"), "DUPLICATE")

    def test_same_workday_job_id_different_path(self):
        self.assertEqual(self.verdict(
            "https://globex.wd5.myworkdayjobs.com/Careers/job/Remote/Security-Intern_JR104455"), "DUPLICATE")

    def test_previous_fit_skip(self):
        self.assertEqual(self.verdict(
            "https://jobs.lever.co/initech/aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"), "PREV_SKIPPED")

    def test_same_company_and_role_ignoring_term(self):
        self.assertEqual(self.verdict(
            "https://acme.com/careers?gh_jid=999", "Acme", "Software Engineer Intern (Fall 2027)"), "LIKELY_DUP")

    def test_new_role(self):
        self.assertEqual(self.verdict("https://example.com/new-job", "Hooli", "PM Intern"), "NEW")


if __name__ == "__main__":
    unittest.main()
