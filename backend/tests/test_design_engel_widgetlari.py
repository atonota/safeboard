"""Checks the screen design of the five blocker widgets (design sections 2.3 and 2.4).

The design is a Markdown file. These tests keep its acceptance criteria true:
seven topics in order, 320 CSS px first, the two fixed messages, no hard-coded
colour or spacing value, and every named token either exists in the page or is
listed as a new token.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "docs" / "design" / "engel-widgetlari.md"
PAGE = ROOT / "frontend" / "index.html"
# The shell moved the design tokens out of the page into this file (PR #20).
TOKENS_CSS = ROOT / "frontend" / "src" / "shell" / "tokens.css"

# The seven topics of the task, in the order the file must tell them.
SECTIONS = [
    "## 1. Telefon görünümü",
    "## 2. Tablet ve masaüstü görünümü",
    "## 3. Bir satırın düzeni",
    "## 4. Boş widget görünümü",
    "## 5. Kaynak hatası görünümü",
    "## 6. Klavye odağı",
    "## 7. Tasarım tokenları",
]
NEW_TOKENS_HEADING = "### 7.2 Yeni tokenlar"
TOKEN = re.compile(r"--[a-z][a-z0-9-]*")


def read_design():
    return DESIGN.read_text(encoding="utf-8")


def section(text, heading):
    """Returns the text from a heading up to the next heading of the same or a higher level."""
    start = text.index(heading)
    level = len(heading) - len(heading.lstrip("#"))
    rest = text[start + len(heading):]
    nxt = re.search(r"^#{1,%d} " % level, rest, flags=re.M)
    return rest[: nxt.start()] if nxt else rest


# PR #20 renamed the tokens in tokens.css: "--sp-1" became "--sb-space-1",
# "--r-card" became "--sb-radius-card" and "--accent" became "--sb-accent".
# The design file still uses the short names. This maps a shell name back to it.
SHELL_RENAMES = (("--sb-space-", "--sp-"), ("--sb-radius-", "--r-"), ("--sb-", "--"))


def design_name(token):
    for shell_prefix, design_prefix in SHELL_RENAMES:
        if token.startswith(shell_prefix):
            return design_prefix + token[len(shell_prefix):]
    return token


def page_tokens():
    """Returns the tokens defined in the page and in the shell token file."""
    names = set()
    for path in (PAGE, TOKENS_CSS):
        if path.is_file():
            found = re.findall(r"(--[a-z][a-z0-9-]*)\s*:", path.read_text(encoding="utf-8"))
            names |= {design_name(token) for token in found}
    return names


class DesignFileTest(unittest.TestCase):
    def test_file_exists(self):
        self.assertTrue(DESIGN.is_file(), "docs/design/engel-widgetlari.md is missing")

    def test_seven_topics_in_order(self):
        text = read_design()
        positions = []
        for heading in SECTIONS:
            self.assertIn(heading, text)
            positions.append(text.index(heading))
        self.assertEqual(positions, sorted(positions))

    def test_phone_view_comes_first(self):
        text = read_design()
        first_numbered = re.search(r"^## \d+\. .*$", text, flags=re.M).group(0)
        self.assertTrue(first_numbered.startswith(SECTIONS[0]))
        phone = section(text, SECTIONS[0])
        for width in ("320", "360", "375", "390"):
            self.assertIn(width + " CSS px", phone)
        # 320 is told before the other widths.
        self.assertLess(phone.index("320 CSS px"), phone.index("360 CSS px"))

    def test_columns(self):
        wide = section(read_design(), SECTIONS[1])
        self.assertIn("iki sütun", wide)
        self.assertIn("üç sütun", wide)

    def test_row_has_four_facts(self):
        row = section(read_design(), SECTIONS[2])
        for word in ("Neden cümlesi", "Yaş", "Bekleyen iş sayısı", "Sahip"):
            self.assertIn(word, row)

    def test_fixed_messages(self):
        text = read_design()
        self.assertIn("Bu türde açık engel yok.", section(text, SECTIONS[3]))
        self.assertIn("Veri eksik olabilir.", section(text, SECTIONS[4]))

    def test_type_rules_are_stated(self):
        text = read_design()
        self.assertIn("Outfit", text)
        self.assertIn("14 CSS px", text)


class NoHardCodedValueTest(unittest.TestCase):
    """Colours, spacing, radius and durations are written with token names only."""

    def test_no_colour_literal(self):
        text = read_design()
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", text), [])
        self.assertEqual(re.findall(r"\b(?:rgba?|hsla?|oklch)\(", text), [])

    def test_no_length_or_time_literal(self):
        text = read_design()
        # Screen widths are written as "320 CSS px". Every other length must be a token.
        allowed = re.sub(r"\d+ CSS px", "", text)
        self.assertEqual(re.findall(r"\d+(?:\.\d+)?\s?(?:px|rem|em|ms)\b", allowed), [])
        self.assertEqual(re.findall(r"cubic-bezier", text), [])


class TokenTest(unittest.TestCase):
    def test_every_named_token_is_known(self):
        text = read_design()
        new_tokens = set(TOKEN.findall(section(text, NEW_TOKENS_HEADING)))
        known = page_tokens() | new_tokens
        unknown = sorted(set(TOKEN.findall(text)) - known)
        self.assertEqual(unknown, [], "tokens that are neither in the page nor listed as new")

    def test_new_tokens_are_really_new(self):
        new_tokens = set(TOKEN.findall(section(read_design(), NEW_TOKENS_HEADING)))
        self.assertTrue(new_tokens)
        self.assertEqual(sorted(new_tokens & page_tokens()), [])

    def test_tokens_section_names_tokens(self):
        tokens = set(TOKEN.findall(section(read_design(), SECTIONS[6])))
        self.assertGreaterEqual(len(tokens), 10)


if __name__ == "__main__":
    unittest.main()
