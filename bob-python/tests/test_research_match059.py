"""Deliberately misleading names, known inflections and ranking regressions."""
import unittest
import research
import page_evidence
import research_compare053

BAD = [
    ('TypeError', 'TypeErase'),
    ('KeyError', 'KeyErase'),
    ('ValueError', 'ValueEdit'),
    ('IndexError', 'Indexing'),
    ('ModuleNotFoundError', 'Modules'),
    ('Python KeyError', 'Python'),
    ('PermissionError', 'PermissionDenied'),
    ('FileNotFoundError', 'FileNotice'),
    ('GLB Godot', 'Godot'),
    ('glTF Blender', 'Blender'),
    ('RGB24', 'RGB248'),
    ('Godot4', 'Godot5'),
    ('fotografia', 'fototerapia'),
    ('programowanie', 'programista'),
    ('generacja', 'generator'),
    ('sygnatura', 'sygnalizacja'),
    ('konwersja', 'konwersacja'),
    ('Windows', 'windowless'),
    ('renderowanie', 'rendering'),
    ('modelowanie', 'modelarz'),
]
GOOD = [
    ('fotosyntezy', 'fotosynteza'),
    ('program', 'programu'),
    ('teksturowanie', 'teksturowanie'),
    ('tekstury', 'tekstura'),
    ('sprawdzenie', 'sprawdzeniu'),
    ('python', 'Pythonie'),
    ('GLB glTF', 'glTF'),
    ('Python TypeError', 'TypeError'),
    ('materialy', 'materiałów'),
    ('program', 'programem'),
    ('eksport', 'eksportu'),
    ('silnik', 'silnikiem'),
    ('format', 'formaty'),
    ('modele', 'modeli'),
    ('texture', 'textures'),
    ('folder', 'folderach'),
]


def sentence(name):
    return f"W artykule pojawia się nazwa {name} i szereg innych informacji."


class ResearchMatch(unittest.TestCase):
    def test_similar_names_are_not_enough(self):
        for question, term in BAD:
            with self.subTest(question=question, term=term):
                self.assertEqual(research._rank([sentence(term)], question), [])

    def test_common_inflections_and_technical_terms(self):
        for question, term in GOOD:
            row = sentence(term)
            with self.subTest(question=question, term=term):
                self.assertEqual(research._rank([row], question), [row])

    def test_more_complete_short_match_beats_long_partial(self):
        short = "Ten program wymaga czterech GB RAM."
        long = "Długi opis programu bez żadnych szczegółów technicznych lub danych."
        self.assertEqual(research._rank([long, short], "program RAM"), [short])

    def test_no_evidence_for_stopwords_or_beyond_the_limit(self):
        self.assertEqual(research._rank([sentence("co to jest")], "co to jest"), [])
        self.assertEqual(research._rank([""] * 300 + [sentence("Python")], "Python"), [])

    def test_reasons(self):
        self.assertIn("Pasują wszystkie hasła (2/2)", research._reason("program RAM", sentence("program RAM"), False))
        self.assertIn("Pasuje część haseł (1/2)", research._reason("program RAM", sentence("RAM"), False))
        self.assertIn("zbliżone formy słów (1)", research._reason("program", sentence("programie"), False))
        self.assertIn("początek definicji", research._reason("grafika", sentence("grafika"), True))



class SavedMatch(unittest.TestCase):
    url = "https://example.org/a"

    def saved(self, words):
        return {"kind": "web", "url": self.url, "excerpts": words}

    def answers(self, query, words):
        row = self.saved(words)
        anchor = {"kind": "research", "sources": [self.url], "read_sources": [row]}
        return (page_evidence.result(row, query),
                page_evidence.history_search([row], query)[0],
                research_compare053.result(anchor, query))

    def test_similar_prefixes_and_missing_identifiers(self):
        for query, term in BAD:
            with self.subTest(query=query):
                phrase = sentence(term)
                for answer in self.answers(query, [phrase]):
                    self.assertNotIn(phrase, answer)

    def test_variants(self):
        for query, term in GOOD:
            if " " in query:
                continue  # These two cases are intentionally partial live matches.
            phrase = sentence(term)
            for answer in self.answers(query, [phrase]):
                self.assertIn(phrase, answer)

    def test_numbers_signs_decimals_and_versions(self):
        for query, term in (("4 GB", "14 GB"), ("4 GB", "-4 GB"), ("4 GB", "−4 GB"),
                            ("4 GB", "0.4 GB"), ("4 GB", "4.1 GB"), ("4 GB", "1 004 GB"),
                            ("4 GB", "4 aplikacje wymagają 8 GB"), ("4 GB", "4 GB/s"),
                            ("4 GB", "±4 GB"),
                            ("Godot 4.2", "Godot 4.1"), ("Godot 4.2", "Godot 4.2.1")):
            phrase = sentence(term)
            for answer in self.answers(query, [phrase]):
                self.assertNotIn(phrase, answer)
        for answer in self.answers("4 GB", [sentence("4GB")]):
            self.assertIn(sentence("4GB"), answer)
        for query in ("4 GB", "Godot 4.2", "3,5 GB", "1 024 GB", "−8 stopni"):
            phrase = sentence(query)
            for answer in self.answers(query, [phrase]):
                self.assertIn(phrase, answer)

    def test_all_terms_and_explicit_partial_matches(self):
        partial = "Opis programu do tworzenia grafiki."
        exact = "Ten program zajmuje dużo pamięci RAM."
        other = "Pojemność karty RAM jest mniejsza."
        for answer in self.answers("program RAM", [partial, exact, other])[::2]:
            self.assertIn(exact, answer)
            self.assertNotIn(partial, answer)
        page, history, comparison = self.answers("program RAM", [partial, other])
        self.assertIn("częściowe dopasowania", page)
        self.assertIn(partial, history)
        self.assertIn(other, history)
        self.assertIn("Brak fragmentu zawierającego wszystkie hasła", comparison)
        for answer in self.answers("alfa beta gama delta omega palma rower miasto dziewiąty",
                                   ["alfa beta gama delta omega palma rower miasto"]):
            self.assertIn("najwyżej osiem", answer)

    def test_visible_history_hits_cover_terms_or_say_what_is_missing(self):
        # A greedy highest-scoring first match would miss omega or tau.
        rows = ["alfa beta gama delta", "alfa beta omega", "gama delta tau"]
        _, preview, _ = self.answers("alfa beta gama delta omega tau", rows)
        self.assertIn(rows[1], preview)
        self.assertIn(rows[2], preview)
        self.assertNotIn(rows[0], preview)
        _, preview, _ = self.answers("alfa beta gama", ["alfa", "beta", "gama"])
        self.assertIn("2/3 haseł", preview)



if __name__ == "__main__":
    unittest.main()
