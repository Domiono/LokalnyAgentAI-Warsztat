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
