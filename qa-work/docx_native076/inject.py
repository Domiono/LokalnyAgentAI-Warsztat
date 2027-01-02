"""QA-only marker-restricted observation, no change to grant/read decisions."""
from pathlib import Path
import hashlib
root=Path('bob-android/src/pl/localagent/ai')
p=root/'AndroidDocxSaf076.java';s=p.read_text()
assert hashlib.sha256(p.read_bytes()).hexdigest()=='2d706808f814055c150c657340c6c25e48e9978c4e0f03659dff7494e2cb1e6d'
def replace(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new)
replace('Stamp s=stamp(c,u,cancellation);need(!cancellation.isCanceled()&&granted(c,u));return new Selected(c,u,s);','Stamp s=stamp(c,u,cancellation);need(!cancellation.isCanceled()&&granted(c,u));qa(u,"selected",s.size,"");boolean persisted=false;for(UriPermission up:c.getContentResolver().getPersistedUriPermissions())if(u.equals(up.getUri()))persisted=true;qa(u,persisted?"persisted":"notpersisted",s.size,"");return new Selected(c,u,s);')
replace('fd=context.getContentResolver().openFileDescriptor(uri,"r",signal);need(fd!=null);','fd=context.getContentResolver().openFileDescriptor(uri,"r",signal);need(fd!=null);qa(uri,"opened",expected.size,"");')
replace('    return raw;','    qa(uri,"read",raw.length,Portable070.digestBytes(raw));return raw;')
replace(' static final class Stamp {',' static void qa(Uri u,String stage,long bytes,String sha){\n  String id=DocumentsContract.getDocumentId(u);if(id.matches("primary:Documents/BobQA076-DOCX-native/[AB]/protokol[.]docx"))android.util.Log.i("BobDocxQA076",stage+" "+u.toString()+" "+bytes+" "+sha);\n }\n static final class Stamp {')
p.write_text(s)
p=root/'DocxAttachment076.java';s=p.read_text()
assert hashlib.sha256(p.read_bytes()).hexdigest()=='d9f2306e59651120051f1cde8d59c94f21c30618cf365949f875aecd98182a8d'
needle='JSONObject r=LocalDocx076.parse(raw);need(sha.equals(r.getString("source_sha"))&&!stop(w)&&w.source.granted());'
assert s.count(needle)==1
s=s.replace(needle,needle+'\n   if(w.source.identity().startsWith("content://com.android.externalstorage.documents/document/")){android.net.Uri q=android.net.Uri.parse(w.source.identity());AndroidDocxSaf076.qa(q,"receipt",raw.length,Portable070.digest(Portable070.parse(r.toString())));}')
p.write_text(s)
# QA diagnostic-only instrumentation; exact chosen marker restricts all emissions.
p=root/'DocxAttachment076.java';s=p.read_text()
def repl(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
repl(' Proof read(Work w)throws Exception{',''' static String qaClass(Exception e){
  if(e instanceof javax.xml.parsers.ParserConfigurationException)return "PARSER_CONFIGURATION";
  if(e instanceof org.xml.sax.SAXException)return "SAX";
  if(e instanceof SecurityException)return "SECURITY";
  if(e instanceof IOException)return "IO_OR_PROFILE";
  if(e instanceof IllegalArgumentException)return "ARGUMENT";
  return "OTHER";
 }
 static void qaSource(Source x,String stage){try{if(x!=null&&x.identity().startsWith("content://com.android.externalstorage.documents/document/"))AndroidDocxSaf076.qa(android.net.Uri.parse(x.identity()),stage,x.size(),"");}catch(Exception ignored){}}
 synchronized void qaCurrent(String stage){qaSource(source,stage);}
 static void qaWork(Work w,String stage){if(w!=null)qaSource(w.source,stage);}
 Proof read(Work w)throws Exception{''')
repl('  need(!stop(w)&&w.started.compareAndSet(false,true)&&w.source.granted());byte[] raw=null;','  qaWork(w,"worker_start");need(!stop(w)&&w.started.compareAndSet(false,true)&&w.source.granted());byte[] raw=null;String qaStage="descriptor";')
repl('   String sha=Portable070.digestBytes(raw);JSONObject r=LocalDocx076.parse(raw);','   qaStage="parser";qaWork(w,"parser_start");String sha=Portable070.digestBytes(raw);JSONObject r=LocalDocx076.parse(raw);')
repl('   String exact=r.toString();return new Proof(w,exact,seal(w.scope,w.source,exact));','   qaStage="seal";qaWork(w,"parser_ok");String exact=r.toString();return new Proof(w,exact,seal(w.scope,w.source,exact));')
repl('  }finally{if(raw!=null)Arrays.fill(raw,(byte)0);}','  }catch(Exception e){qaWork(w,qaStage+"_error_"+qaClass(e));throw e;}finally{if(raw!=null)Arrays.fill(raw,(byte)0);}')
p.write_text(s)
p=root/'DocxAttachmentUi076.java';s=p.read_text()
assert hashlib.sha256(p.read_bytes()).hexdigest()=='5e9dcba57b8cf1e6b29c12b3c717a8dc6f92d9c1b46d43dedf259a15ac0a831e'
repl(' private void read(String t){\n  if(!ready())return;',' private void read(String t){\n  session.qaCurrent("confirm_click");if(!ready()){session.qaCurrent("confirm_not_ready");return;}')
repl('try{refresh();work=session.beginRead(t,true);}catch(Exception e){host.status(DocxAttachment076.HOLD);return;}','try{refresh();work=session.beginRead(t,true);DocxAttachment076.qaWork(work,"begin_ok");}catch(Exception e){session.qaCurrent("begin_error_"+DocxAttachment076.qaClass(e));host.status(DocxAttachment076.HOLD);return;}')
repl('if(!host.claim()){session.fail(work);work=null;return;}','if(!host.claim()){DocxAttachment076.qaWork(work,"claim_denied");session.fail(work);work=null;return;}')
repl('DocxAttachment076.Proof p=null;try{p=session.read(w);}catch(Exception ignored){}','DocxAttachment076.Proof p=null;try{p=session.read(w);}catch(Exception observed){DocxAttachment076.qaWork(w,"worker_error_"+DocxAttachment076.qaClass(observed));}')
repl('try{refresh();if(!ready()||proof==null)throw new java.io.IOException();JSONObject v=session.finish(w,proof);draw();review(v);}','try{refresh();if(!ready()||proof==null)throw new java.io.IOException();JSONObject v=session.finish(w,proof);DocxAttachment076.qaWork(w,"finish_ok");draw();review(v);DocxAttachment076.qaWork(w,"preview_shown");}')
repl('catch(Exception e){session.fail(w);clearView();host.status("Nie potwierdziłem bezpiecznego odczytu tego DOCX.");}','catch(Exception e){DocxAttachment076.qaWork(w,"publish_error_"+DocxAttachment076.qaClass(e));session.fail(w);clearView();host.status("Nie potwierdziłem bezpiecznego odczytu tego DOCX.");}')
p.write_text(s)
