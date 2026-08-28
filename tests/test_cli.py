import pathlib
import subprocess
import sys
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_cli_generates_offline_html_for_markdown(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            source = tmp_path / "sample.md"
            source.write_text("# Sample\n\n## Chapter\n\nA paragraph for reading.", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, "-m", "scan_read.cli", str(source), "--out", str(tmp_path), "--no-open"],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            output = tmp_path / "sample-scan-read.html"
            self.assertTrue(output.exists())
            html = output.read_text(encoding="utf-8")
            self.assertIn("wordPacedMode", html)
            self.assertIn("wordRsvpMode", html)
            self.assertIn("pacedMode", html)
            self.assertIn("rsvpMode", html)
            self.assertIn("A paragraph for reading.", html)


if __name__ == "__main__":
    unittest.main()
