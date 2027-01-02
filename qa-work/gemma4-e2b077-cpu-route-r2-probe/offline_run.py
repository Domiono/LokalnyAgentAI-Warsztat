"""Run unchanged frozen benchmark only inside verified offline nonroot namespace."""
import os,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from provision import isolated
isolated(sys.argv[1],int(sys.argv[2]))
runner=root/'gemma4-runner-HOLD/run077.py'
# No model execution on import failure; no retry or cap change.
subprocess.run([sys.executable,'-I',str(runner),'--check-import'],check=True)
raise SystemExit(subprocess.run([sys.executable,'-I',str(runner),'--approved-once']).returncode)
