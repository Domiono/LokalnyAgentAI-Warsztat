"""Actual released 0.70 ChatAgent/State natural app goals; no model, no network/SDK invoked."""
import tempfile,sys,json,contextlib
from pathlib import Path
from heldout071 import CASES,UNSUPPORTED
from agent import Workspace,Memory
from gui import State
class NoModel:
 def is_ready(self):return False
 def complete(self,*arg):raise AssertionError('No model expected')
def main():
 with tempfile.TemporaryDirectory() as d:
  root=Path(d).resolve();project=root/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched')
  for i,q in enumerate([x[0] for x in CASES]+UNSUPPORTED):
   m=Memory(str(root/f'memory{i}.db'))
   try:
    s=State(Workspace(project),m,NoModel());r=s.chat.send(q);answer=r['answer'];anchor=s.chat.last_anchor()
    assert not s.chat.db.execute('SELECT count(*) FROM chat_media WHERE archive IS NOT NULL').fetchone()[0]
    assert (project/'original.txt').read_bytes()==b'untouched' and len(list(project.iterdir()))==1
    print(i+1,answer,anchor,flush=True)
   finally:m.db.close()
  print('PASS 6 actual released State natural app turns; no source archive and no project change',flush=True)
if __name__=='__main__':main()
