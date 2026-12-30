"""Checked image recipes using synthetic descriptions. No requests or model inference."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import Mock

from creative_intent import explicit_creative, local_only
from photo_chat059 import PRIVATE, PROMPT_HELP, SEED_HELP, UNAVAILABLE, checked, parse, plan


class TestPhotoChat(unittest.TestCase):
    def test_seed_and_local_instructions(self):
        for prefix, suffix, seed in (
                ("Lokalnie, ", ", ziarno 17.", 17),
                ("", " bez wysyłania do GitHuba, seed=0", 0),
                ("Offline ", ", ziarno: 2147483647", 2147483647),
                ("", " ziarno numer 123456789, tylko na telefonie", 123456789),
                ("", ", seed 009, nie udostępniaj.", 9),
                ("", " bez chmury", 42),
                ("", " prywatnie", 42)):
            text = prefix + "Zrób zdjęcie lasu" + suffix
            with self.subTest(text=text):
                self.assertEqual(explicit_creative(text), "image_real")
                self.assertTrue(local_only(text))
                recipe, corrected = parse(text)
                self.assertFalse(corrected)
                self.assertEqual(recipe, {"prompt": "Zrób zdjęcie lasu", "steps": 4,
                                          "seed": seed, "width": 512, "height": 512})
        self.assertIn("ziarno kawy", parse("Zrób zdjęcie przedstawiające ziarno kawy")[0]["prompt"])
        self.assertEqual(parse("Zrób zdjęcie chmury")[0]["seed"], 42)
        self.assertTrue(parse("Zrób zdjęcie błąd kobiety, ziarno 0")[1])

    def test_refusal_precedes_any_external_action(self):
        for text, expected in (
                ("Zrób zdjęcie lasu, ziarno -5", SEED_HELP),
                ("Zrób zdjęcie lasu, ziarno", SEED_HELP),
                ("Zrób zdjęcie lasu, ziarno 2147483648", SEED_HELP),
                ("Zrób zdjęcie lasu, seed 7.3", SEED_HELP),
                ("Zrób zdjęcie lasu, seed 1, ziarno 2", SEED_HELP),
                ("Zrób zdjęcie lasu, ziarno 3, z lotu ptaka", SEED_HELP),
                ("Zrób zdjęcie " + "x"*1000, PROMPT_HELP),
                ("Zrób zdjęcie " + "🌿"*500, PROMPT_HELP),
                ("Zrób zdjęcie wizytówki test@example.invalid", PRIVATE),
                ("Zrób zdjęcie notatki z numerem +48 000 000 000", PRIVATE),
                ("Zrób zdjęcie kartki z hasłem, token test", PRIVATE),
                ("Zrób zdjęcie lokalnie bez SD-Turbo", UNAVAILABLE),
                ("Zrób zdjęcie offline Z-Image", UNAVAILABLE)):
            with self.subTest(reason=expected):
                chat = Mock()
                plan(chat, text, "image_real")
                chat.result.assert_called_once_with(expected)
                chat.stage.assert_not_called()
                chat.ensure_remote_available.assert_not_called()
                chat.s.photos.prepare.assert_not_called()

    def test_saved_local_copy_and_remote_staging(self):
        chat = Mock()
        text = "Zrób zdjęcie skrzyni bez internetu, ziarno 12"
        plan(chat, text, "image_real")
        chat.stage.assert_not_called()
        chat.ensure_remote_available.assert_not_called()
        chat.s.photos.prepare.assert_not_called()
        anchor = json.loads(json.dumps(chat.result.call_args.kwargs["anchor"]))
        recipe = checked(anchor)
        self.assertEqual(recipe["seed"], 12)
        self.assertEqual(recipe["prompt"], "Zrób zdjęcie skrzyni")
        for diff in ({"height": 512.0}, {"width": 1}, {"seed": True}, {"other": "field"},
                     {"prompt": "test@example.invalid"}, {"prompt": 5}, {"steps": 8}):
            self.assertIsNone(checked(dict(anchor, recipe=dict(recipe, **diff))))
        plan(chat, "Zrób zdjęcie skrzyni, ziarno 12", "image_real")
        chat.ensure_remote_available.assert_called_once_with()
        chat.s.photos.prepare.assert_called_once_with("Zrób zdjęcie skrzyni", 4, 12)
        chat.stage.assert_called_once_with("image_real", recipe, "Ziarno 12. ")

    def test_profile_compatibility_when_checked_out(self):
        script = Path(__file__).resolve().parents[2] / "creative" / "run_photo_real.py"
        if not script.is_file():
            self.skipTest("Remote profile is part of the full checkout")
        request = runpy.run_path(str(script))["request"]
        with tempfile.TemporaryDirectory() as work:
            photo = Path(work) / "photo.json"
            recipe, _ = parse("Wygeneruj zdjęcie lasu, ziarno 2147483647")
            photo.write_text(json.dumps(recipe, ensure_ascii=False), encoding="utf-8")
            profile = request(photo)
            self.assertEqual(profile["steps"], 8)
            for key in ("seed", "prompt", "width", "height"):
                self.assertEqual(profile[key], recipe[key])

    def test_import_only_checked_project_json(self):
        from photo_chat059 import import_path, load, INVALID, IMPORT_HELP
        self.assertEqual(import_path("Wczytaj opis zdjęcia z pliku „Zdjęcia/Makro 1.json”"),
                         "Zdjęcia/Makro 1.json")
        self.assertIsNone(import_path("Wczytaj receptę 3D z pliku recipe.json"))
        with tempfile.TemporaryDirectory() as work:
            chat = Mock()
            root = Path(work)
            chat.s.w.root = root
            file = root / "photo.json"
            recipe, _ = parse("Wygeneruj lokalnie zdjęcie lasu, seed=17")
            raw = json.dumps(recipe, ensure_ascii=False).encode("utf-8")
            file.write_bytes(b"\xef\xbb\xbf" + raw)
            load(chat, file.name)
            anchor = chat.result.call_args.kwargs["anchor"]
            file.unlink()
            self.assertEqual(checked(anchor), recipe)
            for invalid in (b"", b"\xff", b" "*8192 + raw, raw+b"true", b'{"seed":7,'+raw[1:],
                            b'{"command":"unused",'+raw[1:], raw.replace(b'"seed": 17', b'"seed": 17.0'),
                            raw.replace(b'"width": 512', b'"width": 513'),
                            json.dumps(dict(recipe, prompt="test@example.invalid")).encode()):
                file.write_bytes(invalid)
                load(chat, file.name)
                chat.result.assert_called_with(INVALID)
            load(chat, "../photo.json")
            chat.result.assert_called_with(IMPORT_HELP)
            chat.stage.assert_not_called()
            chat.s.photos.prepare.assert_not_called()
