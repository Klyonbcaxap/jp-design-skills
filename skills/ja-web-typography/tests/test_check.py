import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts/check.py"
BASE = ROOT / "assets/ja-typography.css"


class CheckCLI(unittest.TestCase):
    def run_cli(self, *files):
        return subprocess.run([sys.executable, "-I", str(CHECK), *files],
                              capture_output=True, text=True, encoding="utf-8")

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.page = Path(folder.name) / "試験.html"
        self.page.write_text("<html lang=ja-JP><p>試験</p></html>", encoding="utf-8")

    def test_base(self):
        result = self.run_cli(self.page, BASE)
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("[確認]", result.stdout)

    def test_css_only(self):
        self.assertEqual(self.run_cli(BASE.with_name("ja-typography-safe.css")).returncode, 0)

    def test_separate_pages(self):
        other = self.page.with_name("other.htm")
        other.write_text("<html data-lang=ja><p>試験</p>", encoding="utf-8")
        result = self.run_cli(self.page, other, BASE)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("[要対応]"), 1)
        self.assertIn("other.htm", result.stdout)

    def test_comments_scripts_and_values(self):
        html = """<html lang=ja><style>/*p{line-break:strict}*/
        p{line-break:loose;overflow-wrap:normal}</style>
        <script>p{overflow-wrap:break-word}</script>検査"""
        self.page.write_text(html, encoding="utf-8")
        self.assertEqual(self.run_cli(self.page).stdout.count("[要対応]"), 2)

    def test_inline(self):
        html = """<html lang="ja"><p style='WORD-BREAK: break-all!important'>例"""
        self.page.write_text(html, encoding="utf-8")
        result = self.run_cli(self.page, BASE)
        self.assertEqual(result.returncode, 1)
        self.assertIn("break-all", result.stdout)

    def test_advisory(self):
        html = """<html lang=ja><p style="text-align:justify">　例<br>本文"""
        self.page.write_text(html, encoding="utf-8")
        result = self.run_cli(self.page, BASE)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count("[確認]"), 3)

    def test_missing_input(self):
        self.assertEqual(self.run_cli().returncode, 2)
        self.assertEqual(self.run_cli(self.page.with_name("missing.css")).returncode, 2)

    def test_preview(self):
        result = self.run_cli(ROOT.parents[1] / "site-preview/index.html")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
