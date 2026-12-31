PY=b'''def accepts(name: str, enabled: bool) -> bool:
    return enabled and name.strip().lower().startswith("bob")
'''
GD=b'''extends RefCounted
func accepts(name: String, enabled: bool) -> bool:
    return enabled and name.strip_edges().to_lower().begins_with("bob")
'''
CSV=b'''name;enabled;expected
tekst: Bob ;bool:true;bool:true
tekst:alice;bool:true;bool:false
tekst:Bobby;bool:false;bool:false
tekst:BOB;bool:true;bool:true
tekst:rob;bool:true;bool:true
'''
FILES={"check.py":PY,"check.gd":GD,"cases.csv":CSV}
TASK="Przetestuj teksty i warunki funkcji w pliku check.py z testami z pliku cases.csv"
TASK_GD=TASK.replace("check.py","check.gd")
BAD_TASK=TASK.replace("cases.csv","missing.csv")
