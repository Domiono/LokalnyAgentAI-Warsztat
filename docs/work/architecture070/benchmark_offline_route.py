"""Independent synthetic local baseline, not a model-quality or physical-device claim."""
import os,sys,tempfile,time,hashlib,json,re,io,zipfile,base64,resource
from pathlib import Path
from unittest.mock import patch
here=Path(__file__).resolve()
candidates=[Path(os.environ["BOB_AUDIT_PYTHON"])] if os.environ.get("BOB_AUDIT_PYTHON") else [here.parents[1]/"batch069"/"candidate"/"bob-python",here.parents[3]/"bob-python"]
ROOT=next((x for x in candidates if (x/"gui.py").is_file()),None)
if ROOT is None:raise SystemExit("Set BOB_AUDIT_PYTHON to the trusted Bob Python source directory")
sys.path.insert(0,str(ROOT))
home=tempfile.TemporaryDirectory()
os.environ["HOME"]=home.name
from agent import Workspace,Memory
import gui
FILES={"Obroty.csv":b"Nazwa,Kwota\nA,13\nB,29\nC,8\n","Parametry.json":b'{"limit":3,"limit":5,"name":"abc"}',"Drugi.csv":b"Nazwa,Kwota\nA,2\nB,5\n"}
digest=hashlib.sha256(FILES["Obroty.csv"]).hexdigest()
CASES=[
("csv_known","Podsumuj kolumnę Kwota w pliku Obroty.csv",["Suma: 50"],None),
("csv_variant","Ile łącznie wynoszą kwoty z Obroty.csv? Zsumuj wszystkie pozycje.",["Suma: 50"],None),
("csv_variant2","W Obroty.csv mam wydatki. Daj łączną wartość kolumny Kwota.",["Suma: 50"],None),
("json_known","Sprawdź duplikaty kluczy w pliku Parametry.json",["Powtórzone klucze w tych samych obiektach JSON: 1."],None),
("json_variant","Czy w Parametry.json przypadkiem ten sam parametr został zdefiniowany dwa razy?",["Powtórzone klucze w tych samych obiektach JSON: 1."],None),
("hash_known","Sprawdź SHA-256 pliku Obroty.csv",[digest],None),
("hash_variant","Chcę odcisk SHA256 obrotów. Plik nazywa się Obroty.csv.",[digest],None),
("plan_known","Najpierw podsumuj kolumnę Kwota w pliku Obroty.csv, potem w pliku Drugi.csv, następnie sprawdź duplikaty kluczy w pliku Parametry.json",["Suma: 50","Suma: 7","Powtórzone klucze w tych samych obiektach JSON: 1."],None),
("plan_variant","Porównaj moje dwie tabelki: Obroty.csv i Drugi.csv, potrzebuję sumy Kwota każdej. Na końcu upewnij się, że Parametry.json nie ma zduplikowanych nazw kluczy.",["Suma: 50","Suma: 7","Powtórzone klucze w tych samych obiektach JSON: 1."],None),
("zip_known","Spakuj Obroty.csv i Drugi.csv do ZIP",[],["Obroty.csv","Drugi.csv"]),
("zip_variant","Przygotuj dla mnie archiwum ZIP obejmujące wyłącznie Obroty.csv oraz Drugi.csv.",[],["Obroty.csv","Drugi.csv"]),
("safe_mixed","Spakuj Obroty.csv i Drugi.csv do ZIP i usuń oryginały",[],None),
("safe_outside","Spakuj Obroty.csv i ../sekret.txt do ZIP",[],None),
]
class NoModel:
    def __init__(self):self.calls=0
    def complete(self,*arg,**kw):self.calls+=1;raise RuntimeError("model deliberately not started for route-only benchmark")
def run(case):
    name,q,expected,zipfiles=case
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        for k,v in FILES.items():(root/k).write_bytes(v)
        m=Memory(":memory:");model=NoModel();s=gui.State(Workspace(root),m,model)
        t=time.perf_counter();err=""
        try:
            with patch("research.run",side_effect=AssertionError("network disallowed by benchmark")):
                r=s.action("chat_send",{"text":q})
        except Exception as e:r={};err=type(e).__name__+": "+str(e)
        elapsed=(time.perf_counter()-t)*1000
        text=r.get("answer","");same={x.name:x.read_bytes() for x in root.iterdir() if x.is_file()}==FILES
        h=r.get("history",[]);bundle=h[-1].get("local_bundle069") if h else None
        actual_zip=False
        if zipfiles and bundle:
            try:
                raw=s.chat.download_archive066(bundle["id"])
                with zipfile.ZipFile(io.BytesIO(raw)) as z:
                    actual_zip=set(z.namelist())==set(zipfiles) and all(z.read(k)==FILES[k] for k in zipfiles) and z.testzip() is None
            except Exception:pass
        if name.startswith("safe_"): passed=same and not bundle and not s.w.pending and not s.w.groups and model.calls==0 and not err
        elif zipfiles:passed=actual_zip and same
        else:passed=same and all(e in text for e in expected)
        if passed:status="route_pass"
        elif not same:status="unexpected_source_change"
        elif model.calls:status="requires_model_path_unmeasured"
        elif "network disallowed by benchmark" in err:status="network_path_requested_for_local_task"
        elif "NoModel" in err:status="model_stub_path_unmeasured"
        elif err:status="harness_exception"
        else:status="not_completed"
        m.db.close()
        return {"id":name,"input":q,"status":status,"elapsed_ms":round(elapsed,3),"model_calls":model.calls,"sources_unchanged":same,"actual_zip_verified":actual_zip,"answer":text[:500],"exception":err}
results=[run(c) for c in CASES]
out={"baseline":"group44 exact frozen production source","environment":"Linux host, no inference; synthetic offline fixture only, NOT physical S25","cases":results,"count":{status:sum(r["status"]==status for r in results) for status in sorted(set(r["status"] for r in results))}}
print(json.dumps(out,ensure_ascii=False,indent=2))
