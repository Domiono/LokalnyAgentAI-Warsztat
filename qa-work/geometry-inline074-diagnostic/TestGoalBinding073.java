package pl.localagent.ai;
import org.json.*;
final class TestGoalBinding073{
 static void ok(boolean b,String m){if(!b)throw new AssertionError(m);}
 static JSONArray history(String goal,String owner)throws Exception{return new JSONArray().put(new JSONObject().put("role","user").put("content",goal)).put(new JSONObject().put("role","assistant").put("content",UnfulfilledGoal073.NOTICE).put("anchor",UnfulfilledGoal073.mark(owner,goal,null,0)));}
 static JSONArray follow(JSONArray h,String project,String text)throws Exception{UnfulfilledGoal073.Resolved r=UnfulfilledGoal073.resolve(h,project,text);h.put(new JSONObject().put("role","user").put("content",text)).put(new JSONObject().put("role","assistant").put("content",r.text).put("anchor",r.anchor));return h;}
 public static void main(String[] args)throws Exception{
  String goal="zrób model 3d domu",owner="synthetic-owner";JSONArray h=history(goal,owner);GeometryGoalBinding073 b=GeometryGoalBinding073.read(h,owner);ok(b!=null&&b.request.equals(goal)&&b.current(h,owner),"initial");ok(b.current(new JSONArray(h.toString()),owner),"restart exact");ok(!b.current(h,"foreign"),"foreign");ok(!b.current(new JSONArray(),owner),"clear");
  follow(h,owner,"dopracuj");ok(!b.current(h,owner),"old card invalid on new accepted follow");GeometryGoalBinding073 later=GeometryGoalBinding073.read(h,owner);ok(later!=null&&later.request.equals(goal),"same original after follow");
  follow(h,owner,"kontynuuj");ok(!later.current(h,owner)&&GeometryGoalBinding073.read(h,owner).request.equals(goal),"chain owner");
  String exact=h.toString();for(String change:new String[]{"original","reply","reset","archive","url","legacy-url","material","image","depth","hash","project","gap","new"}){
   JSONArray m=new JSONArray(exact);JSONObject last=m.getJSONObject(m.length()-1);switch(change){case "original":m.getJSONObject(0).put("content","inny model");break;case "reply":last.put("content","gotowe");break;case "reset":m.getJSONObject(0).put("context_reset",true);break;case "archive":last.put("archive","bad.zip");break;case "legacy-url":last.put("url","https://invalid.example/");break;case "material":last.put("material_id","synthetic");break;case "url":last.put("result_url","https://example.invalid");break;case "image":last.put("image","bad.png");break;case "depth":last.getJSONObject("anchor").getJSONObject(UnfulfilledGoal073.KEY).put("depth",4);break;case "hash":last.getJSONObject("anchor").getJSONObject(UnfulfilledGoal073.KEY).put("goal_sha","f".repeat(64));break;case "project":last.getJSONObject("anchor").getJSONObject(UnfulfilledGoal073.KEY).put("project","foreign");break;case "gap":m.remove(2);break;case "new":m.put(new JSONObject().put("role","user").put("content","inny temat"));break;}
   ok(GeometryGoalBinding073.read(m,owner)==null,"held "+change);
  }
  ok(GeometryGoalBinding073.read(history("zrób model 3d, hasło: QA syntetyczny wpis",owner),owner)==null,"private hold");ok(h.toString().equals(exact),"history exact unchanged");System.out.println("PASS exact current goal binding/restart/followup, old owner/foreign/clear/reset/tampered archive+URL+image/reply/depth/hash/project/gap/new/private all held; no history write or run authority");
 }
}
