from godot_startup_fixture062 import FILES as GODOT
FILES=dict(GODOT)
FILES.update({"Entry.py":b"import math\nimport requests\n","requirements.txt":b"requests==2.32.3\n","Old.log":b"OutOfMemoryError\n","New.log":b"SIGSEGV\n"})
Q=[
 ("Bob, czy mozesz sprawdzic projekt Godot przed uruchomieniem?","Brakujące jawne ścieżki: 2"),
 ("Czy moglbys sprawdzic czego brakuje do uruchomienia Entry.py?","Deklarowane: requests"),
 ("Prosze porownaj awarie w logach Old.log i New.log","Pamięć (OOM)"),
]
