"""Language, explicit dimensions and engine routing, with no network or new model."""
import unittest

from creative_intent import explicit_creative
from template_preset import parse, size_note, needs_size_help


class TestCreativeControls059(unittest.TestCase):
    def test_exact_dimensions(self):
        for command in ("Zrób model 3D stołu 120x70x75 cm",
                        "Zrób lokalnie realistyczny render stołu w Blenderze 120x70x75 cm",
                        "Wygeneruj fotorealistyczną wizualizację stołu w Blenderze 120x70x75 cm",
                        "Bez dostępu do internetu, zrób studyjny render stołu w Blenderze 120x70x75 cm",
                        "Nie używaj GitHuba i wymodeluj stół 120x70x75cm",
                        "Zrób model 3D stołu, 120x70x75cm, nie wysyłaj na GitHub",
                        "Wymodeluj stół o wymiarach 1,2 × 0,7 × 0,75 m!",
                        "Zrób stół w Blenderze 1200X700X750mm",
                        "Wygeneruj stół do Blendera, wymiary: 120 x 70 x 75 cm."):
            with self.subTest(command=command):
                recipe = parse(command)
                self.assertEqual(recipe["name"], "table")
                top = recipe["parts"][0]
                self.assertEqual(top["size"][:2], [1.2, .7])
                self.assertAlmostEqual(top["position"][2] + top["size"][2] / 2, .75)
                self.assertIn("szerokość × głębokość × wysokość", size_note(command))
        self.assertIn("standardowych", size_note("Wymodeluj ławkę"))

    def test_non_destructive_rejection(self):
        for suffix in ("120x70 cm", "120x70x75", "120cm x 70cm x 75cm", "1x0x1m",
                       "11x54x76 cm", "12,001 x 1 x 1 m", "10x6x5m", "100x70x810cm",
                       "0.12x0.12x0.149m", "1x2x3m i 2x3x4m", "1x2x3m, wyślij"):
            command = "Zrób model 3D stołu " + suffix
            self.assertIsNone(parse(command), command)
            self.assertTrue(needs_size_help(command), command)

    def test_engine_priority(self):
        for text, tool in (
            ("Zrób realistyczny render szafki w Blenderze", "model3d"),
            ("Zrób zdjęcie renderu w Blenderze", "image_real"),
            ("Zrób realistyczny render domu", "image_real"),
            ("Zrób skrypt do renderu w Blenderze", None),
            ("Zrób realistyczne zdjęcie lasu w SD Turbo", "image"),
            ("Zrób szybkie zdjęcie lasu w Z Image Turbo", "image_real"),
            ("Zrób portret bez Z-Image", "image"),
            ("Zrób zdjęcie parku, nie korzystaj z SD-Turbo", "image_real"),
            ("Zrób zdjęcie parku, użyj SD-Turbo zamiast Z-Image", "image"),
            ("Użyj SD Turbo i zrób zdjęcie lasu", "image"),
            ("Nie używaj Z-Image, zrób zdjęcie parku", "image"),
            ("Zrób zdjęcie szybkiego auta", "image_real"),
            ("Wygeneruj realistyczną wizualizację domu", "image_real"),
            ("Zrób szybkie zdjęcie domu", "image"),
            ("Zrób zdjęcie parku, w trybie szybkim", "image"),
            ("Zrób szybkie zdjęcie domu bez SD-Turbo", "image_real"),
            ("Wygeneruj zdjęcie kamienia SD-Turbo", "image"),
            ("Zrób zdjęcie modelu 3D w Blenderze", "image_real"),
            ("Zrób teksturę do Blendera", "material"),
            ("Wymodeluj drewnianą ławkę", "model3d"),
            ("Zrób skrypt w Blenderze", None),
            ("Zrób wizualizację danych", None),
            ("Czy umiesz robić zdjęcia?", None),
            ("Zrób skrypt do generowania zdjęć", None),
        ):
            self.assertEqual(explicit_creative(text), tool, text)
