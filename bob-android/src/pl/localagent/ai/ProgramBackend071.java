package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import org.json.*;
/** Closed reviewed source providers. Model advice remains numeric-only. */
final class ProgramBackend071 {
 static boolean document(JSONObject g){return g!=null&&"android".equals(g.opt("platform"));}
 static boolean merge(JSONObject g){if(!document(g))return false;JSONArray ns=g.optJSONArray("nodes");if(ns!=null)for(int j=0;j<ns.length();j++){JSONObject n=ns.optJSONObject(j);if(n!=null&&"merge_equal".equals(n.opt("op")))return true;}return false;}
 static boolean collection(JSONObject g){return g!=null&&"android_records".equals(g.opt("platform"));}
 static boolean kind(JSONObject a){return a!=null&&(FlowProgram070.KIND.equals(a.opt("kind"))||DocumentFlowSource070.KIND.equals(a.opt("kind"))||CollectionSource071.KIND.equals(a.opt("kind"))||DocumentMergeSource078.KIND.equals(a.opt("kind")));}
 static void text(String v)throws Exception{
  DocumentFlow.need(!v.isEmpty()&&!PersonalMemory.sensitive(v)&&ProjectReadPolicy.scrub(v).equals(v));
  int first=v.codePointAt(0),last=v.codePointBefore(v.length());
  DocumentFlow.need(!Character.isWhitespace(first)&&!Character.isSpaceChar(first)&&!Character.isWhitespace(last)&&!Character.isSpaceChar(last));
  for(int j=0;j<v.length();){int cp=v.codePointAt(j),type=Character.getType(cp);DocumentFlow.need(type!=Character.CONTROL&&type!=Character.FORMAT&&type!=Character.SURROGATE&&type!=Character.PRIVATE_USE&&type!=Character.UNASSIGNED);j+=Character.charCount(cp);}
 }
 static void compile(JSONObject g)throws Exception{
  if(collection(g)){CollectionSource071.compile(g);return;}
  if(!document(g)){FlowProgram070.compile(g);return;}
  if(merge(g))DocumentMergeFlow078.compile(g);else DocumentFlow.compile(g);text(g.getString("title"));JSONArray ns=g.getJSONArray("nodes"),os=g.getJSONArray("outputs");
  for(int j=0;j<ns.length();j++){JSONObject n=ns.getJSONObject(j);for(String k:new String[]{"label","literal","column"})if(n.has(k))text(n.getString(k));if(n.has("columns")){JSONArray a=n.getJSONArray("columns");for(int k=0;k<a.length();k++)text(a.getString(k));}if("merge_equal".equals(n.opt("op"))){text(n.getString("left_key"));text(n.getString("right_key"));for(String side:Arrays.asList("left","right")){JSONArray cs=n.getJSONArray(side+"_columns");for(int k=0;k<cs.length();k++)text(cs.getString(k));}}}
  for(int j=0;j<os.length();j++)text(os.getJSONObject(j).getString("label"));
 }
 static byte[] read(Context c,JSONObject g)throws Exception{
  compile(g);if(collection(g)){try(InputStream in=c.getAssets().open("collection-template071.zip")){return ArtifactPhoto.readBounded(in,65536);}}
  if(!document(g))return FlowProgram070.readTemplate(c);
  if(merge(g)){try(InputStream in=c.getAssets().open("document-merge-template078.zip")){return ArtifactPhoto.readBounded(in,65536);}}
  try(InputStream in=c.getAssets().open("document-flow-template070.zip")){return ArtifactPhoto.readBounded(in,65536);}
 }
 static byte[] source(byte[] tpl,JSONObject g)throws Exception{compile(g);return collection(g)?CollectionSource071.source(tpl,g):document(g)?(merge(g)?DocumentMergeSource078.source(tpl,g):DocumentFlowSource070.source(tpl,g)):FlowProgram070.source(tpl,g);}
 static JSONObject goal(byte[] tpl,byte[] raw)throws Exception{
  DocumentFlow.need(raw!=null&&raw.length<=65536);
  boolean doc=DocumentFlowSource070.verifySource(tpl,raw),num=FlowProgram070.verifySource(tpl,raw),col=CollectionSource071.verifySource(tpl,raw),merged=DocumentMergeSource078.verifySource(tpl,raw);DocumentFlow.need((doc?1:0)+(num?1:0)+(col?1:0)+(merged?1:0)==1);
  Set<String> names=col?CollectionSource071.NAMES:doc?DocumentFlowSource070.NAMES:merged?DocumentMergeSource078.NAMES:FlowProgram070.NAMES;
  JSONObject g=new JSONObject(new String((merged?DocumentMergeZip078.unzip(raw,names):NativeForm069.unzip(raw,names)).get("assets/goal.json"),StandardCharsets.UTF_8));compile(g);DocumentFlow.need(document(g)==(doc||merged)&&collection(g)==col&&merge(g)==merged);return g;
 }
 static boolean verify(byte[] tpl,byte[] raw){try{goal(tpl,raw);return true;}catch(Exception e){return false;}}
 static JSONObject anchor(byte[] tpl,byte[] raw)throws Exception{
  JSONObject g=goal(tpl,raw);if(!document(g)&&!collection(g))return FlowProgram070.anchor(raw);
  String h=ArtifactPhoto.sha(raw);return new JSONObject().put("kind",collection(g)?CollectionSource071.KIND:merge(g)?DocumentMergeSource078.KIND:DocumentFlowSource070.KIND).put("source_sha",h).put("archive_sha",h).put("build_state","source_ready");
 }
 static JSONObject checked(Context c,byte[] raw,JSONObject a)throws Exception{
  DocumentFlow.need(kind(a));byte[] tpl;
  if(CollectionSource071.KIND.equals(a.opt("kind"))){try(InputStream in=c.getAssets().open("collection-template071.zip")){tpl=ArtifactPhoto.readBounded(in,65536);}}
  else if(DocumentMergeSource078.KIND.equals(a.opt("kind"))){try(InputStream in=c.getAssets().open("document-merge-template078.zip")){tpl=ArtifactPhoto.readBounded(in,65536);}}
  else if(DocumentFlowSource070.KIND.equals(a.opt("kind"))){try(InputStream in=c.getAssets().open("document-flow-template070.zip")){tpl=ArtifactPhoto.readBounded(in,65536);}}
  else tpl=FlowProgram070.readTemplate(c);
  return checkedTemplate(tpl,raw,a);
 }
 static JSONObject checkedTemplate(byte[] tpl,byte[] raw,JSONObject a)throws Exception{
  DocumentFlow.need(kind(a));JSONObject g=goal(tpl,raw);DocumentFlow.need(GoalContract068.canonical(anchor(tpl,raw)).equals(GoalContract068.canonical(a)));return g;
 }
 static String preview(JSONObject g)throws Exception{compile(g);return collection(g)?CollectionSource071.preview(g):document(g)?DocumentManual071.preview(g):ProgramAdvice070.preview(g);}
 static String message(JSONObject g)throws Exception{compile(g);if(collection(g))return "Zachowałem zweryfikowane źródła programu Android (ZIP). "+g.getString("title")+". Lokalne dopisywanie wpisów, wybrane filtry, widoki i wyniki; eksport osobnym wyborem. To źródła, nie APK.";if(merge(g))return "Zachowałem zweryfikowane źródła programu Android (ZIP). "+g.getString("title")+". Dokładne połączenie dwóch lokalnych CSV według unikalnych kluczy; niezgodność wstrzymuje wynik. To źródła, nie APK.";return document(g)?"Zachowałem zweryfikowane źródła programu Android (ZIP). "+g.getString("title")+". Program przetwarza tylko wybrane lokalne dokumenty; nie zawiera żadnych Twoich plików. DOCX odczytuje treść, nie pełny układ. Eksport wymaga osobnego wyboru nowego pliku. To źródła, nie APK.":FlowProgram070.message(g);}
}
