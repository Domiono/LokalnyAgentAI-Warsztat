"""Disposable visible QA Activity only: actual explicit typed specs, no natural parser."""
import os,re,time,json,hashlib,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_SPATIAL075_REVIEWED_QA')=='1' and adb('get-serialno').strip()==b'emulator-5554'
PKG='pl.localagent.ai.bob';DOC='com.google.android.documentsui';ACT=PKG+'/pl.localagent.ai.SpatialQaActivity075';MAIN=PKG+'/pl.localagent.ai.MainActivity';GOLD='44b47f75420dc1add0f00c7cf74b4d2b2bcb651a6f11c395726cedb92a96066b'
def sha(b):return hashlib.sha256(b).hexdigest()
def visible(n):
 b=list(map(int,re.findall(r'\d+',n.get('bounds',''))));return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def find(root,label,kind=None,package=PKG,contains=False):
 hits=[n for n in root.iter('node') if n.get('package')==package and visible(n) and (kind is None or n.get('class')==kind) and any(label in x if contains else label.casefold()==x.casefold() for x in [n.get('text',''),n.get('content-desc','')])];return hits[0] if len(hits)==1 else None
def snap():return ET.fromstring(dump())
def locate(label,kind=None,package=PKG,contains=False):
 for direction in (1,-1):
  for _ in range(10):
   r=snap();q=find(r,label,kind,package,contains)
   if q is not None:return q
   rows=[n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and visible(n)]
   if len(rows)!=1:break
   x,y,z,w=map(int,re.findall(r'\d+',rows[0].get('bounds','')));a=y+(w-y)//4;b=w-(w-y)//4;adb('shell','input','swipe',str((x+z)//2),str(b if direction==1 else a),str((x+z)//2),str(a if direction==1 else b),'350');time.sleep(.4)
 return wait_for(lambda r:find(r,label,kind,package,contains),timeout=15)
def click(q):tap(locate(q,'android.widget.Button'));time.sleep(.4)
def proof():
 b=adb('exec-out','run-as',PKG,'cat','no_backup/spatial075.json');assert 0<len(b)<=128000;v=json.loads(b);assert type(v)==list and all(type(x)==dict for x in v) and not any(x['kind']=='failure' for x in v);return v
def event(label,count=1):
 until=time.monotonic()+30
 while time.monotonic()<until:
  rows=proof();x=[r for r in rows if r['kind']==label]
  if len(x)==count:return x[-1]
  assert len(x)<=count;time.sleep(.4)
 raise AssertionError('missing actual event '+label)
def saved():return sorted(p for p in adb('shell','find','/sdcard/Documents','/sdcard/Download','-name','Bob-spatial075-qa.glb').decode().splitlines() if p)
def read_saved():
 a=saved();assert len(a)==1;raw=adb('exec-out','cat',a[0]);assert sha(raw)==GOLD and raw[:4]==b'glTF';return raw
def source_pref():
 # Exact clean synthetic app preferences only; never inject or write.
 p=subprocess.run(['adb','exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'],capture_output=True,timeout=40)
 if p.returncode:
  t=subprocess.run(['adb','shell','run-as',PKG,'test','-e','shared_prefs/private_agent.xml'],capture_output=True,timeout=40);assert t.returncode==1 and not t.stdout and not t.stderr;return None
 r=ET.fromstring(p.stdout);assert r.tag=='map';x=r.find("boolean[@name='local_geometry_pilot_opt_in070']");assert x is None or x.get('value')=='false';assert json.loads(r.findtext("string[@name='chat_history']",'[]'))==[];return p.stdout

def picker():
 return wait_for(lambda r:find(r,'Bob-model-3D.glb','android.widget.EditText',DOC),timeout=25)
def save():
 click('Zapisz GLB QA…');f=picker();tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text','Bob-spatial075-qa.glb');wait_for(lambda r:find(r,'Bob-spatial075-qa.glb','android.widget.EditText',DOC),timeout=15)
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==DOC and n.get('class')=='android.widget.Button' and n.get('text','').upper() in ('SAVE','ZAPISZ') and n.get('enabled')=='true' and visible(n)),None),timeout=20));locate('QA zapisano GLB i sprawdzono dokładne bajty');capture('spatial-saved');row=event('actual_saf_saved');assert row['sha']==GOLD and row['duplicate_held'] is True;raw=read_saved();assert row['bytes']==len(raw);return raw

def cancel_save():
 click('Zapisz GLB QA…');picker();capture('spatial-saf-before');returned=False
 for i in range(2):
  r=snap();assert find(r,'Bob-model-3D.glb','android.widget.EditText',DOC) is not None and any(n.get('package')==DOC and n.get('text','').upper() in ('SAVE','ZAPISZ') and visible(n) for n in r.iter('node'));adb('shell','input','keyevent','4');time.sleep(1);capture('spatial-saf-after-back-'+str(i+1));r=snap()
  if find(r,'QA panel z otworem z opisu','android.widget.Button') is not None:
   resumed=adb('shell','dumpsys','activity','activities').decode();hits=re.findall(r'^\s*(?:topResumedActivity|mResumedActivity)\s*[:=]\s*ActivityRecord\{[^\r\n]*?\bu\d+\s+([^\s}]+)',resumed,re.M);assert hits and set(hits)=={ACT};event('actual_saf_cancelled');capture('spatial-saf-returned');returned=True;break
 assert returned,'actual chooser did not return to exact QA activity';assert read_saved()==original

def reviewed(bad=False):
 click('QA błędna szerokość otworu' if bad else 'QA panel z otworem z opisu');locate('QA syntetyczny cel:',contains=True);capture('spatial-reviewed-negative' if bad else 'spatial-reviewed-positive');assert find(snap(),'Zapisz GLB QA…','android.widget.Button') is None

def run():
 click('Uruchom lokalnie QA');locate('QA rzeczywisty podgląd 3D','android.widget.ImageView');capture('spatial-positive-preview');assert event('verified_preview',len([x for x in proof() if x['kind']=='verified_preview']))['glb_sha']==GOLD

def main():
 global original
 assert not saved();adb('shell','am','start','-W','-n',MAIN);locate('Narzędzia i ustawienia',contains=True);tap(locate('Narzędzia i ustawienia',contains=True));tap(locate('Warsztat 3D lokalnie (test)'));locate('Włączyć lokalny warsztat 3D?');capture('spatial-legacy-default-off');click('Nie');baseline=source_pref()
 adb('shell','am','start','-W','-n',ACT);locate('Włącz test lokalny QA','android.widget.Button');capture('spatial-qa-default-off');assert proof()[0]['kind']=='default_off' and proof()[0]['starts']==0;click('Włącz test lokalny QA');reviewed();click('Sprawdź obcy token QA');assert event('foreign_held_owner_retained')['starts']==0;click('Anuluj przegląd QA');assert event('draft_cancelled')['starts']==0
 reviewed();click('Zmień kontekst QA');assert event('scope_changed_stale_held')['starts']==0
 reviewed();run();original=save();click('Wróć do QA');reviewed();click('Uruchom lokalnie QA');locate('QA rzeczywisty podgląd 3D','android.widget.ImageView');capture('spatial-second-preview');assert event('verified_preview',2)['glb_sha']==GOLD;cancel_save()
 reviewed(True);click('Uruchom lokalnie QA');locate('QA odrzucono błędną objętość; brak modelu i zapisu.');capture('spatial-wrong-held');event('wrong_held_no_artifact');assert read_saved()==original and source_pref()==baseline;rows=proof();assert [x['starts'] for x in rows if x['kind']=='worker_start']==[1,2,3,4,5]
 receipts=[x for x in rows if x['kind']=='actual_receipt'];assert len(receipts)==5 and [x['verified'] for x in receipts]==[True,True,True,True,False] and all(x['bytes']>=128 and re.fullmatch('[a-f0-9]{64}',x['sha']) for x in receipts);assert [x['part'] for x in receipts]==['panel','raised','panel','raised','panel'];assert [x['sha'] for x in receipts]==['ad97207c18fbbaab163e7e2c54420229a551ec75de2c282ed6162a2acefc92c5','57b2bbaa19d912c2cd2d13bdfd07009e632d1e2e3357397d9171d9262ffd8205']*2+['55e82376a48d059d835c18ee8a42b7fa69b9dc1138834a56f0c47a86dbe83ac4'];assert [x['bytes'] for x in receipts]==[704,368,704,368,704];assert [x['source_sha'] for x in rows if x['kind']=='worker_start']==['c6a194fc826733c022404c367ec15b61fa2c4455ce9573cf5f6fd3b1fd51c8ab','9e60d8cf3b28a6732cd530141b67c9a4e0fccb6cadbd18abbb088576cd525de6']*2+['9f5902e5932afacdcfe51751b7cfe379b67700045b0d74fded50412d6714b5a2'];assert len([x for x in rows if x['kind']=='actual_saf_saved'])==len([x for x in rows if x['kind']=='actual_saf_cancelled'])==1
 click('Wróć do QA');click('Wyłącz test lokalny QA');locate('Włącz test lokalny QA','android.widget.Button');(OUT/'spatial075-native-proof.json').write_text(json.dumps(proof(),indent=2)+'\n');(OUT/'spatial075-saved.glb').write_bytes(original)
 print('PASS spatial075 actual disposable visible typed QA Activity; legacy default off, approved actual worker, preview and explicit SAF saved, second actual chooser cancel returned, foreign/scope/draft held zero workers, wrong volume actual receipt held; no natural model or production UI claim',flush=True)

if __name__=="__main__":
 try:main()
 except BaseException:
  try:capture("spatial-first-failure")
  except Exception:pass
  try:
   raw=adb("exec-out","run-as",PKG,"cat","no_backup/spatial075.json");assert 0<len(raw)<=128000 and type(json.loads(raw))==list;(OUT/"spatial075-native-proof.json").write_bytes(raw)
  except Exception:pass
  raise
