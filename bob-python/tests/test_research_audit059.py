import copy
import json
from pathlib import Path
import unicodedata
import unittest
from unittest.mock import patch

import direct_compare055
import docs_lookup059
import public_web
import research
import research_audit059 as audit
import research_bundle054
import research_compare053
import research_source052
import research_more054

FOUR = "Program wymaga co najmniej 4 GB wolnej pamięci RAM."
EIGHT = FOUR.replace("4 GB", "8 GB")
TITLE = FOUR.replace("4 GB", "99 GB")
DESCRIPTION = FOUR.replace("4 GB", "75 GB")
TIME = 1700000000000


def source(url, phrase=FOUR):
    return {"kind": "web", "url": url, "read_at_epoch_ms": TIME,
            "excerpts": [TITLE, phrase], "citation_indexes": [1]}


def sample(*urls):
    if not urls:
        urls = ["https://example.org/a", "https://www.example.org/b"]
    rows = [source(u, EIGHT if i == 1 else FOUR) for i, u in enumerate(urls)]
    return research_more054.anchor("program RAM", list(urls), rows)


def answer(anchor, prompt):
    return audit.result(anchor, audit.request(prompt))[0]


def check(anchor, quote=FOUR, number=1):
    return answer(anchor, f"Sprawdź cytat S{number}: " + quote)


class ResearchAudit(unittest.TestCase):
    def test_commands_are_limited_to_the_previous_research(self):
        for prompt in ("Czy te źródła są niezależne?", "Oceń wiarygodność źródeł.",
                       "Prosze sprawdz niezaleznosc zapisanych zrodel", "Czy mogę ufać tym źródłom?"):
            self.assertEqual(audit.request(prompt), audit.Request())
        for prompt in ("Sprawdź w źródle S2: tekst", "Nie sprawdzaj cytatu",
                       "Znajdź cytat w internecie", "Porównaj źródła pod kątem RAM",
                       "Oceń wiarygodność strony example.org", "Sprawdź źródło S2"):
            self.assertIsNone(audit.request(prompt))
        self.assertIn("Potrzebuję odpowiedzi", check(None))

    def test_literal_polish_whitespace_case_and_punctuation(self):
        saved = sample()
        for quote in (FOUR, "„" + FOUR + "”", '"Program wymaga co najmniej 4 GB"',
                      unicodedata.normalize("NFD", FOUR), FOUR.replace(" ", "\u00a0 \n")):
            self.assertIn("Znalazłem ten cytat", check(saved, quote))
        for quote in (FOUR.lower(), FOUR.replace("ę", "e"), FOUR.replace(".", "!"),
                      "Program wymaga .* GB", "Program wymaga [...] GB", "wymaga co najmni"):
            self.assertIn("Nie znalazłem", check(saved, quote))
        cmd = audit.request("Zweryfikuj cytat ze źródła [S1]: «" + FOUR + "»")
        self.assertEqual(cmd, audit.Request(1, FOUR))
        self.assertNotIn(FOUR, cmd.history())
        self.assertIn("S1", cmd.history())

    def test_wrong_number_suggests_only_matching_other_captures(self):
        saved = sample()
        message = check(saved, FOUR, 2)
        self.assertIn("Nie znalazłem", message)
        self.assertIn("Ten sam tekst znalazłem w [S1]", message)
        self.assertNotIn("Ten sam tekst", check(saved, TITLE))
        self.assertIn("nie ma takiego źródła", check(saved, FOUR, 3))

    def test_never_match_inside_words_signed_amounts_or_decimal_amounts(self):
        quote = "4 GB wolnej pamięci"
        for prefix in ("1", "-","−", "+", "1,", "1.", "1/", "_", "x", "𐐀"):
            self.assertFalse(audit.contains(prefix + quote, quote))
            self.assertTrue(audit.contains(prefix + quote + " / " + quote, quote))
        for suffix in ("0", ".5", ",5", "/8", "a", "_", "\u0301"):
            self.assertFalse(audit.contains("co najmniej 4" + suffix, "co najmniej 4"))

    def test_avoid_cutting_signs_ranges_units_and_grouped_numbers(self):
        for text, quote in (
                ("Limit wynosi ±4 GB wolnej pamięci.", "4 GB wolnej pamięci"),
                ("Limit wynosi − 4 GB wolnej pamięci.", "4 GB wolnej pamięci"),
                ("Wynik to minus 4 stopnie w styczniu.", "4 stopnie w styczniu"),
                ("Limit transferu wynosi 4 GB/s.", "Limit transferu wynosi 4 GB"),
                ("Limit wynosi 4 GB/s.", "Limit wynosi 4 GB"),
                ("Koszt zakupu wynosi 1 024 PLN.", "Koszt zakupu wynosi 1"),
                ("Limit wynosi 1 024 GB wolnej pamięci.", "024 GB wolnej pamięci"),
                ("Limit wynosi 1’024 GB wolnej pamięci.", "024 GB wolnej pamięci"),
                ("Limit wynosi 1'024 GB wolnej pamięci.", "024 GB wolnej pamięci"),
                ("Wskaźnik wynosi .4 procent dziennie.", "4 procent dziennie"),
                ("Prognoza zakłada 4–8 GB.", "Prognoza zakłada 4"),
                ("Prognoza zakłada 4–8 GB wolnej pamięci.", "8 GB wolnej pamięci"),
                ("Obciążenie wzrosło do 4% dziennie.", "Obciążenie wzrosło do 4"),
                ("Prognoza zakłada 4 – 8 GB.", "Prognoza zakłada 4"),
                ("Prognoza zakłada 4 – 8 GB wolnej pamięci.", "8 GB wolnej pamięci"),
                ("Pojemność wynosi 4.5 GB.", "Pojemność wynosi 4."),
                ("Pojemność wynosi 4,5 GB.", "Pojemność wynosi 4,"),
                ("Limit transferu wynosi 4 GB / s.", "Limit transferu wynosi 4 GB"),
                ("Wskaźnik wynosi ,4 procent dziennie.", "4 procent dziennie"),
                ("Temperatura spadła do −4°C.", "Temperatura spadła do −4"),
                ("Czas reakcji ≤ 4 sekundy w każdej próbie.", "4 sekundy w każdej próbie"),
        ):
            with self.subTest(quote=quote):
                self.assertFalse(audit.contains(text, quote))
                self.assertTrue(audit.contains(text + " Dalej: " + quote, quote))
        for text, quote in (
                ("Limit wynosi ±4 GB wolnej pamięci.", "±4 GB wolnej pamięci"),
                ("Wynik to minus 4 stopnie w styczniu.", "minus 4 stopnie w styczniu"),
                ("Limit transferu wynosi 4 GB/s.", "Limit transferu wynosi 4 GB/s"),
                ("Limit transferu wynosi 4 GB / s.", "Limit transferu wynosi 4 GB / s"),
                ("Koszt zakupu wynosi 1 024 PLN.", "Koszt zakupu wynosi 1 024"),
                ("Limit wynosi 1’024 GB wolnej pamięci.", "1’024 GB wolnej pamięci"),
                ("Prognoza zakłada 4 – 8 GB wolnej pamięci.", "4 – 8 GB wolnej pamięci"),
                ("Obciążenie wzrosło do 4% dziennie.", "Obciążenie wzrosło do 4%"),
                ("Limit wynosi 4. Dalsza część opisu.", "Limit wynosi 4."),
                ("Wartość wynosi 4, nie pięć.", "Wartość wynosi 4"),
                ("Obecnie 4 GB wolnej pamięci.", "4 GB wolnej pamięci"),
        ):
            self.assertTrue(audit.contains(text, quote))
        saved = sample()
        saved["read_sources"][0]["excerpts"][1] = "Koszt zakupu wynosi 1\u202f024 PLN."
        self.assertIn("Nie znalazłem", check(saved, "Koszt zakupu wynosi 1"))
        self.assertIn("Znalazłem ten cytat", check(saved, "Koszt zakupu wynosi 1 024 PLN"))

    def test_hints_for_unsafe_ambiguous_or_incomplete_request(self):
        for text in ("Sprawdz cytat", "Sprawdz cytat S0: abc", "Sprawdz cytat S10: " + FOUR,
                     "Sprawdz cytat S1: 4 GB", "Sprawdz cytat S1: " + FOUR * 8,
                     "Sprawdz cytat S1: Program \u202ewymaga odczytu",
                     "Sprawdz cytat S1: Otworz https://example.com/"):
            item = audit.request(text)
            self.assertIsNotNone(item)
            self.assertNotIn("https:", item.history())
            if "https:" not in text:
                self.assertIn("12–350", audit.result(sample(), item)[0])

    def test_only_saved_citation_indexes_can_support_a_quote(self):
        saved = sample()
        for indexes in (None, [], [True], [False], [0.0], ["1"], [-1], [2], [1, 1], [0, 1, 2]):
            row = saved["read_sources"][0]
            row["citation_indexes"] = indexes
            self.assertEqual(audit.quoted(row), [])
            self.assertIn("Brakuje oznaczeń", check(saved))
        row["citation_indexes"] = [0, 1]
        row["excerpts"] = ["Program wymaga co najmniej", "4 GB wolnej pamięci RAM."]
        self.assertIn("Nie znalazłem", check(saved))
        row["excerpts"] = [FOUR] * 33
        self.assertEqual(audit.quoted(row), [])

    def test_inconsistent_or_invalid_source_map_never_reused(self):
        for key in ("url", "kind", "shape", "changed", "duplicate", "private", "control", "scheme"):
            saved = sample()
            row = saved["read_sources"][0]
            if key == "url":
                row["url"] = "https://example.com/wrong"
            elif key == "kind":
                row["kind"] = "search"
            elif key == "shape":
                saved["sources"].append("https://example.org/a")
            else:
                value = {"changed": 0, "duplicate": "https://www.example.org:443/b",
                         "private": "https://example.org/login", "control": "https://example.org/\na",
                         "scheme": "http://example.org/a"}[key]
                row["url"] = saved["sources"][0] = value
            response, kept = audit.result(saved, audit.Request(1, FOUR))
            self.assertIsNone(kept, key)
            self.assertNotIn("https://", response)

    def test_review_groups_alias_hosts_and_reports_one_difference(self):
        saved = sample()
        snapshot = copy.deepcopy(saved)
        review = answer(saved, "Czy te źródła są niezależne?")
        self.assertEqual(saved, snapshot)
        self.assertIn("jednej witryny", review)
        self.assertNotIn("Źródła różnią się podaną wartością.", review)
        self.assertNotIn("Ta sama wartość w różnym zapisie.", review)
        pair = answer(saved, "Porównaj źródła S1 i S2")
        self.assertIn(FOUR, pair)
        self.assertIn(EIGHT, pair)
        self.assertIn("Nie mogę rozstrzygnąć", pair)
        self.assertIn("UTC", review)
        self.assertNotIn("99 GB", review)
        review = answer(sample("https://example.org/a", "https://example.net/a"),
                        "Oceń wiarygodność źródeł")
        self.assertIn("wspólnego wydawcę", review)
        self.assertIn("nie określa daty publikacji", review)

    def test_bundled_sources_retain_ordinals_without_promoting_metadata(self):
        names = [f"https://example.org/page{i}" for i in range(9)]
        raw = sample(*names)
        self.assertIsNone(audit.result(raw, audit.Request())[1])
        _, bundled = research_bundle054.combine(raw)
        self.assertIn("Znalazłem ten cytat", check(bundled, FOUR, 9))
        self.assertNotIn("Znalazłem ten cytat", check(bundled, TITLE, 9))
        bundled["research_bundle"] = "true"
        self.assertIsNone(audit.result(bundled, audit.Request())[1])
        bundled["research_bundle"] = True
        for row in bundled["read_sources"][1:8]:
            row.pop("citation_indexes", None)
        self.assertIn("[S1] i [S9]", answer(bundled, "Oceń wiarygodność źródeł"))

    def test_pair_is_explicit_local_and_preserves_numbers_in_each_order(self):
        names = [f"https://example.org/page{i}" for i in range(1, 10)]
        _, saved = research_bundle054.combine(sample(*names))
        original = copy.deepcopy(saved)
        with patch("public_web.read_url", side_effect=AssertionError), patch("web_search.search", side_effect=AssertionError):
            for i in range(1, 10):
                for j in range(1, 10):
                    prompt = f"Czy źródła [S{i}] i S{j} się zgadzają?"
                    item = audit.request(prompt)
                    self.assertEqual(item.pair, (i, j))
                    text, kept = audit.result(saved, item)
                    self.assertIs(kept, saved)
                    if i == j:
                        self.assertIn("Podaj dwa różne numery", text)
                        self.assertNotIn("https:", text)
                        continue
                    self.assertIn(f"źródła [S{i}] i [S{j}]", text)
                    ordered = [f"[S{k}] {names[k-1]}" for k in (i, j)]
                    self.assertEqual([x for x in text.splitlines() if "https://" in x], ordered)
                    self.assertEqual(text.count("UTC"), 2)
                    self.assertNotIn(TITLE, text)
                    if 2 in (i, j):
                        self.assertIn(EIGHT, text)
                        self.assertIn(FOUR, text)
                        self.assertIn("Nie mogę rozstrzygnąć", text)
                        self.assertNotIn("Źródła różnią się podaną wartością.", text)
                        self.assertNotIn("Ta sama wartość w różnym zapisie.", text)
                    else:
                        self.assertIn("ten sam fragment", text)
        self.assertEqual(saved, original)

    def test_pair_does_not_consume_a_result_selection_or_a_topic(self):
        for prompt in ("Porównaj wiarygodność źródeł S2 i S1", "Porównaj źródła [S2] z [S1]",
                       "Zestaw zapisane źródła S2 i S1", "Czy S2 oraz S1 mówią to samo?",
                       "Czy źródła S2 i S1 są niezależne?", "Prosze ocen zgodnosc S2 i S1"):
            item = audit.request(prompt)
            self.assertEqual(item.pair, (2, 1))
            self.assertIn("S2 i S1", item.history())
        for prompt in ("Porównaj wyniki 2 i 1", "Porównaj S2 z S1", "Porównaj źródła pod kątem RAM",
                       "Czy S2 i S1?", "Nie porównuj źródeł S2 i S1", "Porównaj wiarygodność S2 i S1: tekst"):
            self.assertIsNone(audit.request(prompt))
        for ref in ("S0", "S10", "S01", "[S99]"):
            self.assertIn("Podaj dwa różne numery", answer(sample(), f"Porównaj źródła S2 i {ref}"))
        self.assertIn("nie ma obu wskazanych", answer(sample(), "Porównaj źródła S2 i S9"))
        self.assertIn("Potrzebuję odpowiedzi", answer(None, "Porównaj źródła S2 i S1"))

    def test_pair_checks_the_second_citation_and_distinguishes_ambiguous_values(self):
        saved = sample("https://example.org/a", "https://example.net/b")
        a, b = saved["read_sources"]
        shared = "Wersja stacjonarna wymaga łącza z dostępem do sieci."
        for row in (a, b):
            row["excerpts"].insert(1, shared)
            row["citation_indexes"] = [1, 2]
        prompt = "Porównaj wiarygodność S2 i S1"
        text = answer(saved, prompt)
        for part in ("wspólnego wydawcę", "ten sam fragment", EIGHT, FOUR):
            self.assertIn(part, text)
        self.assertNotIn("Źródła różnią się podaną wartością.", text)
        exact4, exact8 = [q.replace("co najmniej ", "") for q in (FOUR, EIGHT)]
        a["excerpts"][2], b["excerpts"][2] = exact4, exact8
        text = answer(saved, prompt)
        for part in ("wspólnego wydawcę", "[S2] 8 GB, [S1] 4 GB", "ten sam fragment", exact8, exact4):
            self.assertIn(part, text)
        b["excerpts"][2] = exact4.replace("4 GB", "4,00 GB")
        text = answer(saved, prompt)
        self.assertIn("Ta sama wartość w różnym zapisie", text)
        self.assertNotIn("różnią się", text)
        b["excerpts"][2] = exact8
        b["excerpts"][1] = exact4
        text = answer(saved, prompt)
        self.assertIn("kilka wartości", text)
        self.assertNotIn("różnią się", text)
        a["citation_indexes"] = [1]
        b["citation_indexes"] = [2]
        self.assertIn("Nie mogę rozstrzygnąć", answer(saved, prompt))
        del b["citation_indexes"]
        text = answer(saved, prompt)
        self.assertIn("Brakuje oznaczeń", text)
        for part in (EIGHT, FOUR, exact8, exact4, TITLE):
            self.assertNotIn(part, text)
        b["url"] = "https://example.net/another"
        self.assertNotIn("https:", answer(saved, prompt))

    def test_docs_lookup_uses_description_not_sphinx_signature(self):
        item = docs_lookup059.request("Co oznacza błąd KeyError w Pythonie?")
        text = "A requested key in a mapping cannot be found in this test example."
        def read(url):
            html = f"<dt>exception KeyError ¶</dt><dd><p>{text}</p></dd>"
            return public_web.extract(html.encode(), url)
        _, links, rows = docs_lookup059.run(item, reader=read)
        saved = research_more054.anchor(item.query, links, rows)
        self.assertIn("Znalazłem ten cytat", check(saved, text))
        self.assertIn("Nie znalazłem", check(saved, "exception KeyError"))
        _, bundled = research_bundle054.combine(saved)
        self.assertIn("Znalazłem ten cytat", check(bundled, text))

    def test_search_metadata_and_hidden_paragraphs_excluded(self):
        url = "https://example.org/news"
        def read(url):
            html = (f"<title>{TITLE}</title><meta name='description' content='{DESCRIPTION}'>"
                    f"<h1>{TITLE}</h1><p hidden>{EIGHT}</p><p>{FOUR}</p>")
            return public_web.extract(html.encode(), url)
        _, links, rows = research.run(
            "program RAM", "program RAM", reader=read,
            search=lambda _: {"links": [{"url": url, "snippet": EIGHT}]})
        saved = research_more054.anchor("program RAM", links, rows)
        with patch("public_web.read_url", side_effect=AssertionError), patch("web_search.search", side_effect=AssertionError):
            for source in (saved, research_bundle054.combine(saved)[1]):
                self.assertIn("Znalazłem ten cytat", check(source))
                for phrase in (DESCRIPTION, TITLE, EIGHT):
                    self.assertIn("Nie znalazłem", check(source, phrase))
                self.assertIn("jeden odczyt", answer(source, "Oceń wiarygodność źródeł"))

    def test_second_paragraph_can_be_checked_without_promoting_titles(self):
        extra = "Po instalacji aplikacja potrzebuje 7 GB przestrzeni na dysku."
        heading = extra.replace("7 GB", "88 GB")
        html = (f"<title>{TITLE}</title><meta name='description' content='{DESCRIPTION}'>"
                f"<h1>{heading}</h1><p>{FOUR}</p><p hidden>{EIGHT}</p><p>{extra}</p>")
        url = "https://example.org/a"
        _, links, rows = research.run(
            "program RAM", "program RAM", reader=lambda u: public_web.extract(html.encode(), u),
            search=lambda _: {"links": [{"url": url, "snippet": EIGHT}]})
        saved = research_more054.anchor("program RAM", links, rows)
        with patch("public_web.read_url", side_effect=AssertionError), patch("web_search.search", side_effect=AssertionError):
            for context in (saved, research_bundle054.combine(saved)[1]):
                row = context["read_sources"][0]
                self.assertEqual(audit.quoted(row), [FOUR])
                self.assertEqual(audit.passages(row), [FOUR, extra])
                for amount, quote in ((4, FOUR), (7, extra), (8, EIGHT),
                                      (75, DESCRIPTION), (88, heading), (99, TITLE)):
                    query = f"{amount} GB"
                    comparison = research_compare053.result(context, query)
                    single = research_source052.result(context, 1, query)
                    expected = amount in (4, 7)
                    self.assertEqual(quote in comparison, expected)
                    self.assertEqual(quote in single, expected)
                    self.assertEqual("Znalazłem ten cytat" in check(context, quote), expected)

    def test_corrupt_extra_indexes_preserve_only_the_primary_quotation(self):
        row = source("https://example.org/a")
        row["excerpts"].append(EIGHT)
        self.assertEqual(audit.passages(row), [FOUR])
        for bad in (None, [], [1, "2"], [1, True], [1, 2.0], [1, 3], [2, 1],
                    [2], [1, 2, 2], [-1, 1, 2], [1, 2, 3, 4], "1,2"):
            row["body_indexes"] = bad
            self.assertEqual(audit.passages(row), [FOUR])
        row["body_indexes"] = [1, 2]
        self.assertEqual(audit.passages(row), [FOUR, EIGHT])
        row.pop("citation_indexes")
        self.assertEqual(audit.passages(row), [])

    def test_end_to_end_fixture_prompts(self):
        cases = json.loads((Path(__file__).resolve().parents[2] / "qa-work/zrodla.json").read_text(encoding="utf-8"))
        extra = "Instalacja wymaga 24 GB na dysku."
        def read(url):
            html = f"<p>{FOUR}</p>" if url.endswith("a") else (
                f"<title>Program wykorzystuje 91 GB na dysku.</title><p>{EIGHT}</p><p>{extra}</p>")
            return public_web.extract(html.encode(), url)
        with patch("public_web.read_url", side_effect=read) as reader:
            for i, row in enumerate(cases):
                prompt = row["input"]
                if i == 0:
                    u, v, q = direct_compare055.requested(prompt)
                    text, links, sources = direct_compare055.run(u, v, q)
                    saved = direct_compare055.anchor(u, v, q, links, sources)
                elif research_bundle054.requested(prompt):
                    text, saved = research_bundle054.combine(saved)
                elif research_compare053.request(prompt):
                    text = research_compare053.result(saved, research_compare053.request(prompt))
                    self.assertIn(FOUR if "4 GB" in prompt else extra, text)
                    self.assertNotIn(EIGHT, text)
                    self.assertNotIn("91 GB", text)
                elif research_source052.request(prompt):
                    text = research_source052.result(saved, *research_source052.request(prompt))
                    self.assertIn("Źródło S2", text)
                else:
                    text, saved = audit.result(saved, audit.request(prompt))
                self.assertIn(row["expect"], text)
                if i in (0, 13, 15):
                    self.assertIn(FOUR, text)
                    self.assertIn(EIGHT, text)
                    self.assertNotIn("Źródła różnią się podaną wartością.", text)
                    self.assertNotIn("Ta sama wartość w różnym zapisie.", text)
            self.assertEqual(reader.call_count, 2)


if __name__ == "__main__":
    unittest.main()
