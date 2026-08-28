import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scan_read.parsers import parse_markdown, parse_text


class ParserTests(unittest.TestCase):
    def test_parse_markdown_uses_headings_as_chapters(self):
        book = parse_markdown("# Book\n\nIntro paragraph.\n\n## One\n\nFirst block.\n\nSecond block.")

        self.assertEqual(book["title"], "Book")
        self.assertEqual([chapter["title"] for chapter in book["chapters"]], ["开篇", "One"])
        self.assertEqual(book["chapters"][0]["blocks"][0]["text"], "Intro paragraph.")
        self.assertEqual(book["chapters"][1]["blocks"][1]["text"], "Second block.")

    def test_parse_text_splits_paragraphs_and_creates_single_chapter(self):
        book = parse_text("Alpha line.\ncontinues.\n\nBeta paragraph.", title="Plain")

        self.assertEqual(book["title"], "Plain")
        self.assertEqual(book["chapters"][0]["title"], "正文")
        self.assertEqual(
            [block["text"] for block in book["chapters"][0]["blocks"]],
            ["Alpha line. continues.", "Beta paragraph."],
        )


if __name__ == "__main__":
    unittest.main()
