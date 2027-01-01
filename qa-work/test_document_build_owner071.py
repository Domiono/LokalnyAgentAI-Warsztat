"""Synthetic scoped compiler preflight and late-result test; no user code execution."""
import os,tempfile,pathlib,copy
from unittest.mock import patch
import gui
from agent import Workspace,Memory
import program_pilot070 as p
import document_graph070,document_program070,docx_program069,flow_program070
from document_form071 import manual
import json
from pathlib import Path
class NoModel:
 def complete(self,*arg):raise AssertionError('no model')
with tempfile.TemporaryDirectory() as d:
 root=pathlib.Path(d);project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'untouched');mem=Memory(str(root/'memory.db'));st=gui.State(Workspace(project),mem,NoModel());pilot=p.ProgramPilot070(st,os.urandom(32),enabled=True)
 goal=manual(json.loads((Path(__file__).parent/'document-host-form071.json').read_text(encoding='utf-8')))
 a=pilot.prepare('Wybierz braki w notatkach, pokaż zapasy',goal,explicit_event=True);r=pilot.select(a['token'],copy.deepcopy(goal),explicit_selection=True);k=pilot.keep(r['token'],r['source_sha'],explicit_keep=True)
 def must_hold(f):
  try:f()
  except p.Hold:return
  raise AssertionError('expected stale hold')
 with patch.object(flow_program070,'toolchain_status',side_effect=AssertionError('wrong provider')),patch.object(docx_program069,'toolchain_status',return_value=False),patch.object(document_program070,'build_archive',side_effect=AssertionError('no compiler')):
  assert pilot.build_saved(k['id'],explicit_build=True)['status']=='source_ready'
 def stale():st.chat.add('user','Nowy cel przed kompilacją');return True
 with patch.object(docx_program069,'toolchain_status',side_effect=stale),patch.object(document_program070,'build_archive',side_effect=AssertionError('stale must not compile')):
  must_hold(lambda:pilot.build_saved(k['id'],explicit_build=True))
 # Simulate a verified compiler result only to exercise stale owner rejection.
 # No APK bytes generated, run or treated as a completed result.
 def late(source):st.chat.add('user','Inny cel w trakcie kompilacji');return b'synthetic-completion'
 with patch.object(docx_program069,'toolchain_status',return_value=True),patch.object(document_program070,'build_archive',side_effect=late),patch('program_backend071.verified_apk',return_value=b'synthetic-test-proof'):
  must_hold(lambda:pilot.build_saved(k['id'],explicit_build=True))
 assert (project/'keep.txt').read_bytes()==b'untouched';mem.db.close()
print('PASS exact document provider preflight, stale before compile and late owner rejected; no project writes or execution')
