package pl.localagent.ai;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
public final class TestCapabilityLiteral073{
 public static void main(String[] args)throws Exception{
  JSONArray q=new JSONArray(new String(Files.readAllBytes(Paths.get(args[0])),StandardCharsets.UTF_8));
  JSONArray rows=new JSONArray();int pass=0;
  for(int i=0;i<q.length();i++){
   JSONObject x=q.getJSONObject(i);String got=AppIntent069.classify(x.getString("prompt"),null);
   boolean ok=x.isNull("expected")?got==null:x.getString("expected").equals(got);if(ok)pass++;
   rows.put(new JSONObject().put("id",x.getString("id")).put("actual",got==null?JSONObject.NULL:got).put("pass",ok));
  }
  System.out.println(new JSONObject().put("rows",rows).put("pass",pass).put("total",q.length()).toString());
  if(args.length>1&&pass!=q.length())System.exit(1);
 }
}
