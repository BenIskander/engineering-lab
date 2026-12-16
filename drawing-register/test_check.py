import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

from check import reconcile, report, save_new


class RegisterTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.reg, self.pages = self.dir / "reg.csv", self.dir / "pages.csv"
        self.reg.write_text("sheet_id,revision\nA-101,01\nA-102,02\nA-103,01\n", encoding="utf-8")
        self.sample = "page,sheet_id,revision\n1,A-101,01\n2,A-102,02\n3,A-102,01\n"

    def read(self, text, n=3):
        self.pages.write_text(text, encoding="utf-8")
        return reconcile(self.reg, self.pages, n)

    def test_missing_when_all_ids_are_readable(self):
        rows = self.read(self.sample)
        self.assertEqual([r[3] for r in rows], ["Match", "Duplicate", "Missing"])
        self.assertEqual(rows[1][2], "p. 2 (rev 02), p. 3 (rev 01)")

    def test_unreadable_id_changes_what_can_be_concluded(self):
        rows = self.read(self.sample + "4,,\n", 4)
        self.assertEqual(rows[2][3], "Unconfirmed")
        self.assertEqual(rows[3], ("", "", "p. 4 (rev ?)", "ID unreadable"))

    def test_revision_text_and_unlisted_sheet(self):
        rows = self.read("\ufeffpage,sheet_id,revision\n1,A-101,1\n2,A-102,\n3,Z-9,00\n")
        self.assertEqual([r[-1] for r in rows], [
            "Revision mismatch", "Revision unreadable", "Missing", "Unlisted"])

    def test_duplicate_register(self):
        self.reg.write_text("sheet_id,revision\nA,01\nA,02\n")
        with self.assertRaisesRegex(ValueError, "Duplicate register"):
            self.read(self.sample)

    def test_incomplete_or_malformed_delivery(self):
        for data, n in [(self.sample, 4), (self.sample, 2), (self.sample, 0),
                        (self.sample.replace("3,A", "2,A"), 3), ("page,name\n", 1),
                        (self.sample + "4,,x,y\n", 4), (self.sample + "p,,\n", 4)]:
            with self.subTest(data=data, count=n), self.assertRaises(ValueError):
                self.read(data, n)

    def test_markdown_escapes_cell_content(self):
        uri = report(self.read(self.sample + '4,https://example.org,05\n', 4), 4)
        self.assertNotIn("https://", uri)
        www = report(self.read(self.sample + '4,www.example.org,05\n', 4), 4)
        self.assertNotIn("www.", www)
        text = report(self.read(self.sample + '4,<b>|[x](y),05\n', 4), 4)
        self.assertNotIn("<b>", text)
        self.assertNotIn("[x](y)", text)
        self.assertIn("&#124;", text)

    def test_page_count_must_fit_sqlite_integer(self):
        with self.assertRaisesRegex(ValueError, "64-bit"):
            self.read(self.sample + f"{2**63},X,02\n", 2**63)

    def test_existing_output_and_inputs_are_preserved(self):
        self.read(self.sample)
        for path in (self.reg, self.pages):
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "already exists"):
                save_new(path, "replacement")
            self.assertEqual(path.read_bytes(), before)

    def test_cli_example_and_repeat_run(self):
        here = Path(__file__).parent.resolve()
        out = self.dir / "review.md"
        cmd = [sys.executable, "-B", str(here/"check.py"), str(here/"register.csv"),
               str(here/"delivery.csv"), "--pages", "7", "--output", str(out)]
        first = subprocess.run(cmd, capture_output=True)
        self.assertEqual(first.returncode, 0, first.stderr)
        expected = (here/"SAMPLE.md").read_text(encoding="utf-8")
        self.assertEqual(out.read_text(encoding="utf-8"), expected)
        second = subprocess.run(cmd, capture_output=True)
        self.assertEqual(second.returncode, 2)
        self.assertIn(b"already exists", second.stderr)
        self.assertEqual(out.read_text(encoding="utf-8"), expected)
