package pl.localagent.ai;
import java.util.*;import org.json.*;
final class CollectionManual071 {
 static JSONObject manual(JSONObject f)throws Exception{
  DocumentFlow.need(DocumentFlow.keys(f,"profile","title","fields","parameters","operations","outputs")&&"collection".equals(f.opt("profile")));
  JSONArray fs=f.getJSONArray("fields"),ps=f.getJSONArray("parameters"),ops=f.getJSONArray("operations"),out=f.getJSONArray("outputs"),nodes=new JSONArray();
  DocumentFlow.need(fs.length()>=1&&fs.length()<=8&&ps.length()<=6&&ops.length()>=1&&ops.length()<=12&&out.length()>=1&&out.length()<=6);
  for(int j=0;j<ops.length();j++){JSONObject n=ops.getJSONObject(j);DocumentFlow.need(!n.has("id"));nodes.put(new JSONObject(n.toString()).put("id","r"+(j+1)));}
  JSONObject g=new JSONObject().put("platform","android_records").put("network","none").put("title",f.getString("title")).put("fields",typed(fs,"f")).put("parameters",typed(ps,"p")).put("nodes",nodes).put("outputs",out);CollectionSource071.compile(g);return g;
 }
 static JSONArray typed(JSONArray a,String prefix)throws Exception{JSONArray out=new JSONArray();for(int j=0;j<a.length();j++){JSONObject n=a.getJSONObject(j);DocumentFlow.need(DocumentFlow.keys(n,"label","type"));out.put(new JSONObject(n.toString()).put("id",prefix+(j+1)));}return out;}
}
