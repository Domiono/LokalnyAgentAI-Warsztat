"""Writing requests must never reach project operations. No actual model is used."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
import gui
import natural_chat


WRITING = [
    "Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach.",
    "Napisz opis lasu w pięciu słowach.",
    "Bob, czy możesz mi napisać jedno zdanie o lesie?",
    "Hej Bobie, mógłbyś napisać dla mnie trzy zdania o górach?",
    "Napisz po polsku dwa krótkie zdania o morzu.",
    "Napisz jedno zdanie.",
    "Napisz w pięciu słowach opis lasu.",
    "Napisz w jednym zdaniu opis rzeki.",
    "Napisz trzy albo cztery zdania o wiośnie.",
    "Napisz 5 zdań o psach.",
    "Napisz dwa lub trzy krótkie zdania.",
    "Napisz dokładnie pięć zdań.",
    "Ułóż mi krótką bajkę.",
    "Opowiedz mi na dobranoc bajkę o smoku.",
    "Stwórz prosty opis zdjęcia.",
    "Czy mogłabyś napisać mi grzeczną wiadomość do klienta?",
    "Pomóż mi napisać wiadomość o opóźnieniu.",
    "Napisz e-mail do klienta.",
    "Napisz SMS do znajomego.",
    "Napisz mi maila z podziękowaniem.",
    "Zredaguj odpowiedź na wiadomość.",
    "Napiszesz dla mnie opowiadanie?",
    "Napisz o lesie.",
    "Napisz mi coś o zmierzchu.",
    "Napisz wiersz o kodowaniu.",
    "Napisz artykuł jak sprawdzić składnię pliku app.py.",
    "Przygotuj profesjonalne ogłoszenie o szkoleniu.",
    "Wymyśl nowe życzenia na urodziny.",
    "Napisz list do kolegi.",
    "Zredaguj tekst: Nie będzie mnie w domu.",
    "Sparafrazuj ten tekst: Naprawdę warto.",
    "Streść poniższy tekst: Za górami...",
    "Przygotuj zwięzłe podsumowanie.",
    "Napisz formalną notatkę.",
    "Wymyśl dialog dwóch osób.",
    "Sformułuj krótkie zaproszenie.",
    "Opowiedz mi historię o wyspie.",
    "Napisz krótkie opowiadanie o grze 3D.",
    "NAPISZ   MI\nJEDNO   ZDANIE.",
    "Napisz tekst o projektowaniu aplikacji.",
]
OTHER = [
    "Napisz funkcję zwracającą tekst.",
    "Napisz funkcję w Pythonie, która zwraca jedno zdanie.",
    "Napisz krótki skrypt, który pokaże opis lasu.",
    "Napisz program do liczenia słów.",
    "Napisz do pliku.",
    "Napisz do pliku app.py funkcję dodawania.",
    "Napisz w pliku main.gd nową funkcję.",
    "Napisz tekst do pliku notes.txt.",
    "Napisz jedno krótkie zdanie do pliku wynik.txt.",
    "Napisz zdanie i zapisz jako a.txt.",
    "Napisz mail i wyślij go.",
    "Napisz artykuł i opublikuj go.",
    "Napisz wiersz kodu.",
    "Napisz trzy wiersze kodu w Pythonie.",
    "Napisz wiersz poleceń.",
    "Napisz wiersz 12 w pliku foo.py.",
    "Napisz listę funkcji projektu.",
    "Napisz mi kod.",
    "Napisz testy.",
    "Napisz opis.py",
    "Utwórz plik opis.md.",
    "Stwórz teksturę cegły.",
    "Stwórz portret.",
    "Stwórz model 3D.",
    "Sprawdź składnię pliku app.py.",
    "Zaprogramuj dialog w Pythonie.",
    "Popraw ten kod.",
    "Czy umiesz napisać skrypt?",
    "Nie napisz tego.",
    "Usuń wiersz w pliku.",
    "Zapisz tekst.",
    "Pokaż opis.",
    "Pamiętasz tamto zdanie?",
    "Zapisz rozmowę jako TXT.",
    "Przetłumacz skrypt na C++.",
    "Napisz do mnie kiedy skończysz.",
    "Napisz mail.py.",
    "Co robi ten kod?",
]
FOLLOW = [
    "A teraz w pięciu słowach.",
    "Tylko dwa zdania.",
    "Jeszcze krócej proszę.",
    "Napisz krócej.",
    "Zrób to prościej.",
    "Bardziej naturalnie.",
    "Napisz to inaczej.",
    "Bez wstępu.",
    "Napisz od nowa.",
    "Kontynuuj historię.",
    "Popraw to.",
    "Co było dalej?",
    "Skróć tekst.",
    "Rozwiń opis.",
    "Jeszcze jedna.",
    "Teraz w 5 słowach.",
]


class OnlyWriting:
    def __init__(self):
        self.calls = []

    def write_text(self, messages):
        self.calls.append(messages)
        return "Las cicho szumi o świcie."

    def complete(self, *args):
        raise AssertionError("Unexpected code/tool request")


class Writing(unittest.TestCase):
    def test_examples(self):
        for text in WRITING:
            self.assertTrue(natural_chat.writing(text), text)
        for text in OTHER:
            self.assertFalse(natural_chat.writing(text), text)
            self.assertFalse(natural_chat.writing_followup(text, {"kind":"writing"}), text)

    def test_followups_only_after_writing(self):
        for text in FOLLOW:
            self.assertTrue(natural_chat.writing_followup(text, {"kind":"writing"}), text)
            for anchor in (None, {}, {"kind":"web"}, {"kind":"patch"}, {"kind":"project_read"}):
                self.assertFalse(natural_chat.writing_followup(text, anchor), text)

    def test_full_chat_with_writing_only_model(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            memory = Memory(":memory:")
            self.addCleanup(memory.db.close)
            model = OnlyWriting()
            state = gui.State(Workspace(root), memory, model)
            with patch("public_web.read_url", side_effect=AssertionError("network")), \
                    patch("web_search.search", side_effect=AssertionError("search")), \
                    patch.object(state.w, "propose", side_effect=AssertionError("write")):
                for text in WRITING + FOLLOW:
                    with self.subTest(text=text):
                        before = len(model.calls)
                        result = state.chat.send(text)
                        self.assertEqual(len(model.calls), before+1)
                        self.assertEqual(result["answer"], "Las cicho szumi o świcie.")
                        self.assertEqual(state.chat.last_anchor(), {"kind":"writing"})
                        self.assertIn(text, model.calls[-1][-1]["content"])
                        self.assertFalse(state.w.pending)
