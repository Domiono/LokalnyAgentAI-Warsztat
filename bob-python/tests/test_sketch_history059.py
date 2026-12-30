"""Non-destructive local undo, redo and summaries respect the active recipe and chat reset."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from local_blender059 import current, plan, revision
from material_chat059 import Invalid
from sketch_edit059 import difference, edit, revise, specification
from sketch_history059 import request, handle, EMPTY, INVALID, MISSING, NO_REDO
from sketch_preview059 import latest, preview
from template_preset import parse
from test_photo_reopen054 import NoModel


class TestSketchHistory(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(state.m.db.close)
        state.creative.root = self.root / "jobs"
        self.chat = state.chat

    def begin(self):
        plan(self.chat, parse("Wymodeluj drewnianą szafkę 80x40x85 cm"), "Szafka")
        return latest(self.chat.db)

    def test_commands_and_differences(self):
        self.assertEqual(request(" Cofnij ostatnią zmianę szkicu 3D."), "undo")
        self.assertEqual(request("Przywróć poprzednią wersję szkicu 3D"), "undo")
        self.assertEqual(request("Ponów  zmianę szkicu 3D!"), "redo")
        self.assertEqual(request("Przywróć cofniętą zmianę szkicu 3D"), "redo")
        self.assertEqual(request("Porównaj szkic 3D z poprzednią wersją"), "diff")
        self.assertEqual(request("Co się zmieniło w szkicu 3D?"), "diff")
        for text in ("Cofnij", "Cofnij ostatnią zmianę w aplikacji", "Porównaj zdjęcia",
                     "Przywróć poprzednią wersję pliku", "Nie cofaj zmiany szkicu 3D"):
            self.assertIsNone(request(text))
        old = parse("Wymodeluj drewnianą ławkę 80x40x85 cm")
        spec = specification(old)
        for key, value, expected in (("szerokosc", "92,5 cm", "Szerokość zmieniła się z 80 cm na 92,5 cm."),
                                     ("glebokosc", "0,6 m", "Głębokość zmieniła się z 40 cm na 60 cm."),
                                     ("wysokosc", "962 mm", "Wysokość zmieniła się z 85 cm na 96,2 cm."),
                                     ("wymiary", "120x55x97 cm", "Wymiary zmieniły się z 80 × 40 × 85 cm na 120 × 55 × 97 cm."),
                                     ("material", "metal", "Poprzedni materiał to drewno, obecny to metal."),
                                     ("kolor", "#82818b", "obecny to #82818B.")):
            new, _ = revise(old, (key, value))
            self.assertIn(expected, difference(spec, specification(new)))
        for invalid in (spec, dict(spec, kind="table"), dict(spec, width=1.3, surface="metal"),
                        dict(spec, surface="metal", secondary_color=[0, 0, 1])):
            with self.assertRaises(Invalid):
                difference(spec, invalid)

    def test_undo_twice_and_redo_across_preview(self):
        chat = self.chat
        self.assertEqual(handle(chat, "undo")["answer"], EMPTY)
        original = self.begin()
        self.assertEqual(handle(chat, "undo")["answer"], MISSING)
        with patch.object(chat.s.creative, "render") as engine, patch.object(chat, "stage") as remote:
            edit(chat, ("szerokosc", "925 mm"))
            first = latest(chat.db)
            self.assertEqual(first["previous_sketch"], revision(original))
            self.assertIn("80 cm na 92,5 cm", handle(chat, "diff")["answer"])
            edit(chat, ("material", "metal"))
            second = latest(chat.db)
            self.assertEqual(second["previous_sketch"], revision(first))
            self.assertIn("Cofnąłem", handle(chat, "undo")["answer"])
            self.assertEqual(latest(chat.db)["job"], first["job"])
            self.assertIn("Cofnąłem", handle(chat, "undo")["answer"])
            self.assertEqual(latest(chat.db)["job"], original["job"])
            preview(chat, "back")
            self.assertEqual(latest(chat.db)["next_sketch"], revision(first))
            self.assertIn("Ponowiłem", handle(chat, "redo")["answer"])
            self.assertEqual(latest(chat.db)["job"], first["job"])
            self.assertIn("Ponowiłem", handle(chat, "redo")["answer"])
            self.assertEqual(latest(chat.db), second)
            self.assertEqual(handle(chat, "redo")["answer"], NO_REDO)
            self.assertEqual(len(list((self.root / "jobs").glob("*/recipe.json"))), 3)
            self.assertEqual(chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0], 4)
            self.assertEqual(chat.db.execute("SELECT COUNT(*) FROM chat_media_refs").fetchone()[0], 3)
            self.assertEqual(chat.db.execute("SELECT COUNT(archive) FROM chat_media").fetchone()[0], 0)
            engine.assert_not_called()
            remote.assert_not_called()

    def test_identical_contents_and_new_branch(self):
        chat = self.chat
        a = self.begin()
        edit(chat, ("material", "metal"))
        b = latest(chat.db)
        edit(chat, ("material", "drewno"))
        back = latest(chat.db)
        self.assertEqual(a["digest"], back["digest"])
        self.assertNotEqual(revision(a), revision(back))
        self.assertIn("Cofnąłem", handle(chat, "undo")["answer"])
        self.assertEqual(revision(latest(chat.db)), revision(b))
        edit(chat, ("kolor", "#333322"))
        self.assertEqual(handle(chat, "redo")["answer"], NO_REDO)
        self.assertIn("obecny to #333322", handle(chat, "diff")["answer"])
        unrelated = self.begin()
        self.assertEqual(handle(chat, "undo")["answer"], MISSING)
        self.assertEqual(handle(chat, "redo")["answer"], NO_REDO)
        self.assertEqual(latest(chat.db), unrelated)

    def test_missing_modified_and_expired_data(self):
        chat = self.chat
        a = self.begin()
        edit(chat, ("material", "metal"))
        b = latest(chat.db)
        prior = chat.s.creative._job(a["job"]) / "recipe.json"
        prior.write_text("{}", encoding="utf-8")
        self.assertEqual(handle(chat, "undo")["answer"], INVALID)
        self.assertEqual(latest(chat.db), b)
        chat.db.execute("DELETE FROM chat_anchors WHERE message_id=1")
        self.assertEqual(handle(chat, "undo")["answer"], MISSING)
        chat.result("Nieprawidłowe dane", anchor=dict(b, previous_sketch=123))
        self.assertEqual(handle(chat, "undo")["answer"], INVALID)
        chat.result("Nieprawidłowe dane", anchor=dict(b, next_sketch=[]))
        self.assertEqual(handle(chat, "redo")["answer"], INVALID)
        chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(handle(chat, "undo")["answer"], EMPTY)

    def test_finished_job_is_restored_as_a_draft(self):
        chat = self.chat
        original = self.begin()
        edit(chat, ("material", "metal"))
        folder = chat.s.creative._job(original["job"]) / "output"
        folder.mkdir()
        (folder / "receipt.json").write_text(json.dumps({"recipe": original["digest"]}), encoding="utf-8")
        self.assertTrue(current(chat, original)["recover"])
        self.assertIn("Cofnąłem", handle(chat, "undo")["answer"])
        fresh = latest(chat.db)
        self.assertNotEqual(fresh["job"], original["job"])
        self.assertEqual(revision(fresh), revision(original))
        self.assertNotIn("recover", current(chat, fresh))
        self.assertTrue(current(chat, original)["recover"])
        self.assertEqual(chat.db.execute("SELECT COUNT(archive) FROM chat_media").fetchone()[0], 0)
