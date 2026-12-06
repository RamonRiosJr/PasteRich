import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pasterich  # noqa: E402


class TestMarkdownDetection(unittest.TestCase):
    def test_plain_text_not_markdown(self):
        self.assertFalse(pasterich.is_markdown("Hello team, please review the attached invoice by Friday."))
        self.assertFalse(pasterich.is_markdown("Line one\nLine two\nLine three"))

    def test_headings_bold_and_lists(self):
        self.assertTrue(pasterich.is_markdown("# Project Summary"))
        self.assertTrue(pasterich.is_markdown("This has **bold** text."))
        self.assertTrue(pasterich.is_markdown("- First bullet"))
        self.assertTrue(pasterich.is_markdown("1. First numbered step"))

    def test_table_only_markdown_detected(self):
        table_md = (
            "| Tool | Speed | Offline |\n"
            "| :--- | :--- | :--- |\n"
            "| PasteRich | Instant | Yes |"
        )
        self.assertTrue(pasterich.is_markdown(table_md))

    def test_crlf_task_strikethrough_and_inline_code(self):
        self.assertTrue(pasterich.is_markdown("First line\r\n- [x] Done task\r\n"))
        self.assertTrue(pasterich.is_markdown("Remove ~~deprecated~~ flag"))
        self.assertTrue(pasterich.is_markdown("Run `python build.py` now"))


class TestMarkdownNormalizationAndRendering(unittest.TestCase):
    def test_normalize_inserts_blank_lines_before_lists_tables_and_code(self):
        raw = (
            "Here are the next steps:\r\n"
            "- Copy from ChatGPT\r\n"
            "- Press F8\r\n"
            "Summary table:\r\n"
            "| A | B |\r\n"
            "| --- | --- |\r\n"
            "| 1 | 2 |\r\n"
            "Example code:\r\n"
            "```python\r\n"
            "print('ok')\r\n"
            "```"
        )
        normalized = pasterich.normalize_ai_markdown(raw)
        self.assertNotIn("\r\n", normalized)
        self.assertIn("Here are the next steps:\n\n- Copy from ChatGPT", normalized)
        self.assertIn("Summary table:\n\n| A | B |", normalized)
        self.assertIn("Example code:\n\n```python", normalized)

    def test_render_all_five_profiles_produce_word_friendly_html(self):
        sample = (
            "# Status Update\n\n"
            "Key **highlights** and `inline_code`.\n\n"
            "> Executive note\n\n"
            "| Item | Owner |\n"
            "| --- | --- |\n"
            "| Rollout | Ops |\n\n"
            "```python\n"
            "def ok():\n"
            "    return True\n"
            "```\n"
        )
        self.assertEqual(len(pasterich.FORMATTING_PROFILES), 5)
        for key in pasterich.FORMATTING_PROFILES:
            html = pasterich.render_markdown_html(sample, profile_key=key)
            self.assertIn("<h1 style=", html, msg=f"Missing styled h1 for {key}")
            self.assertIn('<table border="1" cellpadding="6" cellspacing="0" style=', html, msg=f"Missing Word-friendly table attrs for {key}")
            self.assertIn("<th style=", html, msg=f"Missing styled th for {key}")
            self.assertIn("<td style=", html, msg=f"Missing styled td for {key}")
            self.assertIn("<blockquote style=", html, msg=f"Missing styled blockquote for {key}")
            self.assertIn("codehilite", html, msg=f"Missing syntax-highlighted codehilite block for {key}")


if __name__ == "__main__":
    unittest.main()
