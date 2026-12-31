package pl.localagent.ai;
import java.util.*;
import java.util.zip.DeflaterOutputStream;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
class TargetEvidenceProbe070 {
 static void check(boolean b){if(!b)throw new AssertionError();}
 interface Action{void run()throws Exception;}
 static void hold(Action x)throws Exception{try{x.run();throw new AssertionError("expected HOLD");}catch(IllegalArgumentException|IOException correct){}}
 static byte[] inv(String... rows)throws Exception{
  ByteArrayOutputStream o=new ByteArrayOutputStream();o.write(("# Sphinx inventory version 2\n# Project: test\n# Version: 1\n# The remainder of this file is compressed using zlib.\n").getBytes(StandardCharsets.UTF_8));try(DeflaterOutputStream z=new DeflaterOutputStream(o)){z.write((String.join("\n",rows)+"\n").getBytes(StandardCharsets.UTF_8));}return o.toByteArray();
 }
 static byte[] page(String s){return ("<html><head><title>unseen declaration</title></head><body><main>"+s+"</main></body></html>").getBytes(StandardCharsets.UTF_8);}
 static String before(){StringBuilder b=new StringBuilder();for(int i=0;i<380;i++)b.append("<p>Unrelated introductory paragraph number ").append(i).append(".</p>");return b.toString();}
 static final String P="https://docs.python.org/3/",G="https://docs.godotengine.org/en/stable/";
 static final byte[] KEY=new byte[32];static{Arrays.fill(KEY,(byte)120);}
 static PublicCaptureBridge070.Criterion lit(String id,String text){return new PublicCaptureBridge070.Criterion(id,"literal",text);}
 static TargetEvidence070.Plan plan(String q,List<PublicCaptureBridge070.Criterion> criteria,long gen){return new TargetEvidence070.Plan("public-fixture",1,gen,q,ResearchPolicy.query(q),"natural",criteria,true);}
 static JSONObject cap(TargetEvidence070.Plan p,String root,byte[] inv,TargetEvidence070.Target t,byte[] raw)throws Exception{return TargetEvidence070.capture(KEY,p,root,inv,t,t.url,raw,1000,sha->true,true);}
 static List<String> states(JSONObject receipt)throws Exception{JSONArray a=receipt.getJSONObject("body").getJSONArray("criteria");List<String> s=new ArrayList<>();for(int i=0;i<a.length();i++)s.add(a.getJSONObject(i).getString("state"));return s;}
 public static void main(String[] args)throws Exception{
  String q="Jak działa Python TaskGroup?";List<PublicCaptureBridge070.Criterion> c=Arrays.asList(lit("symbol","TaskGroup"),lit("meaning","joins child tasks"),lit("decoy","unseen declaration"));
  TargetEvidence070.Plan p=plan(q,c,1);
  byte[] index=inv("asyncio.TaskGroup py:class 1 library/asyncio-task.html#asyncio.TaskGroup -","evil.TaskGroup py:class 1 https://outside.example.org/poison.html#x -","asyncio.TaskGroupExtra py:class 1 irrelevant.html#different -");
  List<TargetEvidence070.Target> found=TargetEvidence070.targets(p,P,index,"TaskGroup");check(found.size()==1);TargetEvidence070.Target t=found.get(0);
  byte[] raw=page(before()+"<dl><dt id=\"asyncio.TaskGroup\">class asyncio.TaskGroup</dt><dd><p>The TaskGroup joins child tasks in this synthetic declaration.</p><script>unseen declaration</script><p hidden>unseen declaration</p></dd><dt id=\"other\">Other definition</dt><dd><p>unseen declaration appears outside target scope.</p></dd></dl>");
  check(PublicCaptureBridge070.rows(new String(raw,StandardCharsets.UTF_8)).stream().noneMatch(r->r.contains("TaskGroup")));
  JSONObject r=cap(p,P,index,t,raw);check(states(r).equals(Arrays.asList("observed_context_only","observed_context_only","unknown")));check(!r.getJSONObject("body").getBoolean("truth_verified"));
  JSONObject sr=r.getJSONObject("body").getJSONObject("source_receipt");check(PublicCaptureBridge070.validMac(KEY,sr,false));
  JSONObject source=sr.getJSONObject("body").getJSONArray("sources").getJSONObject(0);check(source.getString("raw_sha").equals(ArtifactPhoto.sha(raw))&&source.getString("url").equals(t.url));
  check(TargetEvidence070.verify(KEY,p,P,index,t,t.url,raw,r,1001,sha->true,true));
  check(!source.getJSONArray("rows").toString().contains("unseen declaration"));
  System.out.println("LATE "+source.getJSONArray("rows")+" receipt="+GoalContract068.digest(r));
  for(byte[] b:Arrays.asList(page("<p>TaskGroup joins child tasks</p>"),page("<section hidden id=\"asyncio.TaskGroup\"><p>TaskGroup joins child tasks</p></section>"),page("<section hidden id=\"asyncio.TaskGroup\"><p>decoy</p></section><section id=\"asyncio.TaskGroup\"><p>TaskGroup joins child tasks</p></section>")))hold(()->cap(p,P,index,t,b));
  String gq="Jak działa Godot NavigationMesh?";TargetEvidence070.Plan gp=plan(gq,Arrays.asList(lit("symbol","NavigationMesh"),lit("meaning","bakes geometry"),lit("decoy","unseen declaration")),2);
  byte[] gi=inv("classes/class_navigationmesh std:doc 1 classes/class_navigationmesh.html NavigationMesh");TargetEvidence070.Target gt=TargetEvidence070.targets(gp,G,gi,"NavigationMesh").get(0);
  byte[] gd=page(before()+"<h2>NavigationMeshExplorer (unrelated)</h2><p>unseen declaration</p><h2>NavigationMesh — reference</h2><p>NavigationMesh bakes geometry in this synthetic declaration.</p><h2>Other section</h2><p>unseen declaration</p>");
  JSONObject gr=cap(gp,G,gi,gt,gd);check(states(gr).equals(Arrays.asList("observed_context_only","observed_context_only","unknown")));System.out.println("GODOT="+GoalContract068.digest(gr));
  hold(()->TargetEvidence070.capture(KEY,p,P,index,t,t.url,raw,1000,s->false,true));hold(()->TargetEvidence070.capture(KEY,p,P,index,t,t.url,raw,1000,s->true,false));hold(()->TargetEvidence070.capture(KEY,p,P,index,t,"https://outside.example.org/",raw,1000,s->true,true));
  byte[] heading=page("<h2 id=\"asyncio.TaskGroup\">TaskGroup joins child tasks</h2><p>This body only has unrelated details.</p><h2>Other</h2><p>TaskGroup joins child tasks</p>");
  JSONObject hr=cap(p,P,index,t,heading);check(states(hr).equals(Arrays.asList("unknown","unknown","unknown")));System.out.println("HEADING="+GoalContract068.digest(hr));
  byte[] longScope=page("<section id=\"asyncio.TaskGroup\">"+before()+"<p>TaskGroup joins child tasks.</p></section>");
  JSONObject lr=cap(p,P,index,t,longScope);check(states(lr).get(1).equals("observed_context_only"));System.out.println("LONG="+GoalContract068.digest(lr));
  StringBuilder repeats=new StringBuilder();for(int i=0;i<40;i++)repeats.append("<p>TaskGroup example ").append(i).append(".</p>");
  byte[] many=page("<section id=\"asyncio.TaskGroup\">"+repeats+"<p>It joins child tasks in this synthetic declaration.</p></section>");
  JSONObject rr=cap(p,P,index,t,many);check(states(rr).equals(Arrays.asList("unknown_limited","observed_context_only","unknown")));System.out.println("MANY="+GoalContract068.digest(rr));
  JSONObject bad=new JSONObject(rr.toString());bad.getJSONObject("body").getJSONObject("target").put("fragment","other");hold(()->TargetEvidence070.verify(KEY,p,P,index,t,t.url,many,bad,1001,s->true,true));hold(()->TargetEvidence070.verify(KEY,p,P,index,t,t.url,many,rr,601000,s->true,true));
  TargetEvidence070.Plan mp=plan(q,Arrays.asList(new PublicCaptureBridge070.Criterion("mass","measure","TaskGroup weight is ","kg"," in example.")),1);TargetEvidence070.Target mt=TargetEvidence070.targets(mp,P,index,"TaskGroup").get(0);
  byte[] conflict=page("<p>TaskGroup weight is 90 kg in example.</p><section id=\"asyncio.TaskGroup\"><p>TaskGroup weight is 5 kg in example.</p><p hidden>TaskGroup weight is 20 kg in example.</p><p>TaskGroup weight is 7 kg in example.</p></section>");
  JSONObject cr=cap(mp,P,index,mt,conflict);check(states(cr).equals(Arrays.asList("conflicting_declarations")));System.out.println("CONFLICT="+GoalContract068.digest(cr));
  JSONArray ev=cr.getJSONObject("body").getJSONArray("criteria").getJSONObject(0).getJSONArray("evidence");check(ev.length()==2&&ev.getJSONObject(0).getString("context").contains("5 kg")&&ev.getJSONObject(1).getString("context").contains("7 kg"));
  System.out.println("PASS: 8 late target/body/scope/conflict/unknown/current/expiry gates; no network");
 }
}
