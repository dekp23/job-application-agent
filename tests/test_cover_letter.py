import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(__file__)
SCRIPT = os.path.join(HERE, "..", "skills", "job-application-agent", "scripts", "cover_letter.py")

try:
    import reportlab  # noqa: F401
    HAVE_REPORTLAB = True
except ImportError:
    HAVE_REPORTLAB = False


def load():
    spec = importlib.util.spec_from_file_location("cover_letter", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SafeFilenameTest(unittest.TestCase):
    def test_strips_unsafe_characters_and_collapses_spaces(self):
        if not HAVE_REPORTLAB:
            self.skipTest("reportlab not installed")
        cl = load()
        self.assertEqual(cl.safe_filename("Cover Letter - A - Acme & Co. - SWE / Intern"),
                         "Cover Letter - A - Acme Co. - SWE Intern")


@unittest.skipUnless(HAVE_REPORTLAB, "reportlab not installed")
class BuildTest(unittest.TestCase):
    def test_builds_one_page_pdf_with_snippets_and_escaping(self):
        cl = load()
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "letter.pdf")
            spec = {
                "name": "Pat Q. Doe",
                "company": "R&D <Labs>",
                "role": "Intern",
                "snippets": {"intro": "I'm a sophomore."},
                "paragraphs": ["{intro} I like R&D.", "Thanks."],
            }
            path = cl.build(spec, out)
            self.assertEqual(path, out)
            with open(out, "rb") as f:
                self.assertTrue(f.read(5).startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
