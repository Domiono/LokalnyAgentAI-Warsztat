"""QA only: prove explicit DocumentsUI cancellation returned to the exact Bob chat.
No SAVE tap, force-stop, alternate activity launch or permission bypass.
"""
import re,xml.etree.ElementTree as ET,hashlib,time,json
BOB='pl.localagent.ai.bob';DOC='com.google.android.documentsui'
def visible(n):
 b=list(map(int,re.findall(r'\d+',n.get('bounds',''))));return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def surface(root):
 ns=[n for n in root.iter('node') if visible(n)];packages={n.get('package') for n in ns};p=[n for n in ns if n.get('package')==DOC];b=[n for n in ns if n.get('package')==BOB]
 if packages=={DOC} and len([n for n in p if n.get('class')=='android.widget.EditText' and n.get('text')=='Bob-model-3D.glb'])==1 and len([n for n in p if n.get('class')=='android.widget.Button' and n.get('text','').upper() in ('SAVE','ZAPISZ') and n.get('enabled')=='true'])==1:return 'save_picker'
 if packages=={BOB} and len([n for n in b if n.get('class')=='android.widget.EditText' and n.get('text')=='Napisz wiadomość'])==1 and len([n for n in b if n.get('class')=='android.widget.ScrollView'])==1:return 'bob_chat'
 return 'unknown'
def resumed_bob(raw):
 if not isinstance(raw,bytes) or not 1<=len(raw)<=1024*1024:return False
 try:s=raw.decode('utf-8','strict')
 except UnicodeError:return False
 hits=re.findall(r'^\s*(?:topResumedActivity|mResumedActivity)\s*[:=]\s*ActivityRecord\{[^\r\n]*?\bu\d+\s+([^\s}]+)',s,re.M)
 return bool(hits) and set(hits)=={BOB+'/pl.localagent.ai.MainActivity'}
def dismiss(snap_bytes,back,activity,record,*,sleep=time.sleep):
 # Exactly recognized picker before each of at most two BACK actions. If UI
 # returns to Bob, never BACK again. On unexpected state HOLD without input.
 def read(label):
  raw=snap_bytes();root=ET.fromstring(raw);kind=surface(root);record(label,raw,kind);return kind
 assert read('before')=='save_picker','expected exact save picker before cancellation'
 for i in range(1,3):
  back();sleep(1.0);kind=read('after-back-'+str(i))
  if kind=='bob_chat':
   assert resumed_bob(activity()),'UI looks like Bob but resumed MainActivity not proven';sleep(.5)
   assert read('returned')=='bob_chat' and resumed_bob(activity()),'Bob activity not stable';return i
  assert kind=='save_picker','unknown cancellation state; no more input'
 raise AssertionError('save chooser still open after two bounded BACK actions')
