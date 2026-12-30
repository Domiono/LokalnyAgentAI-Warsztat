"""Self-tests for transcript accounting, using in-memory fake observations only."""
from pathlib import Path
import tempfile
import unittest
from coverage059 import WEB, GOALS, report, web_confirmed
from scenarios import cases
from turn_fingerprint059 import fingerprint


def samples():
    rows = {}
    for suite in {entry[1] for entry in GOALS}:
        for i, item in enumerate(cases(suite)):
            digest = fingerprint(item["input"])
            for os in (["android"] if suite in WEB else ["desktop", "android"]):
                rows[suite, i, os] = {"input": digest, "saved_input": digest,
                                     "reply": fingerprint("illustration"), "chars": 12}
    return rows


class Coverage(unittest.TestCase):
    def test_require_every_turn(self):
        rows = samples()
        whole = report(rows, set(WEB))
        self.assertEqual(whole["covered"], len(GOALS))
        self.assertEqual(whole["paired"]["expected"], 284)
        self.assertEqual(whole["paired"]["identical"], 284)
        del rows["kontekst", 16, "android"]
        self.assertFalse(any(row["complete"] for row in report(rows, set(WEB))["evidence"]
                             if row["suite"] == "kontekst"))

    def test_changed_question_not_corroborated_by_the_second_client(self):
        rows = samples()
        for os in ("android", "desktop"):
            rows["diagnoza", 0, os]["input"] = fingerprint("unrelated")
        self.assertEqual(report(rows, set(WEB))["covered"], len(GOALS) - 1)

    def test_differing_replies_are_reported_separately(self):
        rows = samples()
        rows["pamiec", 0, "android"]["reply"] = fingerprint("differing system memory")
        summary = report(rows, set(WEB))
        self.assertEqual(summary["covered"], len(GOALS))
        self.assertEqual(summary["paired"]["identical"], summary["paired"]["expected"] - 1)

    def test_web_interception_needs_both_clients(self):
        rows = samples()
        self.assertEqual(report(rows, set())["covered"], len(GOALS) - 3)
        rows.pop(("internet", 1, "android"))
        self.assertEqual(report(rows, set(WEB))["covered"], len(GOALS) - 1)
        with tempfile.TemporaryDirectory() as work:
            demo = Path(work) / "mock.log"
            demo.write_text("PASS Chromium internet 4 chat turns with 4 reads\n" * 2, encoding="utf-8")
            self.assertEqual(web_confirmed([demo]), {"internet"})
            demo.write_text("PASS Chromium zrodla 16 chat turns with 3 reads\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                web_confirmed([demo])


if __name__ == "__main__":
    unittest.main()
