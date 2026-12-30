import sqlite3
import unittest
from recall_draft059 import last


class Draft(unittest.TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE chat_messages(id INTEGER PRIMARY KEY,role,content,context_reset)")

    def add(self,text,role="user",context_reset=0):
        self.db.execute("INSERT INTO chat_messages VALUES(null,?,?,?)",(role,text,context_reset))

    def pair(self,text,reset=0):
        self.add(text)
        self.add("Gotowe.","assistant",reset)

    def test_exact_unicode_and_no_writes(self):
        for text in ["A 240?","Tekst 🐟\nDrugi wiersz!","Przelicz 540 l/h na l/min","🐟"*8000]:
            self.pair(text)
            n=self.db.total_changes
            self.assertEqual(last(self.db),text)
            self.assertEqual(n,self.db.total_changes)

    def test_no_fallback_across_reset_or_extra_row(self):
        self.assertIsNone(last(self.db))
        self.pair("Pierwsze")
        self.pair("Nowy temat",1)
        self.assertIsNone(last(self.db))
        self.pair("Drugie")
        self.add("Nowy stan","assistant")
        self.assertIsNone(last(self.db))
        self.add("Niedokończone")
        self.assertIsNone(last(self.db))

    def test_no_sensitive_or_malformed_copy(self):
        for text in [" ",None,5,"a\x00b","moje hasło do próby","zapisz token API","🐟"*8000+"x"]:
            self.pair(text)
            self.assertIsNone(last(self.db))
        self.add("Pytanie","user",1)
        self.add("Odpowiedź","assistant")
        self.assertIsNone(last(self.db))
