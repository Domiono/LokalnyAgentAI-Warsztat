import sys,pathlib,xml.etree.ElementTree as ET,copy
from saf_return075 import surface,dismiss,resumed_bob
P=pathlib.Path(sys.argv[1]);doc=(P/'inline074-product-first-failure.xml').read_bytes();bob=(P/'inline-saved.xml').read_bytes();assert surface(ET.fromstring(doc))=='save_picker' and surface(ET.fromstring(bob))=='bob_chat'
assert resumed_bob(b'  topResumedActivity=ActivityRecord{abc u0 pl.localagent.ai.bob/pl.localagent.ai.MainActivity t1}\n')
for bad in (b'',b'  mResumedActivity: ActivityRecord{abc u0 com.google.android.documentsui/.files.FilesActivity t1}',b'  topResumedActivity=ActivityRecord{abc u0 pl.localagent.ai.bob/pl.localagent.ai.Other t1}'):
 assert not resumed_bob(bad)
unknown=b'<hierarchy><node package="foreign.app" bounds="[1,2][3,4]"/></hierarchy>'
activity=b'  topResumedActivity=ActivityRecord{abc u0 pl.localagent.ai.bob/pl.localagent.ai.MainActivity t1}'
def attempt(frames,expect,actions,act=activity):
 seq=iter(frames);calls=[];trace=[]
 try:r=dismiss(lambda:next(seq),lambda:calls.append(1),lambda:act,lambda n,b,k:trace.append((n,k)),sleep=lambda t:None);assert expect and r==actions
 except AssertionError:assert not expect
 assert len(calls)==actions,(trace,calls,expect)
# Actual captured XML as replay fixtures; no real UI or new cancellation test.
attempt([doc,bob,bob],True,1);attempt([doc,doc,bob,bob],True,2);attempt([doc,doc,doc],False,2);attempt([doc,unknown],False,1);attempt([unknown],False,0);attempt([bob],False,0);attempt([doc,bob],False,1,b'bad');attempt([doc,bob,doc],False,1)
r=ET.fromstring(doc);next(n for n in r.iter('node') if n.get('text')=='Bob-model-3D.glb').set('text','other.glb');attempt([ET.tostring(r)],False,0)
print('PASS exact observed DocumentsUI/Bob XML classification and nine mocked navigation outcomes; no native retry')
