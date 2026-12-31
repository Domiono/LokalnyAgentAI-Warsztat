"""Cross-runtime synthetic portable lesson exchange, actual Python chat and local tools."""
from pathlib import Path
import tempfile
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_corrections_fixture066 import *
import portable_lessons066 as p
EXPORT="Wyeksportuj odczyty projektu do pliku BobOdczyty.json"
IMPORT="Zaimportuj odczyty projektu z pliku BobOdczyty.json"
def seed(folder,changed=False):
    for name,data in (("Dane.csv",CSV2 if changed else CSV),("Nowe.csv",CSV2),("Config.json",JSON)):
        (folder/name).write_bytes(data)
def python_export():
    with tempfile.TemporaryDirectory() as td,patch.object(Path,"home",return_value=Path(td)):
        folder=Path(td);seed(folder);memory=Memory(":memory:")
        try:
            state=State(Workspace(folder),memory,object())
            for q in (SAVE,SECOND_SAVE):assert "Zapamiętałem" in state.chat.send(q)["answer"]
            assert "Wyeksportowałem sprawdzone" in state.chat.send(EXPORT)["answer"]
            data=(folder/"BobOdczyty.json").read_bytes()
            assert sorted(map(tuple,p.decode(data)))==sorted(((PHRASE,TARGET),(SECOND,SECOND_TARGET)))
            return data
        finally:memory.db.close()
def python_import(data):
    with tempfile.TemporaryDirectory() as td,patch.object(Path,"home",return_value=Path(td)):
        folder=Path(td);seed(folder,True);(folder/"BobOdczyty.json").write_bytes(data);memory=Memory(":memory:")
        try:
            state=State(Workspace(folder),memory,object())
            assert "2 nowych, 0" in state.chat.send(IMPORT)["answer"]
            result=state.chat.send(PHRASE)["answer"];assert TARGET in result and "Suma:" not in result
            assert "Suma: 20" in state.chat.send(TARGET)["answer"]
        finally:memory.db.close()
