"""Checks the screen design of the blocker action buttons (design sections 4.2, 4.4 and 4.6).

The design is a Markdown file. These tests keep its acceptance criteria true:
nine buttons in the order of the source design, four drawn states for each
button, a reason text next to a disabled button, the note under the customer
question box, a screen text for each of the four outcomes, 320 CSS px first,
no hard-coded colour or spacing value, and every named token either exists in
the page or is listed as a new token.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "docs" / "design" / "engel-eylemleri.md"
PAGE = ROOT / "frontend" / "src" / "shell" / "tokens.css"

# The topics of the task, in the order the file must tell them.
SECTIONS = [
    "## 1. Telefon görünümü",
    "## 2. Dokuz düğme",
    "## 3. Düğmenin dört durumu",
    "## 4. Her düğmenin dört durumu",
    "## 5. Dört sonucun ekran metni",
    "## 6. “Müşteriye sor” soru kutusu",
    "## 7. “Kök nedeni kaydet” kod seçme kutusu",
    "## 8. “Başka ajana ver” ajan seçme kutusu",
    "## 9. Tablet ve masaüstü görünümü",
    "## 10. Klavye odağı",
    "## 11. Tasarım tokenları",
    "## 12. Hareket",
]
PHONE, BUTTONS, STATES, PER_BUTTON, OUTCOMES, QUESTION, CODE, AGENT, WIDE, KEYBOARD, TOKENS, MOTION = SECTIONS
NEW_TOKENS_HEADING = "### 11.2 Yeni tokenlar"
TOKEN = re.compile(r"--[a-z][a-z0-9-]*")

# The nine buttons and their action types, in the order of design section 4.2.
BUTTON_ROWS = [
    ("Eskalasyonu başlat", "`escalate_next`"),
    ("Sahibine ver", "`assign_owner`"),
    ("Başka ajana ver", "`assign_agent`"),
    ("Ajanı uyandır", "`wake_agent`"),
    ("Müşteriye sor", "`customer_question`"),
    ("Kaizen adayı yap", "`kaizen_candidate`"),
    ("Kök nedeni kaydet", "`root_cause_record`"),
    ("Paperclip'te aç", "Bağlantı"),
    ("GitHub'da aç", "Bağlantı"),
]
NAMES = [name for name, _ in BUTTON_ROWS]
ACTIONS = NAMES[:7]
LINKS = NAMES[7:]
STATE_NAMES = ["Etkin", "Pasif", "İstek gönderildi", "Sonuç geldi"]
OUTCOME_CODES = ["`done`", "`skipped_state_changed`", "`denied`", "`failed`"]
NO_PERMISSION = "Bu eylem için yetkiniz yok."
QUESTION_NOTE = "Soru müşteriye gitmez. Orkestratöre soru kartı açılır."
LINK_RECORD_HEADING = "### 2.5 Bağlantı basışının kaydı"
LINK_NOTICE_HEADING = "### 2.6 Kayıt uyarısı"
LINK_NOTICE = "Bu basış kayda yazılamadı."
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


def drawings(text):
    """Returns the body of every text drawing (a fenced ```text block)."""
    return re.findall(r"```text\n(.*?)```", text, flags=re.S)


def page_tokens():
    return set(re.findall(r"(--[a-z][a-z0-9-]*)\s*:", PAGE.read_text(encoding="utf-8")))


def button_section(text, number, name):
    return section(section(text, PER_BUTTON), "### 4.%d %s" % (number, name))


class DesignFileTest(unittest.TestCase):
    def test_file_exists(self):
        self.assertTrue(DESIGN.is_file(), "docs/design/engel-eylemleri.md is missing")

    def test_topics_in_order(self):
        text = read_design()
        positions = []
        for heading in SECTIONS:
            self.assertIn(heading, text)
            positions.append(text.index(heading))
        self.assertEqual(positions, sorted(positions))

    def test_phone_view_comes_first(self):
        text = read_design()
        first_numbered = re.search(r"^## \d+\. .*$", text, flags=re.M).group(0)
        self.assertTrue(first_numbered.startswith(PHONE))
        phone = section(text, PHONE)
        for width in ("320", "360", "375", "390"):
            self.assertIn(width + " CSS px", phone)
        # 320 is told before the other widths.
        self.assertLess(phone.index("320 CSS px"), phone.index("360 CSS px"))
        # The wide view is told after the phone view.
        self.assertLess(text.index(PHONE), text.index(WIDE))

    def test_phone_view_does_not_overflow(self):
        phone = section(read_design(), PHONE)
        self.assertIn("Sayfa yatay taşmaz.", phone)
        self.assertIn("alt alta", phone)
        self.assertTrue(drawings(phone), "the 320 CSS px view has no drawing")

    def test_wide_view(self):
        wide = section(read_design(), WIDE)
        self.assertIn("768 CSS px", wide)
        self.assertIn("1280 CSS px", wide)
        self.assertIn("Sayfa yatay taşmaz.", wide)
        self.assertTrue(drawings(wide), "the wide view has no drawing")

    def test_type_rules_are_stated(self):
        text = read_design()
        self.assertIn("Outfit", text)
        self.assertIn("14 CSS px", text)

    def test_no_curved_accent_edge(self):
        self.assertIn("renkli vurgu çizgisi konmaz", read_design())


class NineButtonsTest(unittest.TestCase):
    def test_nine_buttons_in_the_order_of_the_source_design(self):
        rows = table_rows(section(read_design(), BUTTONS))
        found = [(row[0].strip("“”"), row[1]) for row in rows if row[0].strip("“”") in NAMES]
        self.assertEqual(found[: len(BUTTON_ROWS)], BUTTON_ROWS)

    def test_a_button_that_does_not_apply_is_not_shown(self):
        buttons = section(read_design(), BUTTONS)
        self.assertIn("hiç görünmez", buttons)
        self.assertRegex(buttons, r"GitHub'da olmayan engelde “GitHub'da aç” (düğmesi )?görünmez")

    def test_links_open_in_a_new_tab(self):
        buttons = section(read_design(), BUTTONS)
        self.assertIn("yeni sekmede", buttons)
        self.assertIn('`target="_blank"`', buttons)
        self.assertIn('`rel="noopener noreferrer"`', buttons)
        self.assertNotIn("aynı sekmede açılır", read_design())

    def test_no_line_says_a_link_press_is_not_recorded(self):
        text = read_design()
        self.assertNotIn("deftere yazılmaz", section(text, BUTTONS))
        self.assertNotIn("Bağlantı uca istek atmaz", text)
        self.assertNotIn("Bağlantıya basmak deftere yazılmaz", text)


class LinkRecordTest(unittest.TestCase):
    """Design section 4.6: every press of the two links is written to the audit record."""

    def record(self):
        return section(section(read_design(), BUTTONS), LINK_RECORD_HEADING)

    def notice(self):
        return section(section(read_design(), BUTTONS), LINK_NOTICE_HEADING)

    def test_every_press_sends_a_record_request(self):
        record = self.record()
        self.assertIn("`POST /api/blockers/{blocker_id}/link-opens`", record)
        for name in ("`link_kind`", "`client_request_id`", "`keepalive: true`"):
            self.assertIn(name, record)
        self.assertIn("Her basış", record)
        self.assertIn("AJA-2996", record)

    def test_link_does_not_wait_for_the_record(self):
        record = self.record()
        self.assertIn("Ekran kayıt yanıtını beklemez.", record)
        self.assertIn("Kayıt yazılamasa da bağlantı açılır.", record)

    def test_three_ways_of_pressing_are_recorded(self):
        record = self.record()
        for way in ("fare", "Enter", "orta tuş", "Ctrl"):
            self.assertIn(way, record)
        self.assertIn("basış sayılmaz", record)

    def test_notice_text_and_screen_reader(self):
        notice = self.notice()
        self.assertIn("“" + LINK_NOTICE + "”", notice)
        self.assertIn('role="status"', notice)
        self.assertIn(LINK_NOTICE, "".join(drawings(notice)))

    def test_notice_closes_itself_and_keeps_the_focus(self):
        notice = self.notice()
        self.assertIn("kendiliğinden kapanır", notice)
        self.assertIn("Uyarı odağı başka yere taşımaz.", notice)
        self.assertIn("`--sb-notice-hold`", notice)

    def test_notice_size_and_phone_width(self):
        notice = self.notice()
        self.assertIn("`--sb-fs-sm`", notice)
        self.assertIn("Uyarı 320 CSS px genişlikte yatay taşmaz.", notice)
        for drawing in drawings(notice):
            for line in drawing.splitlines():
                self.assertLessEqual(len(line), 36, line)

    def test_notice_shows_only_when_the_record_fails(self):
        notice = self.notice()
        for code in ("`201`", "`403`", "`422`", "`5xx`"):
            self.assertIn(code, notice)


class FourStatesTest(unittest.TestCase):
    def test_four_states_are_described_in_order(self):
        states = section(read_design(), STATES)
        positions = []
        for number, name in enumerate(STATE_NAMES, start=1):
            heading = "### 3.%d %s" % (number, name)
            self.assertIn(heading, states)
            positions.append(states.index(heading))
            self.assertTrue(drawings(section(states, heading)), name + " has no drawing")
        self.assertEqual(positions, sorted(positions))

    def test_disabled_button_has_a_reason_next_to_it(self):
        disabled = section(section(read_design(), STATES), "### 3.2 Pasif")
        self.assertIn("“" + NO_PERMISSION + "”", disabled)
        self.assertIn('aria-disabled="true"', disabled)
        self.assertIn("aria-describedby", disabled)
        self.assertIn(NO_PERMISSION, "".join(drawings(disabled)))

    def test_every_button_has_its_own_part_in_order(self):
        text = read_design()
        per_button = section(text, PER_BUTTON)
        positions = []
        for number, name in enumerate(NAMES, start=1):
            heading = "### 4.%d %s" % (number, name)
            self.assertIn(heading, per_button)
            positions.append(per_button.index(heading))
        self.assertEqual(positions, sorted(positions))

    def test_every_button_has_four_drawn_states(self):
        text = read_design()
        for number, name in enumerate(NAMES, start=1):
            part = button_section(text, number, name)
            drawn = "".join(drawings(part))
            self.assertTrue(drawn, name + " has no drawing")
            positions = []
            for state in STATE_NAMES:
                label = state + ":"
                self.assertIn(label, drawn, "%s has no drawing of the state %s" % (name, state))
                positions.append(drawn.index(label))
            self.assertEqual(positions, sorted(positions), name)
            self.assertIn(name, drawn)

    def test_every_action_button_draws_the_reason_and_the_waiting_text(self):
        text = read_design()
        for number, name in enumerate(ACTIONS, start=1):
            drawn = "".join(drawings(button_section(text, number, name)))
            self.assertIn(NO_PERMISSION, drawn, name)
            self.assertRegex(drawn, r"İstek gönderildi\. Sonuç bekleniyor\.|Kaydediliyor\.", name)

    def test_links_say_which_states_they_do_not_have(self):
        text = read_design()
        for number, name in enumerate(NAMES, start=1):
            if name not in LINKS:
                continue
            part = button_section(text, number, name)
            drawn = "".join(drawings(part))
            self.assertEqual(drawn.count("Bu durum yoktur."), 2, name)
            # The only outcome of a link is the record notice.
            self.assertIn(LINK_NOTICE, drawn.split("Sonuç geldi:")[1], name)
            self.assertIn("yeni sekmede", part, name)


class OutcomeTextTest(unittest.TestCase):
    def outcome_rows(self):
        rows = table_rows(section(read_design(), OUTCOMES))
        return {row[0]: row for row in rows if row and row[0] in OUTCOME_CODES}

    def test_four_outcomes_have_a_screen_text(self):
        rows = self.outcome_rows()
        self.assertEqual(sorted(rows), sorted(OUTCOME_CODES))
        for code in OUTCOME_CODES:
            self.assertTrue(QUOTED.search(rows[code][1]), code + " has no screen text")

    def test_four_outcomes_in_the_order_of_the_source_design(self):
        rows = table_rows(section(read_design(), OUTCOMES))
        found = [row[0] for row in rows if row and row[0] in OUTCOME_CODES]
        self.assertEqual(found[:4], OUTCOME_CODES)

    def test_every_action_has_a_done_text(self):
        outcomes = section(read_design(), OUTCOMES)
        rows = {row[0].strip("“”"): row for row in table_rows(outcomes) if row}
        for name in ACTIONS:
            self.assertIn(name, rows)
            self.assertTrue(QUOTED.search(rows[name][1]), name + " has no done text")

    def test_outcome_is_not_told_by_colour_only(self):
        self.assertIn("yalnız renkle anlatılmaz", section(read_design(), OUTCOMES))


class BoxesTest(unittest.TestCase):
    def test_question_box_says_the_question_does_not_go_to_the_customer(self):
        question = section(read_design(), QUESTION)
        self.assertIn("“" + QUESTION_NOTE + "”", question)
        drawn = "".join(drawings(question))
        self.assertIn("Soru müşteriye gitmez.", drawn)
        self.assertIn("Orkestratöre soru kartı", drawn)
        self.assertIn("textarea", question)
        self.assertIn("aria-describedby", question)

    def test_code_is_picked_from_the_dictionary_only(self):
        code = section(read_design(), CODE)
        self.assertIn("Kod yalnız sözlükten seçilir.", code)
        self.assertIn('role="listbox"', code)
        self.assertIn("İşletim sisteminin açılır menüsü kullanılmaz.", code)
        self.assertIn("Serbest metin", code)
        self.assertTrue(drawings(code), "the code box has no drawing")

    def test_agent_box_is_drawn(self):
        agent = section(read_design(), AGENT)
        self.assertIn('role="listbox"', agent)
        self.assertTrue(drawings(agent), "the agent box has no drawing")

    def test_boxes_close_with_escape_and_return_focus(self):
        text = read_design()
        for heading in (QUESTION, CODE, AGENT):
            self.assertIn("Escape", section(text, heading), heading)
        self.assertIn("Odak kutuyu açan düğmeye döner.", text)


class KeyboardAndMotionTest(unittest.TestCase):
    def test_keyboard_rules(self):
        keyboard = section(read_design(), KEYBOARD)
        self.assertIn("Çevreleyen odak halkası kullanılmaz.", keyboard)
        self.assertIn("--sb-focus-width", keyboard)
        self.assertIn("Tab", keyboard)
        self.assertIn("Enter", keyboard)

    def test_motion_uses_the_page_tokens(self):
        motion = section(read_design(), MOTION)
        self.assertIn("`--sb-dur`", motion)
        self.assertIn("`--sb-ease`", motion)
        self.assertIn("az hareket", motion)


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

    def test_widths_in_css_px_stay_in_their_places(self):
        """A width number is a screen width or the starting value of a new token."""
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

    def test_shared_new_tokens_keep_the_names_of_the_report_design(self):
        new_tokens = set(TOKEN.findall(section(read_design(), NEW_TOKENS_HEADING)))
        for token in ("--sb-fw-medium", "--sb-fw-strong", "--sb-line-w"):
            self.assertIn(token, new_tokens)

    def test_focus_width_comes_from_the_page(self):
        self.assertIn("--sb-focus-width", page_tokens())
        self.assertIn("`--sb-focus-width`", section(read_design(), "### 11.1 Var olan tokenlar"))

    def test_tokens_section_names_tokens(self):
        tokens = set(TOKEN.findall(section(read_design(), TOKENS)))
        self.assertGreaterEqual(len(tokens), 20)


class ContractTest(unittest.TestCase):
    """The interface contract decided by the architect (AJA-2793) is written in the design."""

    DENIED_CODES = [
        "`not_authorized`",
        "`target_paused`",
        "`target_not_found`",
        "`paperclip_rejected`",
        "`rule_forbidden`",
    ]

    def test_detail_endpoint_field_names(self):
        source = section(section(read_design(), STATES), "### 3.5 Ekran durumu nereden öğrenir?")
        for name in ("actions", "action_type", "enabled", "disabled_reason", "last_request", "completed_at"):
            self.assertIn("`%s`" % name, source)
        self.assertNotIn("alan adlarını vermez", source)

    def test_disabled_reason_codes_pick_the_reason_text(self):
        disabled = section(section(read_design(), STATES), "### 3.2 Pasif")
        rows = {row[0]: row for row in table_rows(disabled)}
        for code in ("`not_authorized`", "`open_question_card`"):
            self.assertIn(code, rows)
            self.assertTrue(QUOTED.search(rows[code][1]), code)

    def test_open_question_card_field_disables_the_question_button(self):
        self.assertIn("`open_question_card`", button_section(read_design(), 5, "Müşteriye sor"))

    def test_every_denied_code_has_a_screen_sentence(self):
        denied = section(section(read_design(), OUTCOMES), "### 5.3")
        rows = {row[0]: row for row in table_rows(denied)}
        sentences = []
        for code in self.DENIED_CODES:
            self.assertIn(code, rows)
            found = QUOTED.search(rows[code][1])
            self.assertTrue(found, code + " has no screen sentence")
            sentences.append(found.group(0))
        self.assertEqual(len(set(sentences)), len(sentences), "two codes share a sentence")
        self.assertIn("`reason_code`", denied)
        self.assertIn("tanımadığı kod", denied)

    def test_done_text_when_the_work_went_to_a_po_agent(self):
        done = section(section(read_design(), OUTCOMES), "### 5.2")
        self.assertIn("“Kök iş Team A PO ajanına verildi.”", done)
        for name in ("redirect_reason", "cross_team_po", "effective_target_agent_name"):
            self.assertIn("`%s`" % name, done)
        self.assertIn("“Kök iş verildi.”", done)

    def test_question_counter(self):
        question = section(read_design(), QUESTION)
        self.assertIn("`question_max_chars`", question)
        self.assertIn("karakter kaldı.", "".join(drawings(question)))
        self.assertIn("“Soru en çok 1000 karakter olabilir. Soruyu kısaltın.”", question)
        self.assertIn("`question_too_long`", question)
        self.assertIn("Sayaç 320 CSS px genişlikte taşmaz.", question)
        self.assertIn("`--sb-fs-sm`", section(question, "### 6.5 Sayaç"))

    def test_drawings_fit_the_phone(self):
        """A drawing line is never wider than the 320 CSS px drawing of the phone view."""
        text = read_design()
        for heading in (QUESTION, CODE, AGENT, OUTCOMES):
            for drawing in drawings(section(text, heading)):
                for line in drawing.splitlines():
                    self.assertLessEqual(len(line), 36, line)

    def test_dictionary_endpoint_and_groups(self):
        code = section(read_design(), CODE)
        self.assertIn("`GET /api/root-causes`", code)
        self.assertIn("AJA-2710", code)
        groups = section(code, "### 7.5 Kod grupları")
        for name in ("groups", "label", "family"):
            self.assertIn("`%s`" % name, groups)
        self.assertIn("Ekran grupları yeniden sıralamaz.", groups)

    def test_agent_list_endpoint(self):
        agent = section(read_design(), AGENT)
        self.assertIn("`GET /api/blockers/{blocker_id}/assignable-agents`", agent)
        self.assertIn("Durdurulmuş ajan listede görünmez.", agent)
        self.assertIn("şimdiki sahibi", agent)
        self.assertIn("`target_agent_id`", agent)

    def test_screen_is_turkish_only(self):
        text = read_design()
        self.assertNotIn("en-GB", text)
        self.assertIn('lang="tr"', text)

    def test_no_open_contract_question_is_left(self):
        text = read_design()
        self.assertNotIn("belli değil", text)
        self.assertNotIn("Kaynakta yazmayan konular", text)
        self.assertIn("AJA-2793", text)


if __name__ == "__main__":
    unittest.main()
