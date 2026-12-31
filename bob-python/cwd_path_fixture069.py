TARGET="loader.py";ASSET="settings.json"
FILES={TARGET:b'def read_settings():\r\n    with open("settings.json", "r", encoding="utf-8") as fp:\r\n        return fp.read()\r\n',ASSET:b'{"color":"blue"}\n',"other.py":b"def unchanged():\n    return 17\n"}
EXPECTED=FILES[TARGET].replace(b'def read_settings():',b'from pathlib import Path\r\ndef read_settings():').replace(b'open("settings.json"',b'open(Path(__file__).resolve().parent / "settings.json"')
ALT_TARGET="application/reader.py";ALT_ASSET="application/data/labels.txt"
ALT={ALT_TARGET:b'from pathlib import Path\n\nlabels = open("data/labels.txt", "rt", encoding="utf-8").read()\n',ALT_ASSET:b'Name\nValue\n'}
ALT_EXPECTED=ALT[ALT_TARGET].replace(b'open("data/labels.txt"',b'open(Path(__file__).resolve().parent / "data/labels.txt"')
GOAL="Program Python nie widzi pliku po uruchomieniu z innego katalogu, popraw to"
READ="Skrypt gubi plik danych po zmianie folderu, tylko sprawdź"
