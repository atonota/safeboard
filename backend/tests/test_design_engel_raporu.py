"""Checks the screen design of the full blocker report (design sections 3.2, 3.3 and 3.4).

The design is a Markdown file. These tests keep its acceptance criteria true:
nine topics in order, 320 CSS px first, a screen text example for each of the
ten row fields, no hard-coded colour or spacing value, and every named token
either exists in frontend/src/shell/tokens.css or is listed as a new token.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "docs" / "design" / "engel-raporu.md"
# The shell keeps the design tokens in this file. Every name starts with "--sb-".
PAGE = ROOT / "frontend" / "src" / "shell" / "tokens.css"

# The nine topics of the task, in the order the file must tell them.
SECTIONS = [
    "## 1. Telefon görünümü",
    "## 2. Tablet ve masaüstü görünümü",
    "## 3. Satırdaki on alan",
    "## 4. Ortak köke göre gruplama",
    "## 5. Satır ayrıntısı",
    "## 6. Boş rapor ve kaynak hatası görünümü",
    "## 7. Sütun genişlikleri",
    "## 8. Klavye odağı ve tablo kaydırması",
    "## 9. Tasarım tokenları",
]
FILTERS_HEADING = "## 10. Raporun verdiği süzgeçler"
NEW_TOKENS_HEADING = "### 9.2 Yeni tokenlar"
TOKEN = re.compile(r"--[a-z][a-z0-9-]*")

# The ten row fields, in the order of design section 3.2.
FIELDS = [
    "Kök engel",
    "Sahibi",
    "Yaşı",
    "Bekleyen iş",
    "Eskalasyon basamağı",
    "Nedeni",
    "Sınıfı",
    "Aşaması",
    "Tekrar",
    "Kaynak uyarısı",
]
# A screen text example is written between Turkish double quotes.
QUOTED = re.compile(r"“[^”]+”")


def read_design():
    return DESIGN.read_text(encoding="utf-8")


def section(text, heading):
    """Returns the text from a heading up to the next heading of the same or a higher level."""
    start = text.index(heading)
    level = len(heading) - len(heading.lstrip("#"))
    rest = text[start + len(heading):]
    nxt = re.search(r"^#{1,%d} " % level, rest, flags=re.M)
    return rest[: nxt.start()] if nxt else rest


def table_rows(text):
    """Returns the cells of every Markdown table row, without the header separator."""
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", line):
            rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def page_tokens():
    return set(re.findall(r"(--[a-z][a-z0-9-]*)\s*:", PAGE.read_text(encoding="utf-8")))


class DesignFileTest(unittest.TestCase):
    def test_file_exists(self):
        self.assertTrue(DESIGN.is_file(), "docs/design/engel-raporu.md is missing")

    def test_nine_topics_in_order(self):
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

    def test_phone_view_is_a_list_not_a_table(self):
        phone = section(read_design(), SECTIONS[0])
        self.assertIn("liste öğesi", phone)
        self.assertIn("Tablo kullanılmaz.", phone)

    def test_wide_view_is_a_scrolling_table(self):
        wide = section(read_design(), SECTIONS[1])
        self.assertIn("kendi kutusunda yatay kayar", wide)
        self.assertIn("İlk sütun yapışkandır.", wide)
        self.assertIn("Sayfa yatay taşmaz.", wide)

    def test_type_rules_are_stated(self):
        text = read_design()
        self.assertIn("Outfit", text)
        self.assertIn("14 CSS px", text)


class RowFieldsTest(unittest.TestCase):
    """Each of the ten row fields has a screen text example."""

    def field_rows(self):
        rows = table_rows(section(read_design(), SECTIONS[2]))
        return {row[1]: row for row in rows if len(row) >= 3 and row[1] in FIELDS}

    def test_ten_fields_in_order(self):
        fields = section(read_design(), SECTIONS[2])
        rows = [row[1] for row in table_rows(fields) if len(row) >= 3 and row[1] in FIELDS]
        self.assertEqual(rows[: len(FIELDS)], FIELDS)

    def test_every_field_has_a_screen_text_example(self):
        rows = self.field_rows()
        for field in FIELDS:
            self.assertIn(field, rows)
            self.assertTrue(QUOTED.search(rows[field][2]), field + " has no screen text example")

    def test_examples_of_the_source_design(self):
        fields = section(read_design(), SECTIONS[2])
        for example in (
            "12 doğrudan, 19 dolaylı",
            "Kimse üstlenmedi.",
            "26 saat",
            "3 gün",
            "2. basamak. 3. basamak 18:00'de.",
            "Bu engel 30 gün içinde 3. kez açıldı.",
            "Kök, Paperclip özetinden farklı.",
        ):
            self.assertIn(example, fields)

    def test_root_cause_code_is_not_shown_in_the_row(self):
        self.assertIn("Kök neden kodu satırda gösterilmez.", section(read_design(), SECTIONS[2]))


class GroupAndDetailTest(unittest.TestCase):
    def test_grouping(self):
        group = section(read_design(), SECTIONS[3])
        self.assertIn("Ortak kök tek satırdır.", group)
        self.assertIn("alt kök", group)
        self.assertIn("aria-expanded", group)

    def test_detail_has_four_parts(self):
        detail = section(read_design(), SECTIONS[4])
        for part in ("Bekleyen işler", "Aşama geçmişi", "Kök neden kaydı", "Düğmeler"):
            self.assertIn("### 5.", detail)
            self.assertRegex(detail, r"### 5\.\d+ " + part)
        self.assertIn("Doğrudan bekleyen işler", detail)
        self.assertIn("Dolaylı bekleyen işler", detail)

    def test_empty_and_error_messages(self):
        states = section(read_design(), SECTIONS[5])
        for message in (
            "Açık engel yok.",
            "Bu süzgeçlere uyan engel yok.",
            "Veri eksik olabilir.",
            "Engel raporu okunamadı.",
        ):
            self.assertIn(message, states)


class ColumnAndKeyboardTest(unittest.TestCase):
    def test_every_column_has_a_width_token(self):
        columns = section(read_design(), SECTIONS[6])
        rows = {row[0]: row for row in table_rows(columns) if row and row[0] in FIELDS}
        self.assertEqual(sorted(rows), sorted(FIELDS))
        tokens = [TOKEN.search(rows[field][1]).group(0) for field in FIELDS]
        self.assertEqual(len(set(tokens)), len(FIELDS))
        for token in tokens:
            self.assertTrue(token.startswith("--sb-col-min-"), token)

    def test_headings_do_not_break_inside_a_word(self):
        self.assertIn("kelime ortasından bölünmez", section(read_design(), SECTIONS[6]))

    def test_keyboard_rules(self):
        keyboard = section(read_design(), SECTIONS[7])
        self.assertIn("Çevreleyen odak halkası kullanılmaz.", keyboard)
        self.assertIn("Sol ok", keyboard)
        self.assertIn("Sağ ok", keyboard)
        self.assertIn('tabindex="0"', keyboard)


class FilterTest(unittest.TestCase):
    def test_filter_bar_is_not_drawn_and_seven_filters_are_listed(self):
        filters = section(read_design(), FILTERS_HEADING)
        self.assertIn("Süzgeç çubuğu bu belgede çizilmez.", filters)
        names = [row[0] for row in table_rows(filters)]
        for name in (
            "Sınıf",
            "Takım",
            "Aşama",
            "Sahip türü",
            "Proje",
            "Yalnız ortak kökler",
            "`backlog` işlerini sayıya kat",
        ):
            self.assertIn(name, names)


class NoHardCodedValueTest(unittest.TestCase):
    """Colours, spacing, radius and durations are written with token names only."""

    def test_no_colour_literal(self):
        text = read_design()
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", text), [])
        self.assertEqual(re.findall(r"\b(?:rgba?|hsla?|oklch)\(", text), [])

    def test_no_length_or_time_literal(self):
        text = read_design()
        # Screen and column widths are written as "320 CSS px". Every other length must be a token.
        allowed = re.sub(r"\d+ CSS px", "", text)
        self.assertEqual(re.findall(r"\d+(?:\.\d+)?\s?(?:px|rem|em|ms)\b", allowed), [])
        self.assertEqual(re.findall(r"cubic-bezier", text), [])

    def test_widths_in_css_px_stay_in_their_places(self):
        """A width number is a screen width or the starting value of a new column token."""
        text = read_design()
        screen = {"320", "360", "375", "390", "480", "767", "768", "769", "1280"}
        outside = text.replace(section(text, NEW_TOKENS_HEADING), "")
        found = set(re.findall(r"(\d+) CSS px", outside))
        self.assertEqual(sorted(found - screen - {"14"}), [])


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

    def test_tokens_come_from_the_shell_file(self):
        self.assertTrue(PAGE.is_file(), "frontend/src/shell/tokens.css is missing")
        self.assertIn("--sb-accent", page_tokens())
        for token in TOKEN.findall(read_design()):
            self.assertTrue(token.startswith("--sb-"), token)

    def test_tokens_section_names_tokens(self):
        tokens = set(TOKEN.findall(section(read_design(), SECTIONS[8])))
        self.assertGreaterEqual(len(tokens), 20)


def page_theme_colours():
    """Returns the hex colours of the light theme and the dark theme of the token file."""
    page = PAGE.read_text(encoding="utf-8")
    dark_at = page.index("prefers-color-scheme: dark")
    themes = []
    for part in (page[:dark_at], page[dark_at:]):
        themes.append(dict(re.findall(r"(--[a-z][a-z0-9-]*)\s*:\s*(#[0-9a-fA-F]{6})\b", part)))
    return themes


def contrast(fg, bg):
    """Returns the WCAG 2.2 contrast ratio of two hex colours."""

    def luminance(hex_colour):
        channels = []
        for i in (1, 3, 5):
            c = int(hex_colour[i : i + 2], 16) / 255
            channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
        r, g, b = channels
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


class QuietTextContrastTest(unittest.TestCase):
    """“İlk kez açıldı.” and “Uyarı yok.” are readable on every surface (AJA-3146)."""

    QUIET = {
        "### 3.10 Tekrar": "“İlk kez açıldı.”",
        "### 3.11 Kaynak uyarısı": "“Uyarı yok.”",
    }

    def colour_token(self, heading, phrase):
        part = section(read_design(), heading)
        line = next(l for l in part.splitlines() if phrase in l and "rengi" in l)
        return TOKEN.search(line.split("rengi", 1)[1]).group(0)

    def test_quiet_texts_use_ink_2(self):
        for heading, phrase in self.QUIET.items():
            self.assertEqual(self.colour_token(heading, phrase), "--sb-ink-2", heading)

    def test_quiet_texts_reach_aa_contrast_in_both_themes(self):
        for heading, phrase in self.QUIET.items():
            token = self.colour_token(heading, phrase)
            for theme in page_theme_colours():
                for surface in ("--sb-surface", "--sb-surface-2"):
                    ratio = contrast(theme[token], theme[surface])
                    self.assertGreaterEqual(ratio, 4.5, f"{phrase} {token} on {surface}: {ratio:.2f}")

    def test_token_table_and_decisions_name_the_new_colour(self):
        text = read_design()
        self.assertNotIn("--sb-muted", text)
        rows = {row[0]: row[1] for row in table_rows(section(text, "### 9.1 Var olan tokenlar"))}
        for phrase in self.QUIET.values():
            self.assertIn(phrase, rows["`--sb-ink-2`"])
        decisions = section(text, "## 13. Bu belgede verilen tasarım kararları")
        self.assertIn("`--sb-ink-2`", decisions)


class ConsistencyTest(unittest.TestCase):
    def test_desktop_layout_names_both_flexible_columns(self):
        desktop = section(read_design(), "### 2.6 Masaüstünde düzen")
        self.assertIn("“Nedeni” ve “Kaynak uyarısı” sütunları", desktop)

    def test_new_tokens_do_not_name_a_missing_file(self):
        new = section(read_design(), NEW_TOKENS_HEADING)
        for path in re.findall(r"`([\w./-]+\.md)`", new):
            self.assertTrue((ROOT / path).is_file(), path)
        self.assertNotIn("engel-widgetlari.md", new)
        self.assertIn("İlk üç token", new)


if __name__ == "__main__":
    unittest.main()
