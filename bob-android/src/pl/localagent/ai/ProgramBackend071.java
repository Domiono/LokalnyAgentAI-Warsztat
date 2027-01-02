package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import org.json.*;
/** Closed reviewed source providers. Model advice remains numeric-only. */
final class ProgramBackend071 {
 static boolean document(JSONObject g){return g!=null&&"android".equals(g.opt("platform"));}
 static boolean collection(JSONObject g){return g!=null&&"android_records".equals(g.opt("platform"));}
 static boolean computed(JSONObject g){return collection(g)&&g.has("computed");}
 static boolean kind(JSONObject a){return a!=null&&(FlowProgram070.KIND.equals(a.opt("kind"))||DocumentFlowSource070.KIND.equals(a.opt("kind"))||CollectionSource071.KIND.equals(a.opt("kind"))||ComputedCollectionSource075.KIND.equals(a.opt("kind")));}
 static void text(String v)throws Exception{
  DocumentFlow.need(!v.isEmpty()&&!PersonalMemory.sensitive(v)&&ProjectReadPolicy.scrub(v).equals(v));
  int first=v.codePointAt(0),last=v.codePointBefore(v.length());
  DocumentFlow.need(!Character.isWhitespace(first)&&!Character.isSpaceChar(first)&&!Character.isWhitespace(last)&&!Character.isSpaceChar(last));
  for(int j=0;j<v.length();){int cp=v.codePointAt(j),type=Character.getType(cp);DocumentFlow.need(type!=Character.CONTROL&&type!=Character.FORMAT&&type!=Character.SURROGATE&&type!=Character.PRIVATE_USE&&type!=Character.UNASSIGNED);j+=Character.charCount(cp);}
 }
 static void compile(JSONObject g)throws Exception{
  if(computed(g)){ComputedCollectionSource075.compile(g);return;}
  if(collection(g)){CollectionSource071.compile(g);return;}
  if(!document(g)){FlowProgram070.compile(g);return;}
  DocumentFlow.compile(g);text(g.getString("title"));JSONArray ns=g.getJSONArray("nodes"),os=g.getJSONArray("outputs");
  for(int j=0;j<ns.length();j++){JSONObject n=ns.getJSONObject(j);for(String k:new String[]{"label","literal","column"})if(n.has(k))text(n.getString(k));if(n.has("columns")){JSONArray a=n.getJSONArray("columns");for(int k=0;k<a.length();k++)text(a.getString(k));}}
  for(int j=0;j<os.length();j++)text(os.getJSONObject(j).getString("label"));
 }
 static byte[] read(Context c,JSONObject g)throws Exception{
  compile(g);if(computed(g)){try(InputStream in=c.getAssets().open("computed-template075.zip")){return ArtifactPhoto.readBounded(in,65536);}}
  if(collection(g)){try(InputStream in=c.getAssets().open("collection-template071.zip")){return ArtifactPhoto.readBounded(in,65536);}}
  if(!document(g))return FlowProgram070.readTemplate(c);
  try(InputStream in=c.getAssets().open("document-flow-template070.zip")){return ArtifactPhoto.readBounded(in,65536);}
 }
 static byte[] source(byte[] tpl,JSONObject g)throws Exception{compile(g);return computed(g)?ComputedCollectionSource075.source(tpl,g):collection(g)?CollectionSource071.source(tpl,g):document(g)?DocumentFlowSource070.source(tpl,g):FlowProgram070.source(tpl,g);}
 static JSONObject goal(byte[] tpl,byte[] raw)throws Exception{
  DocumentFlow.need(raw!=null&&raw.length<=65536);
  boolean doc=DocumentFlowSource070.verifySource(tpl,raw),num=FlowProgram070.verifySource(tpl,raw),col=CollectionSource071.verifySource(tpl,raw),calc=ComputedCollectionSource075.verifySource(tpl,raw);DocumentFlow.need((doc?1:0)+(num?1:0)+(col?1:0)+(calc?1:0)==1);
  if(calc){JSONObject g=ComputedCollectionSource075.goal(tpl,raw);compile(g);DocumentFlow.need(computed(g));return g;}
  Set<String> names=col?CollectionSource071.NAMES:doc?DocumentFlowSource070.NAMES:FlowProgram070.NAMES;
  JSONObject g=new JSONObject(new String(NativeForm069.unzip(raw,names).get("assets/goal.json"),StandardCharsets.UTF_8));compile(g);DocumentFlow.need(document(g)==doc&&collection(g)==col);return g;
 }
 static boolean verify(byte[] tpl,byte[] raw){try{goal(tpl,raw);return true;}catch(Exception e){return false;}}
 static JSONObject anchor(byte[] tpl,byte[] raw)throws Exception{
  JSONObject g=goal(tpl,raw);if(!document(g)&&!collection(g))return FlowProgram070.anchor(raw);
  String h=ArtifactPhoto.sha(raw);return new JSONObject().put("kind",computed(g)?ComputedCollectionSource075.KIND:collection(g)?CollectionSource071.KIND:DocumentFlowSource070.KIND).put("source_sha",h).put("archive_sha",h).put("build_state","source_ready");
 }
 static JSONObject checked(Context c,byte[] raw,JSONObject a)throws Exception{
  DocumentFlow.need(kind(a));byte[] tpl;
  if(ComputedCollectionSource075.KIND.equals(a.opt("kind"))){try(InputStream in=c.getAssets().open("computed-template075.zip")){tpl=ArtifactPhoto.readBounded(in,65536);}}
  else if(CollectionSource071.KIND.equals(a.opt("kind"))){try(InputStream in=c.getAssets().open("collection-template071.zip")){tpl=ArtifactPhoto.readBounded(in,65536);}}
  else if(DocumentFlowSource070.KIND.equals(a.opt("kind"))){try(InputStream in=c.getAssets().open("document-flow-template070.zip")){tpl=ArtifactPhoto.readBounded(in,65536);}}
  else tpl=FlowProgram070.readTemplate(c);
  JSONObject g=goal(tpl,raw);DocumentFlow.need(GoalContract068.canonical(anchor(tpl,raw)).equals(GoalContract068.canonical(a)));return g;
 }
 static String preview(JSONObject g)throws Exception{compile(g);return computed(g)?ComputedCollectionSource075.preview(g):collection(g)?CollectionSource071.preview(g):document(g)?DocumentManual071.preview(g):ProgramAdvice070.preview(g);}
 static String message(JSONObject g)throws Exception{compile(g);if(computed(g))return "Zachowałem zweryfikowane źródła programu Android (ZIP). "+g.getString("title")+". Lokalne wpisy, pola wyliczane, filtry i wyniki; eksport osobnym wyborem. To źródła, nie APK.";if(collection(g))return "Zachowałem zweryfikowane źródła programu Android (ZIP). "+g.getString("title")+". Lokalne dopisywanie wpisów, wybrane filtry, widoki i wyniki; eksport osobnym wyborem. To źródła, nie APK.";return document(g)?"Zachowałem zweryfikowane źródła programu Android (ZIP). "+g.getString("title")+". Program przetwarza tylko wybrane lokalne dokumenty; nie zawiera żadnych Twoich plików. DOCX odczytuje treść, nie pełny układ. Eksport wymaga osobnego wyboru nowego pliku. To źródła, nie APK.":FlowProgram070.message(g);}
}
