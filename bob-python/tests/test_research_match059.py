"""Deliberately misleading names, known inflections and ranking regressions."""
import unittest
import research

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


if __name__ == "__main__":
    unittest.main()
