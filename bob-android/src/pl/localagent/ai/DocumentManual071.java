package pl.localagent.ai;
import java.util.*;import org.json.*;
/** Same typed form as desktop. Every field and edge is reviewed. */
final class DocumentManual071 {
 static JSONObject manual(JSONObject f)throws Exception{
  DocumentFlow.need(DocumentFlow.keys(f,"profile","title","inputs","operations","outputs")&&"documents".equals(f.opt("profile")));
  JSONArray in=f.getJSONArray("inputs"),ops=f.getJSONArray("operations"),out=f.getJSONArray("outputs"),nodes=new JSONArray();
  DocumentFlow.need(in.length()>=1&&in.length()<=2&&in.length()+ops.length()<=12&&out.length()>=1&&out.length()<=6);
  for(int j=0;j<in.length();j++){JSONObject n=in.getJSONObject(j);DocumentFlow.need("csv".equals(n.opt("format"))?DocumentFlow.keys(n,"label","format","separator"):DocumentFlow.keys(n,"label","format"));nodes.put(new JSONObject(n.toString()).put("id","f"+(j+1)).put("op","file"));}
  for(int j=0;j<ops.length();j++){JSONObject n=ops.getJSONObject(j);DocumentFlow.need(!n.has("id")&&!"file".equals(n.opt("op")));nodes.put(new JSONObject(n.toString()).put("id","r"+(j+1)));}
  JSONObject g=new JSONObject().put("platform","android").put("network","none").put("title",f.getString("title")).put("nodes",nodes).put("outputs",out);ProgramBackend071.compile(g);return g;
 }
 static String preview(JSONObject g)throws Exception{
  ProgramBackend071.compile(g);
  if(ProgramBackend071.merge(g))return DocumentMergeSource078.describe(g)+"\nW gotowej aplikacji wybierzesz dwa różne pliki CSV z Pamięci wewnętrznej. Tutaj nie czytamy plików. Eksport CSV neutralizuje komórki formuł. To źródła, nie APK.";
  return DocumentFlowSource070.describe(g)+"\nDOCX: tylko treść, bez obrazów i układu. CSV: formuły nie są wykonywane; eksport komórek formuł zabezpiecza je apostrofem. Dokumenty wybierzesz dopiero w gotowej aplikacji. To źródła, nie APK.";
 }
}
