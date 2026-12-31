"""Actual supported photo-only mode, not a mock text model. Synthetic QA.
Test application persistence semantics with a real non-text engine.
"""
import json, os, sys, tempfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(ROOT/'bob-python'))
from agent import Workspace,Memory
import gui
CASES=['Opowiedz krótką historyjkę o latarni na wybrzeżu.',
'Jakie są plusy i minusy tego pomysłu?', 'Doprecyzuj to, proszę.']
def run():
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{'HOME':td,'USERPROFILE':td}):
    root=Path(td)/'project'; root.mkdir(); (root/'marker.txt').write_text('synthetic untouched')
    db=Path(td)/'chat.db'; out=[]
    for q in CASES:
      memory=Memory(str(db)); state=gui.State(Workspace(root),memory,gui.PhotoOnlyModel(),network=False)
      error=None; response=None
      try:response=state.action('chat_send',{'text':q})
      except Exception as e:error={'type':type(e).__name__,'message':str(e)}
      after=state.chat.history(); contexts=state.chat.history(context_only=True)
      out.append({'query':q, 'exception':error,'answer':response.get('answer') if response else None,'history_roles':[r['role'] for r in after], 'context_count':len(contexts),'pending':len(state.proposals()),'input_preserved':(root/'marker.txt').read_text()=='synthetic untouched'})
      memory.db.close()
    return out
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
