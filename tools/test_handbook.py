import unittest
from build_handbook import inline, render, SOURCE
class HandbookTest(unittest.TestCase):
    def test_escape(self):
        self.assertIn("&lt;script&gt;", inline("<script>"))
        self.assertNotIn("<a ", inline("[bad](javascript:alert(1))"))
        self.assertIn('rel="noopener noreferrer"', inline("[safe](https://example.com)"))
    def test_all_chapters(self):
        chapters = sorted(SOURCE.glob("[0-9][0-9]-*.md"))
        self.assertGreaterEqual(len(chapters), 12)
        for path in chapters:
            body, headings = render(path.read_text(encoding="utf-8"), path.stem)
            self.assertIn("<h2", body)
            self.assertEqual(len(headings), len({h[0] for h in headings}))
    def test_unclosed_fence(self):
        with self.assertRaises(ValueError):
            render(chr(96)*3+"\ncode", "test")
if __name__ == "__main__":
    unittest.main()
