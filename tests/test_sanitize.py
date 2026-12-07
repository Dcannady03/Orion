"""Tests for orion.core.sanitize (hidden-Unicode stripping)."""
import unittest

from orion.core.sanitize import sanitize_incoming_text
from orion.interfaces.discord import DiscordMessageHandler


class SanitizeTests(unittest.TestCase):
    def test_tag_characters_are_stripped(self):
        # Tag characters U+E0000-U+E007F mirror ASCII invisibly.
        cleaned, removed = sanitize_incoming_text("A\U000E0041B")
        self.assertEqual(cleaned, "AB")
        self.assertEqual(removed, 1)
        # A whole word smuggled as tags disappears entirely.
        smuggled = "".join(chr(0xE0000 + ord(char)) for char in "hello")
        cleaned, removed = sanitize_incoming_text(smuggled)
        self.assertEqual(cleaned, "")
        self.assertEqual(removed, 5)

    def test_variation_selectors_are_stripped(self):
        cleaned, removed = sanitize_incoming_text("X\uFE00\uFE01\uFE02")
        self.assertEqual(cleaned, "X")
        self.assertEqual(removed, 3)
        cleaned, removed = sanitize_incoming_text("Y\U000E0100")
        self.assertEqual(cleaned, "Y")
        self.assertEqual(removed, 1)

    def test_zero_width_characters_are_stripped(self):
        cleaned, removed = sanitize_incoming_text("run\u200b command")
        self.assertEqual(cleaned, "run command")
        self.assertEqual(removed, 1)
        cleaned, removed = sanitize_incoming_text("a\u200cb\u200dc\u2060d\ufeffe")
        self.assertEqual(cleaned, "abcde")
        self.assertEqual(removed, 4)

    def test_bidi_controls_are_stripped(self):
        cleaned, removed = sanitize_incoming_text("abc\u202e def\u202a")
        self.assertEqual(cleaned, "abc def")
        self.assertEqual(removed, 2)
        cleaned, removed = sanitize_incoming_text("x\u2066y\u2069")
        self.assertEqual(cleaned, "xy")
        self.assertEqual(removed, 2)

    def test_control_characters_stripped_except_newline_and_tab(self):
        cleaned, removed = sanitize_incoming_text("a\x00b\x07c\nd\te")
        self.assertEqual(cleaned, "abc\nd\te")
        self.assertEqual(removed, 2)

    def test_hidden_chars_cannot_evade_discord_sensitive_gate(self):
        evasion = "run\u200b command"
        # The raw text defeats the substring gate: this is the hole.
        self.assertFalse(DiscordMessageHandler.is_sensitive(evasion))
        cleaned, removed = sanitize_incoming_text(evasion)
        self.assertEqual(cleaned, "run command")
        self.assertEqual(removed, 1)
        self.assertTrue(DiscordMessageHandler.is_sensitive(cleaned))

    def test_fullwidth_text_is_normalized(self):
        cleaned, removed = sanitize_incoming_text("\uff21\uff22\uff23")
        self.assertEqual(cleaned, "ABC")
        self.assertEqual(removed, 0)

    def test_clean_text_passes_through_unchanged(self):
        text = "Hello, world! \U0001F600\nSecond line\twith tab."
        cleaned, removed = sanitize_incoming_text(text)
        self.assertEqual(cleaned, text)
        self.assertEqual(removed, 0)

    def test_combining_marks_survive(self):
        # "e" + combining acute accent is composed by NFKC, not stripped.
        cleaned, removed = sanitize_incoming_text("cafe\u0301")
        self.assertEqual(cleaned, "café")
        self.assertEqual(removed, 0)

    def test_non_string_input_is_rejected(self):
        with self.assertRaises(TypeError):
            sanitize_incoming_text(None)


if __name__ == "__main__":
    unittest.main()
