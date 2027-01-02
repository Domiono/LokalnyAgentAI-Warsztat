package pl.localagent.ai;
import java.util.*;import org.json.*;
final class CollectionManual071 {
 static JSONObject manual(JSONObject f)throws Exception{
  boolean computed=f.has("computed");DocumentFlow.need((computed?DocumentFlow.keys(f,"profile","title","fields","computed","parameters","operations","outputs"):DocumentFlow.keys(f,"profile","title","fields","parameters","operations","outputs"))&&"collection".equals(f.opt("profile")));
  JSONArray fs=f.getJSONArray("fields"),ps=f.getJSONArray("parameters"),ops=f.getJSONArray("operations"),out=f.getJSONArray("outputs"),nodes=new JSONArray();
  DocumentFlow.need(fs.length()>=1&&fs.length()<=8&&ps.length()<=6&&ops.length()>=1&&ops.length()<=12&&out.length()>=1&&out.length()<=6);
  for(int j=0;j<ops.length();j++){JSONObject n=ops.getJSONObject(j);DocumentFlow.need(!n.has("id"));nodes.put(new JSONObject(n.toString()).put("id","r"+(j+1)));}
  JSONObject g=new JSONObject().put("platform","android_records").put("network","none").put("title",f.getString("title")).put("fields",typed(fs,"f")).put("parameters",typed(ps,"p")).put("nodes",nodes).put("outputs",out);if(computed){
   JSONArray items=f.getJSONArray("computed"),derived=new JSONArray();DocumentFlow.need(items.length()>=1&&items.length()<=4&&fs.length()+items.length()<=8);Set<String> available=new HashSet<>();JSONArray raw=g.getJSONArray("fields");for(int j=0;j<raw.length();j++){JSONObject x=raw.getJSONObject(j);if("liczba".equals(x.opt("type")))available.add(x.getString("id"));}
   for(int j=0;j<items.length();j++){JSONObject x=items.getJSONObject(j);DocumentFlow.need(DocumentFlow.keys(x,"label","tokens")&&x.get("label") instanceof String);String cid="c"+(j+1);derived.put(new JSONObject().put("id",cid).put("label",x.getString("label")).put("formula",tokensFormula(x.getJSONArray("tokens"),available)));available.add(cid);}g.put("computed",derived);ComputedCollectionSource075.compile(g);
  }else CollectionSource071.compile(g);return g;
 }
 static String tokensFormula(JSONArray tokens,Set<String> available)throws Exception{
  DocumentFlow.need(tokens.length()>=3&&tokens.length()<=31);List<String> out=new ArrayList<>();for(int j=0;j<tokens.length();j++){JSONObject t=tokens.getJSONObject(j);DocumentFlow.need(DocumentFlow.keys(t,"kind","value")&&t.get("kind") instanceof String&&t.get("value") instanceof String);String k=t.getString("kind"),v=t.getString("value");switch(k){case "field":DocumentFlow.need(available.contains(v));break;case "literal":DocumentFlow.need(v.matches("[0-9]{1,8}(?:[.,][0-9]{1,6})?"));break;case "operator":DocumentFlow.need(Arrays.asList("+","-","*","/").contains(v));break;case "brace":DocumentFlow.need(Arrays.asList("(",")").contains(v));break;default:throw new java.io.IOException();}out.add(v);}return String.join(" ",out);
 }
 static JSONArray typed(JSONArray a,String prefix)throws Exception{JSONArray out=new JSONArray();for(int j=0;j<a.length();j++){JSONObject n=a.getJSONObject(j);DocumentFlow.need(DocumentFlow.keys(n,"label","type"));out.put(new JSONObject(n.toString()).put("id",prefix+(j+1)));}return out;}
}
