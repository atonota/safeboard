"""Fast checks for the fake ledger envelope data (AJA-2662, design sections 1.2, 1.4, 1.6 and 1.7).

The hash format comes from docs/decisions/0002-olay-zarfi-ozet-bicimi.md (AJA-2661).
"""
import copy
import hashlib
import json
import re
import unittest
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "audit_envelope"
FILES = ("events.json", "expected.json")

# Decision 4: the 13 keys of a version 1 hash text.
V1 = ("action", "actor_id", "actor_kind", "id", "issue_id", "occurred_at", "payload", "prev_hash", "recorded_at",
      "schema_version", "source", "source_ref", "team")
# Decision 1: version 2 adds 16 envelope fields. With "objects" the hash text has 29 keys.
ADDED = ("account_certainty", "account_ref", "actor_role", "causation_id", "corrects_event_uid", "correlation_id",
         "event_uid", "model", "observed_after", "outcome", "pr_ref", "requirement_id", "run_id", "schema_version",
         "source_code", "time_basis")
V2 = tuple(sorted(set(V1) | set(ADDED)))
OBJECT = ("link_basis", "object_id", "object_kind", "recorded_at")
OBJECT_KINDS = {"issue", "run", "pr", "requirement", "agent", "account", "kaizen"}
# The caller does not give these four fields; audit.record() sets them.
SET_BY_RECORD = {"id", "recorded_at", "prev_hash", "schema_version"}
ZERO = "0" * 64
TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z")
# Design section 1.2: event_uid recipe for each event type used here.
UID = {
    "run.queued": r"paperclip:run:{run_id}:queued", "run.started": r"paperclip:run:{run_id}:started",
    "run.finished": r"paperclip:run:{run_id}:finished", "event.corrected": r"safeboard:audit_event:{id}:corrected",
    "event.linked": r"safeboard:audit_event:{id}:linked",
    "quota.account_full": r"probe:quota:{account_ref}:full:",  # the file change time follows
    "action.requested": r"safeboard:action_request:{source_ref}:requested",
}
TITLES = {1: "2. sürüm", 2: "1. sürüm", 3: "koşu", 4: "iki kez", 5: "gereksinim", 6: "event.corrected",
          7: "event.linked", 8: "izin listesi", 9: "takma ad", 10: "Bozulmuş"}


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def hash_text(row):
    """Build the hash text of a ledger row as the decision note describes."""
    fields = V1 if row["schema_version"] == 1 else V2
    body = {field: row[field] for field in fields}
    if row["schema_version"] != 1:
        links = sorted(row["objects"], key=lambda link: (link["object_kind"], link["object_id"]))
        body["objects"] = [{field: link[field] for field in OBJECT} for link in links]
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def first_bad_id(rows):
    """Return the id of the first row whose hash or chain link is wrong, or None."""
    previous = ZERO
    for row in rows:
        if row["prev_hash"] != previous or sha256(hash_text(row)) != row["row_hash"]:
            return row["id"]
        previous = row["row_hash"]
    return None


class AuditEnvelopeFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("events.json")
        cls.expected = load("expected.json")
        cls.ledger = cls.expected["ledger"]
        cls.rows = {row["id"]: row for row in cls.ledger}
        cls.calls = {call["call"]: call for call in cls.data["calls"]}
        cls.results = {result["call"]: result for result in cls.expected["calls"]}
        cls.cases = {case["id"]: case for case in cls.expected["cases"]}

    def test_ten_cases_each_with_an_expected_result(self):
        self.assertTrue(self.data["fake"])
        self.assertEqual(sorted(self.cases), list(range(1, 11)))
        for number, case in self.cases.items():
            with self.subTest(case=number):
                self.assertIn(TITLES[number], case["title"])
                self.assertTrue(case["expected"])
                self.assertTrue(set(case["rows"]) <= set(self.rows))
                self.assertTrue(set(case.get("calls", [])) <= set(self.calls))
        self.assertEqual(sorted(self.results), sorted(self.calls))
        used = {number for call in self.calls.values() for number in call["cases"]}
        self.assertEqual(used, {1, 3, 4, 5, 6, 7, 8, 9})  # cases 2 and 10 do not go through audit.record()

    def test_rows_have_the_envelope_shape(self):
        self.assertEqual([row["id"] for row in self.ledger], list(range(1, len(self.ledger) + 1)))
        uids = [row["event_uid"] for row in self.ledger if row["event_uid"] is not None]
        self.assertEqual(len(uids), len(set(uids)))
        for row in self.ledger:
            with self.subTest(row=row["id"]):
                self.assertEqual(set(row), set(V2) | {"row_hash", "objects", "hash_text"})
                self.assertIn(row["schema_version"], (1, 2))
                self.assertIsInstance(row["payload"], dict)
                self.assertIn(row["time_basis"], ("source", "observed") if row["schema_version"] == 2 else (None,))
                self.assertEqual(row["observed_after"] is not None, row["time_basis"] == "observed")
                for field in ("occurred_at", "recorded_at"):
                    self.assertRegex(row[field], TIME)
                pairs = [(link["object_kind"], link["object_id"]) for link in row["objects"]]
                self.assertEqual(len(pairs), len(set(pairs)))
                for link in row["objects"]:
                    self.assertEqual(set(link), set(OBJECT))
                    self.assertIn(link["object_kind"], OBJECT_KINDS)
                    self.assertIn(link["link_basis"], ("explicit", "inferred"))
                    self.assertEqual(link["recorded_at"], row["recorded_at"])
                    self.assertTrue(link["object_id"].isascii())

    def test_hashes_are_rebuilt_from_the_expected_text(self):
        for row in self.ledger:
            with self.subTest(row=row["id"]):
                self.assertEqual(hash_text(row), row["hash_text"])
                self.assertEqual(sha256(row["hash_text"]), row["row_hash"])
                self.assertEqual(len(json.loads(row["hash_text"])), 13 if row["schema_version"] == 1 else 29)
        self.assertIsNone(first_bad_id(self.ledger))
        self.assertEqual(self.ledger[0]["prev_hash"], ZERO)
        # The two examples of the decision note give the same hashes with this code.
        self.assertEqual(len(self.expected["note_examples"]), 2)
        for example in self.expected["note_examples"]:
            self.assertEqual(sha256(example["hash_text"]), example["sha256"])
            parsed = json.loads(example["hash_text"])
            self.assertEqual(hash_text({**parsed, "objects": parsed.get("objects", [])}), example["hash_text"])
        self.assertEqual(self.ledger[0]["hash_text"], self.expected["note_examples"][0]["hash_text"])
        # The task asks for the text and hash of one version 1 row and one linked version 2 row.
        picked = [self.rows[number] for number in self.expected["hash_examples"]]
        self.assertEqual([row["schema_version"] for row in picked], [1, 2])
        self.assertTrue(picked[1]["objects"])

    def test_calls_lead_to_the_expected_rows(self):
        allowlists = self.data["allowlists"]
        written = []
        for number, call in self.calls.items():
            result, event = self.results[number], call["event"]
            with self.subTest(call=number):
                self.assertEqual(set(event), set(V2) - SET_BY_RECORD)
                self.assertIn(event["action"], allowlists)
                self.assertRegex(call["recorded_at"], TIME)
                if not result["written"]:
                    self.assertEqual(set(result), {"call", "written", "reason", "existing_id"})
                    continue
                row = self.rows[result["id"]]
                written.append(row["id"])
                self.assertEqual((row["schema_version"], row["recorded_at"]), (2, call["recorded_at"]))
                kept = {key: value for key, value in event["payload"].items() if key in allowlists[event["action"]]}
                self.assertEqual(row["payload"], kept)
                self.assertEqual(sorted(set(event["payload"]) - set(kept)), result["dropped_payload_keys"])
                for field in set(event) - {"payload", "event_uid", "actor_id"}:
                    self.assertEqual(row[field], event[field], field)
                self.assertEqual([{k: link[k] for k in ("object_kind", "object_id", "link_basis")}
                                  for link in row["objects"]], call["objects"])
                tail = TIME.pattern if row["action"].startswith("quota.") else ""
                self.assertRegex(row["event_uid"], "^" + re.escape(UID[row["action"]].format(**row)) + tail + "$")
                if call["board_user"] is None:
                    self.assertEqual(row["actor_id"], event["actor_id"])
                if event["event_uid"] is not None:
                    self.assertEqual(row["event_uid"], event["event_uid"])
        legacy = [row["id"] for row in self.data["legacy_rows"]]
        self.assertEqual(legacy + written, [row["id"] for row in self.ledger])

    def test_cases_1_to_4_versions_run_events_and_repeat(self):
        v2 = [row for row in self.ledger if row["schema_version"] == 2]
        # 1: at least three version 2 rows; every envelope field is filled in at least one of them.
        self.assertGreaterEqual(len(v2), 3)
        self.assertEqual([row["id"] for row in v2], self.cases[1]["rows"])
        for field in V2:
            self.assertTrue(any(row[field] not in (None, {}) for row in v2), field)
        # 2: at least two version 1 rows at the head of the chain, with no new field and no link.
        v1 = [row for row in self.ledger if row["schema_version"] == 1]
        self.assertGreaterEqual(len(v1), 2)
        self.assertEqual([row["id"] for row in v1], list(range(1, len(v1) + 1)))
        self.assertEqual([row["id"] for row in v1], self.cases[2]["rows"])
        for row in v1:
            self.assertEqual(row["objects"], [])
            self.assertEqual([row[field] for field in ADDED if field != "schema_version"], [None] * 15)
            self.assertEqual({k: v for k, v in row.items() if k != "hash_text"},
                             {k: v for k, v in self.data["legacy_rows"][row["id"] - 1].items()})
        # 3: one run, three events, one source_ref, three event_uid values.
        trio = [self.rows[number] for number in self.cases[3]["rows"]]
        self.assertEqual([row["action"] for row in trio], ["run.queued", "run.started", "run.finished"])
        self.assertEqual(len({row["source_ref"] for row in trio}), 1)
        self.assertEqual(len({row["event_uid"] for row in trio}), 3)
        # 4: the same event_uid comes twice; one row is written.
        first, second = self.cases[4]["calls"]
        self.assertEqual(self.calls[first]["event"]["event_uid"], self.calls[second]["event"]["event_uid"])
        self.assertTrue(self.results[first]["written"])
        self.assertEqual(self.results[second], {"call": second, "written": False, "reason": "duplicate_event_uid",
                                                "existing_id": self.results[first]["id"]})
        uid = self.calls[first]["event"]["event_uid"]
        self.assertEqual([row["id"] for row in self.ledger if row["event_uid"] == uid], self.cases[4]["rows"])

    def test_cases_5_to_7_links_correction_and_late_link(self):
        # 5: one event linked to an issue, a PR and a requirement; one link is inferred.
        run = self.rows[self.cases[5]["rows"][0]]
        self.assertEqual(sorted(link["object_kind"] for link in run["objects"]), ["issue", "pr", "requirement"])
        self.assertEqual(sorted(link["link_basis"] for link in run["objects"]), ["explicit", "explicit", "inferred"])
        self.assertTrue(run["issue_id"] and run["pr_ref"] and run["requirement_id"])
        # 6: a wrong row and the event.corrected row that fixes it.
        wrong, fix = (self.rows[number] for number in self.cases[6]["rows"])
        self.assertEqual((fix["action"], fix["corrects_event_uid"]), ("event.corrected", wrong["event_uid"]))
        self.assertEqual(list(fix["payload"]), ["fields"])
        fields = fix["payload"]["fields"]
        self.assertFalse(set(fields) & {"id", "event_uid", "schema_version", "recorded_at", "prev_hash", "row_hash",
                                        "corrects_event_uid"})
        self.assertTrue(set(fields) <= set(V2))
        self.assertTrue(set(fields.get("payload", {})) <= set(self.data["allowlists"][wrong["action"]]))
        view = self.expected["corrected_view"]
        self.assertEqual(view["event_uid"], wrong["event_uid"])
        self.assertEqual(view["corrected_by"], [fix["event_uid"]])
        self.assertEqual(view["fields"], fields)
        self.assertTrue(all(wrong[field] != value for field, value in fields.items()))
        # 7: a link found later is written with an event.linked row; the old row keeps its hash.
        late = self.rows[self.cases[7]["rows"][0]]
        self.assertEqual((late["action"], late["payload"]), ("event.linked", {"target_event_uid": run["event_uid"]}))
        self.assertEqual([late[f] for f in ("issue_id", "run_id", "pr_ref", "requirement_id")], [None] * 4)
        self.assertEqual(len(late["objects"]), 1)
        links = self.expected["links_view"]
        self.assertEqual(links["event_uid"], run["event_uid"])
        both = [dict(link, from_event_id=row["id"]) for row in (run, late) for link in row["objects"]]
        self.assertEqual(links["objects"], both)

    def test_cases_8_and_9_allowlist_and_alias(self):
        # 8: a key outside the allowlist is not written.
        call = self.calls[self.cases[8]["calls"][0]]
        result = self.results[call["call"]]
        self.assertEqual(call["event"]["action"], "run.finished")
        self.assertTrue(result["dropped_payload_keys"])
        self.assertFalse(set(result["dropped_payload_keys"]) & set(self.rows[result["id"]]["payload"]))
        for key in result["dropped_payload_keys"]:
            self.assertNotIn(json.dumps(call["event"]["payload"][key], ensure_ascii=False),
                             json.dumps(self.expected, ensure_ascii=False))
        # 9: the board user's Tailscale name is never written; the row carries the alias.
        call = self.calls[self.cases[9]["calls"][0]]
        row = self.rows[self.results[call["call"]]["id"]]
        name = call["board_user"]["tailscale_name"]
        clean = name.strip().lower()
        self.assertNotEqual(name, clean)
        self.assertEqual((call["event"]["actor_kind"], call["event"]["actor_id"]), ("board_user", None))
        before, after = self.data["aliases_before"], self.expected["aliases_after"]
        self.assertNotIn(clean, [alias["tailscale_name"] for alias in before])
        self.assertEqual(after[:-1], before)
        numbers = [int(alias["alias"].split("-")[1]) for alias in after]
        self.assertEqual(numbers, list(range(1, len(after) + 1)))
        self.assertEqual(after[-1], {"alias": row["actor_id"], "tailscale_name": clean})
        self.assertRegex(row["actor_id"], r"^kisi-[1-9]\d*$")
        self.assertNotIn(clean, json.dumps(self.ledger, ensure_ascii=False).lower())
        for number, other in self.calls.items():
            self.assertEqual(other["board_user"] is not None, number == call["call"])

    def test_case_10_broken_chains_fail_at_the_changed_row(self):
        copies = {entry["name"]: entry for entry in self.data["tampered_copies"]}
        expected = {entry["name"]: entry for entry in self.expected["tampered"]}
        self.assertEqual(sorted(copies), ["link_changed", "row_field_changed"])
        self.assertEqual(sorted(expected), sorted(copies))
        for name, entry in copies.items():
            rows = copy.deepcopy(self.ledger)
            row = rows[entry["row_id"] - 1]
            if name == "link_changed":
                (target,) = [link for link in row["objects"] if (link["object_kind"], link["object_id"]) ==
                             (entry["object_kind"], entry["object_id"])]
            else:
                target = row
            with self.subTest(copy=name):
                self.assertNotEqual(target[entry["field"]], entry["value"])
                target[entry["field"]] = entry["value"]
                self.assertEqual(first_bad_id(rows), expected[name]["first_bad_id"])
                self.assertEqual(expected[name]["first_bad_id"], entry["row_id"])
                self.assertEqual(sha256(hash_text(row)), expected[name]["recomputed_row_hash"])
                self.assertEqual(row["row_hash"], expected[name]["stored_row_hash"])

    def test_fake_data_holds_no_real_record(self):
        # The two note examples are copied as they stand in the decision note, so they are left out here.
        expected = {key: value for key, value in self.expected.items() if key != "note_examples"}
        text = json.dumps([self.data, expected], ensure_ascii=False)
        self.assertEqual(sorted(path.name for path in FIXTURES.glob("*.json")), sorted(FILES))
        for pattern in (r"AJA-\d+", r"metafrappe", r"(?i)token|secret|password|bearer|api[_-]?key", r"gh[pousr]_\w+",
                        r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-", r"claude-0[1-5]\b", r"Team (A|B|SAFe)\b",
                        r"\.ts\.net", r":3100\b", r"@", r"https?://"):
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, text))


if __name__ == "__main__":
    unittest.main()
