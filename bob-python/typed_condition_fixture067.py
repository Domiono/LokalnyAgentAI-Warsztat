from typed_function_fixture067 import PY,GD
PY=PY.replace(b"enabled and",b"enabled or")
GD=GD.replace(b"enabled and",b"enabled or")
CSV=b'''name;enabled;expected
tekst: Bob ;bool:true;bool:true
tekst:alice;bool:true;bool:false
tekst:Bobby;bool:false;bool:false
tekst:rob;bool:false;bool:false
'''
FILES={"check.py":PY,"check.gd":GD,"cases.csv":CSV}
TASK="Napraw warunki funkcji w pliku check.py z testami z pliku cases.csv"
TASK_GD=TASK.replace("check.py","check.gd")
EXPECTED=PY.replace(b"enabled or",b"enabled and")
EXPECTED_GD=GD.replace(b"enabled or",b"enabled and")
