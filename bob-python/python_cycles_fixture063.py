FILES={"Start.py":b"import A\nimport C\nimport json\nif False:\n    import Orphan\n","A.py":b"# A\nimport B\n","B.py":b"import A\n","C.py":b"import C\n","Orphan.py":b"import Orphan\n","Clean.py":b"import json\n"}
Q="Sprawdz cykliczne importy Python od pliku Start.py"
CLEAN="Sprawdz cykliczne importy Python od pliku Clean.py"
EXPECTED="odczytane pliki 4; cykliczne grupy 2"
