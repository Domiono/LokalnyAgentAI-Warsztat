package pl.localagent.ai;
import java.util.*;
import java.util.zip.DeflaterOutputStream;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class OfficialSymbolProbe070 {
 static void check(boolean b){if(!b)throw new AssertionError();}
 static byte[] inv(String... rows)throws Exception{
  ByteArrayOutputStream o=new ByteArrayOutputStream();o.write(("# Sphinx inventory version 2\n# Project: test\n# Version: 1\n# The remainder of this file is compressed using zlib.\n").getBytes(StandardCharsets.UTF_8));
  try(DeflaterOutputStream z=new DeflaterOutputStream(o)){z.write((String.join("\n",rows)+"\n").getBytes(StandardCharsets.UTF_8));}return o.toByteArray();
 }
 static final String P="https://docs.python.org/3/",G="https://docs.godotengine.org/en/stable/";
 public static void main(String[] args)throws Exception{
  byte[] py=inv("pathlib.PurePath py:class 1 library/pathlib.html#pathlib.PurePath -","bogus.PurePath py:class 1 https://invalid.example.org/poison.html#x -","itertools.pairwise py:function 1 library/itertools.html#itertools.pairwise -","doc std:doc 1 library/unrelated.html Other");
  byte[] gd=inv("classes/class_navigationagent3d std:doc 1 classes/class_navigationagent3d.html NavigationAgent3D","unrelated std:doc 1 classes/decoy.html Not related");
  check(OfficialDocs.select(OfficialDocs.parse(P,py),"python pathlib purepath").isEmpty());
  check(OfficialDocs.select(OfficialDocs.parse(G,gd),"godot navigationagent3d").isEmpty());
  String[] qs={"Jak działa Python pathlib PurePath?","Jak działa Godot NavigationAgent3D?","Jak działa Python itertools pairwise?"};
  String[] expected={P+"library/pathlib.html",G+"classes/class_navigationagent3d.html",P+"library/itertools.html"};
  for(int i=0;i<qs.length;i++){
   String q=qs[i],query=ResearchPolicy.query(q);check(query!=null);
   OfficialSymbolDiscovery070.Plan plan=new OfficialSymbolDiscovery070.Plan("public-fixture",1,1,q,query,"natural",true);
   List<String> got=new ArrayList<>();
   List<OfficialDocs.Row> rows=OfficialSymbolDiscovery070.discover(true,plan,sha->sha.equals(plan.sha),r->{got.add(r);return new PublicWeb.Inventory(r,r.equals(P)?py:gd);});
   check(rows.size()==1&&rows.get(0).url.equals(expected[i])&&got.size()==1);
   check(OfficialSymbolDiscovery070.discover(false,plan,sha->{throw new AssertionError();},r->{throw new AssertionError();}).isEmpty());
   try{OfficialSymbolDiscovery070.discover(true,plan,sha->false,r->{throw new AssertionError();});throw new AssertionError();}catch(IllegalArgumentException correct){}
   System.out.println("EXACT "+rows.get(0).url+"; legacy object lookup "+(i<2?"missed":"eligible only if other std anchor"));
  }
  try{new OfficialSymbolDiscovery070.Plan("fixture",1,1,"Jak działa mój Python pathlib PurePath?","python pathlib purepath","natural",true);throw new AssertionError();}catch(IllegalArgumentException correct){}
  byte[] tail=Arrays.copyOf(py,py.length+1);try{OfficialDocs.parse(P,tail,()->{},true);throw new AssertionError();}catch(IOException correct){}
  // Actual production public body parser + capture verifier. No snippet,
  // hidden/title/script keyword, or inventory label becomes source evidence.
  String url=expected[0],question=qs[0],query=ResearchPolicy.query(question);
  byte[] html=("<html><head><title>unseen requirement</title></head><body><main><p>PurePath has a captured illustrative declaration about path handling.</p><script>unseen requirement</script><p hidden>unseen requirement</p></main></body></html>").getBytes(StandardCharsets.UTF_8);
  PublicWeb.Page page=PublicWeb.extractDocument(url,html,"text/html");
  List<PublicCaptureBridge070.Criterion> criteria=Arrays.asList(new PublicCaptureBridge070.Criterion("c1","literal","PurePath"),new PublicCaptureBridge070.Criterion("c2","literal","unseen requirement"));
  PublicCaptureBridge070.Goal goal=new PublicCaptureBridge070.Goal("public-fixture",question,query,criteria,Collections.singletonList(url),true);
  byte[] key=new byte[32];Arrays.fill(key,(byte)120);JSONObject receipt=PublicCaptureBridge070.capture(key,goal,url,new PublicCaptureBridge070.Observation(url,"text/html",html,page.documentRows),1000L);
  check(PublicCaptureBridge070.validMac(key,receipt,false));JSONArray values=PublicCaptureBridge070.evaluate(goal,new JSONArray().put(receipt));
  check(values.getJSONObject(0).getString("state").equals("observed_context_only")&&values.getJSONObject(1).getString("state").equals("unknown"));
  check(values.getJSONObject(0).getJSONArray("evidence").getJSONObject(0).getString("url").equals(url));
  check(values.getJSONObject(1).getJSONArray("evidence").length()==0);
  System.out.println("PASS: actual body capture/MAC/exact URL/hidden unknown; no truth claim");
  System.out.println("PASS: object candidates and private/stale/disabled/tail guards");
 }
}
