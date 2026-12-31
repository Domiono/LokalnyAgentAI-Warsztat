"""Actual Android SAF duplicate requested filename and cancel. Disposable emulator only."""
import os,time,sys,json,hashlib,shlex,re,unicodedata,xml.etree.ElementTree as ET,urllib.parse
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import native_form069 as app
from native_form_intent_fixture069 import A,ASK,FIELDS
from native_form_revision_fixture069 import ADD,ADDED,RENAME,RENAMED
PKG="pl.localagent.ai.bob";STEM="BobQA069-same-form-revision";REQUEST=STEM+".zip";DIR="/sdcard/Documents"
DONE="Źródła ZIP zapisane i potwierdzone."
CANCEL="Anulowano wybór miejsca zapisu. Nie potwierdzono nowego zapisu."
def ascii_text(q):return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def history():
 raw=adb("exec-out","run-as",PKG,"cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def send(q,e,fields=None):
 typed=ascii_text(q);send_exact(typed);last_turn(e,submitted=typed);row=history()[-1]
 if fields is None:
  assert "archive" not in row;return None
 a=row["anchor"];assert a["kind"]=="native_form069" and a["build_state"]=="source_ready"
 raw=adb("exec-out","run-as",PKG,"cat","files/chat-previews/"+row["archive"])
 assert row["archive"]==hashlib.sha256(raw).hexdigest()+".zip" and app.valid_archive(raw,a) and app.source_fields(raw)==fields
 return row,raw
def open_exact_latest(row,label):
 # Match the exact result bubble, not an earlier visible archive button.
 for attempt in range(12):
  tree=ET.fromstring(dump())
  for n in tree.iter("node"):
   if any(x.get("text")==row["content"] for x in n.findall("./node")):
    hit=next((x for x in n.findall("./node") if x.get("text")=="Zapisz źródła formularza (ZIP)" and x.get("enabled")=="true"),None)
    if hit is not None:
     capture("saf069-"+label+"-exact-result");tap(hit);return
  sv=next(n for n in tree.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  start,end=(d-40,b+40) if attempt<6 else (b+40,d-40)
  adb("shell","input","swipe",str(x),str(start),str(x),str(end),"450");time.sleep(1)
 capture("saf069-"+label+"-missing-result");raise AssertionError("Exact newest archive button not visible")
def picker_field(root):
 return next((n for n in root.iter("node") if "documentsui" in n.get("package","") and n.get("class")=="android.widget.EditText" and n.get("enabled")=="true"),None)
def picker_folder(root):
 return next((n for n in root.iter("node") if "documentsui" in n.get("package","") and n.get("resource-id","").endswith("/header_title") and n.get("text")=="Files in Documents"),None)
def select_documents():
 wait_for(picker_field)
 if picker_folder(ET.fromstring(dump())) is not None:return
 roots=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("content-desc")=="Show roots"),None))
 tap(roots)
 model=adb("shell","getprop","ro.product.model").decode().strip()
 device=adb("shell","settings","get","global","device_name").decode().strip()
 labels={x for x in ("Internal storage","Internal shared storage",model,device) if x and x!="null"}
 capture("saf069-picker-roots")
 storage=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("text") in labels),None))
 tap(storage)
 folder=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("text")=="Documents" and not n.get("resource-id","").endswith("/breadcrumb_text")),None))
 tap(folder);wait_for(picker_folder);wait_for(picker_field)
def matching_files():
 return {x for x in adb("shell","find",DIR,"-maxdepth","1","-type","f","-name",shlex.quote(STEM+"*.zip")).decode().splitlines() if x.startswith(DIR+"/"+STEM) and x.endswith(".zip")}
def actual_uri_grants(label):
 # Observe Android's actual UriGrantsManager result for this app UID, not
 # a URI composed from a guessed filename. Filter only synthetic prefix.
 package=adb("shell","cmd","package","list","packages","-U",PKG).decode(errors="replace")
 uid=re.search(r"(?m)^package:"+re.escape(PKG)+r" uid:(\d+)\s*$",package);assert uid,"Missing QA application uid"
 result=set();observed=[]
 for command in (("shell","dumpsys","uri_grants"),("shell","dumpsys","activity","permissions")):
  try:data=adb(*command).decode(errors="replace")
  except Exception:continue
  current_uid=None
  for line in data.splitlines():
   m=re.search(r"\bUID\s+(\d+)\s+holds",line,re.I)
   if m:current_uid=m.group(1)
   if current_uid!=uid.group(1):continue
   for uri in re.findall(r"content://com\.android\.externalstorage\.documents/document/[^\s}\]]+",line):
    uri=uri.rstrip("),;");decoded=urllib.parse.unquote(uri)
    if "primary:Documents/"+STEM in decoded and decoded.endswith(".zip"):result.add(uri);observed.append(line.strip())
  if result:break
 (OUT/("saf069-"+label+"-uri-grants.txt")).write_text("uid "+uid.group(1)+"\n"+"\n".join(observed),encoding="utf-8")
 return result
def uri_path(uri):
 u=urllib.parse.urlsplit(uri);assert u.scheme=="content" and u.netloc=="com.android.externalstorage.documents" and not u.query and not u.fragment
 raw=urllib.parse.unquote(u.path);prefix="/document/primary:Documents/";assert raw.startswith(prefix)
 name=raw[len(prefix):];assert "/" not in name and name.startswith(STEM) and name.endswith(".zip")
 return DIR+"/"+name
def read_document(path,label):
 # adb pull uses the sync protocol with an exact pathname argument. Unlike
 # exec-out cat, it never relies on remote shell interpretation of the
 # system's duplicate suffix (spaces/parentheses). Preserve raw proof even
 # when a later digest/schema assertion fails.
 assert path.startswith(DIR+"/"+STEM) and path.endswith(".zip")
 target=OUT/("saf069-"+label+".zip")
 if target.exists():target.unlink()
 adb("pull",path,str(target))
 assert target.is_file(),path
 return target.read_bytes()
def save(row,raw,label,old_files,old_uris):
 open_exact_latest(row,label);select_documents()
 edit=wait_for(picker_field);name=REQUEST if edit.get("text","").endswith(".zip") else STEM
 tap(edit);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(name))
 wait_for(lambda r:picker_field(r) if picker_field(r) is not None and picker_field(r).get("text")==name else None)
 assert picker_folder(ET.fromstring(dump())) is not None
 save=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("enabled")=="true" and n.get("text","").upper() in ("SAVE","ZAPISZ")),None))
 capture("saf069-"+label+"-same-name-picker");tap(save)
 # Bob's success is emitted only after writing and reopening same actual URI
 # and byte verification. No approval of any replace-existing popup.
 node(DONE);capture("saf069-"+label+"-saved")
 files=matching_files();added=files-old_files;assert len(added)==1 and old_files<=files,files
 (OUT/("saf069-"+label+"-expected.zip")).write_bytes(raw)
 uris=actual_uri_grants(label);fresh=uris-old_uris
 proof={"expected_archive":row["archive"],"expected_sha256":hashlib.sha256(raw).hexdigest(),"expected_size":len(raw),"expected_fields":app.source_fields(raw),"new_paths":sorted(added),"new_uri_grants":sorted(fresh),"all_grants":sorted(uris)}
 proof_file=OUT/("saf069-"+label+"-proof.json")
 proof_file.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding="utf-8")
 assert len(fresh)==1,proof
 uri=next(iter(fresh));path=uri_path(uri)
 assert path==next(iter(added)),(uri,path,sorted(added))
 actual=read_document(path,label)
 proof.update({"resolved_uri":uri,"resolved_path":path,"actual_sha256":hashlib.sha256(actual).hexdigest(),"actual_size":len(actual),"actual_fields":app.source_fields(actual)})
 proof_file.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding="utf-8")
 assert actual==raw and proof["actual_fields"]==proof["expected_fields"],proof
 return files,uris,path,uri
air=adb("shell","settings","get","global","airplane_mode_on").strip();wifi=adb("shell","settings","get","global","wifi_on").strip();mobile=adb("shell","settings","get","global","mobile_data").strip()
try:
 adb("shell","cmd","connectivity","airplane-mode","enable");adb("shell","svc","wifi","disable");adb("shell","svc","data","disable")
 assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
 adb("shell","mkdir","-p",DIR)
 for path in matching_files():adb("shell","rm","-f",shlex.quote(path))
 assert not matching_files()
 adb("shell","am","start","-W","-n",PKG+"/pl.localagent.ai.MainActivity");time.sleep(8)
 send(ASK,"Jakie pola ma mieć")
 old,row0=send(FIELDS,"Kwota (liczba)",A)
 first,raw1=send(ADD,"Przygotowałem nową wersję źródeł",ADDED)
 before=actual_uri_grants("before")
 files1,uris1,path1,uri1=save(first,raw1,"first",set(),before)
 second,raw2=send(RENAME,"Przygotowałem nową wersję źródeł",RENAMED);assert raw1!=raw2
 files2,uris2,path2,uri2=save(second,raw2,"second",files1,uris1)
 assert path1!=path2 and uri1!=uri2 and len(files2)==2
 assert read_document(path1,"first-after-second")==raw1 and read_document(path2,"second-after-second")==raw2
 # Cancel immediately after successfully saving second version. Do not select
 # or type another name. A stale prior success must not appear as a new save.
 before_history=history();open_exact_latest(second,"cancel");wait_for(picker_field);capture("saf069-cancel-open")
 for _ in range(4):
  adb("shell","input","keyevent","4");time.sleep(1)
  tree=ET.fromstring(dump())
  if any(n.get("package")==PKG and n.get("text")=="Bob AI" for n in tree.iter("node")):break
 node(CANCEL);capture("saf069-cancelled")
 tree=ET.fromstring(dump());assert not any(n.get("text")==DONE for n in tree.iter("node"))
 assert matching_files()==files2 and history()==before_history
 assert read_document(path1,"first-after-cancel")==raw1 and read_document(path2,"second-after-cancel")==raw2
 assert adb("exec-out","run-as",PKG,"cat","files/chat-previews/"+old["archive"])==row0
 assert adb("shell","pm","list","packages","pl.bob.form").strip()==b""
 (OUT/"saf069-result.json").write_text(json.dumps({"requested_name":REQUEST,"first":{"uri":uri1,"path":path1,"sha256":hashlib.sha256(raw1).hexdigest()},"second":{"uri":uri2,"path":path2,"sha256":hashlib.sha256(raw2).hexdigest()},"cancel_no_new_file":True,"no_install":True},ensure_ascii=False,indent=2),encoding="utf-8")
 print("PASS two exact native form revisions saved under identical requested name; system chose distinct granted URIs, exact reopened ZIP bytes retained; cancel did not claim save.")
finally:
 adb("shell","cmd","connectivity","airplane-mode","enable" if air==b"1" else "disable")
 adb("shell","svc","wifi","enable" if wifi==b"1" else "disable")
 adb("shell","svc","data","enable" if mobile==b"1" else "disable")
