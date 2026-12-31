package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.util.*;import java.util.zip.*;import java.nio.charset.StandardCharsets;import java.math.BigDecimal;import org.json.*;
/** Generic bounded typed dataflow source. No shell/eval/model-generated Java. */
final class FlowProgram070{
 static final String KIND="flow_program070",SHA="806cf83360817a2d9a47a3089fa50b89f068955b335fe869495ab53582f4c61e",BAD="Nie potwierdziłem bezpiecznego grafu programu.";
 static final Set<String> TEMPLATE=new TreeSet<>(Arrays.asList("runtime.js","head.txt","src/pl/bob/flow/FlowActivity.java","README.txt"));
 static final Set<String> NAMES=new TreeSet<>(Arrays.asList("AndroidManifest.xml","README.txt","src/pl/bob/flow/FlowActivity.java","assets/goal.json","assets/app.html"));
 static final Set<String> DENY=new HashSet<>(Arrays.asList("eval","script","alert","window","document","function","fetch","haslo","token","password","secret","constructor","prototype","__proto__"));
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String text(JSONObject n,String k)throws Exception{Object v=n.opt(k);need(v instanceof String);return (String)v;}
 static String label(Object v)throws Exception{need(v instanceof String);String s=(String)v;need(s.matches("[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż .,()_%/-]{0,63}")&&s.equals(s.trim())&&!PersonalMemory.sensitive(s)&&ProjectReadPolicy.scrub(s).equals(s));return s;}
 static BigDecimal number(Object v)throws Exception{need(v instanceof String&&((String)v).matches("-?[0-9]{1,12}(?:\\.[0-9]{1,6})?"));return new BigDecimal((String)v);}
 static List<String> names(JSONArray a)throws Exception{List<String> r=new ArrayList<>();for(int i=0;i<a.length();i++){need(a.get(i) instanceof String);r.add(a.getString(i));}return r;}
 static void visit(String k,Map<String,List<String>> deps,Set<String> seen){if(seen.add(k))for(String d:deps.get(k))visit(d,deps,seen);}
 static JSONObject compile(JSONObject goal)throws Exception{
  need(GoalContract068.keys(goal,"platform","network","title","nodes","outputs")&&"offline_browser".equals(goal.opt("platform"))&&"none".equals(goal.opt("network"))&&GoalContract068.bounded(goal,8500));
  String title=label(goal.opt("title"));JSONArray nodes=goal.getJSONArray("nodes"),outputs=goal.getJSONArray("outputs");need(nodes.length()>=1&&nodes.length()<=18&&outputs.length()>=1&&outputs.length()<=8);
  Map<String,JSONObject> by=new TreeMap<>();Map<String,String> types=new HashMap<>();Map<String,List<String>> deps=new HashMap<>();int inputs=0;
  for(int z=0;z<nodes.length();z++){
   JSONObject n=nodes.getJSONObject(z);String id=text(n,"id"),op=text(n,"op");need(id.matches("[a-z][a-z0-9_]{0,20}")&&!DENY.contains(id)&&!by.containsKey(id));
   if("number".equals(op)&&GoalContract068.keys(n,"id","op","label","min","max","integer")){
    label(n.opt("label"));need(n.opt("integer") instanceof Boolean&&number(n.opt("min")).compareTo(number(n.opt("max")))<=0);inputs++;by.put(id,new JSONObject(n.toString()));types.put(id,"number");deps.put(id,Collections.emptyList());
   }else if("formula".equals(op)&&GoalContract068.keys(n,"id","op","expression")){
    JSONObject p=NativeCalc069.parse(text(n,"expression"));deps.put(id,names(p.getJSONArray("names")));types.put(id,"number");by.put(id,new JSONObject().put("id",id).put("op",op).put("names",p.getJSONArray("names")).put("ops",p.getJSONArray("ops")));
   }else if("compare".equals(op)&&GoalContract068.keys(n,"id","op","left","right","relation")){
    need(Arrays.asList("gte","lte","gt","lt","eq").contains(text(n,"relation")));deps.put(id,Arrays.asList(text(n,"left"),text(n,"right")));types.put(id,"boolean");by.put(id,new JSONObject(n.toString()));
   }else if("select".equals(op)&&GoalContract068.keys(n,"id","op","condition","yes","no")){
    label(n.opt("yes"));label(n.opt("no"));deps.put(id,Arrays.asList(text(n,"condition")));types.put(id,"text");by.put(id,new JSONObject(n.toString()));
   }else throw new IOException(BAD);
  }
  need(inputs>=1&&inputs<=6);
  for(String id:by.keySet()){String expected="select".equals(by.get(id).getString("op"))?"boolean":"number";for(String d:deps.get(id))need(!d.equals(id)&&expected.equals(types.get(d)));}
  JSONArray order=new JSONArray();Set<String> done=new HashSet<>();
  while(done.size()<by.size()){
   List<String> available=new ArrayList<>();for(String id:by.keySet())if(!done.contains(id)&&done.containsAll(deps.get(id)))available.add(id);need(!available.isEmpty());
   for(String id:available){order.put(by.get(id));done.add(id);}
  }
  Set<String> seen=new HashSet<>(),reachable=new HashSet<>();JSONArray out=new JSONArray();
  for(int i=0;i<outputs.length();i++){JSONObject o=outputs.getJSONObject(i);need(GoalContract068.keys(o,"ref","label"));String ref=text(o,"ref");need(by.containsKey(ref)&&seen.add(ref));label(o.opt("label"));visit(ref,deps,reachable);out.put(new JSONObject(o.toString()));}
  need(reachable.equals(by.keySet()));return new JSONObject().put("title",title).put("nodes",order).put("outputs",out);
 }
 static String ascii(String s){StringBuilder b=new StringBuilder();for(int i=0;i<s.length();i++){char ch=s.charAt(i);if(ch>=127||ch=='<'||ch=='>'||ch=='&')b.append(String.format(Locale.ROOT,"\\u%04x",(int)ch));else b.append(ch);}return b.toString();}
 static Map<String,byte[]> template(byte[] raw)throws Exception{need(SHA.equals(ArtifactPhoto.sha(raw)));return NativeForm069.unzip(raw,TEMPLATE);}
 static byte[] readTemplate(Context ctx)throws Exception{try(InputStream in=ctx.getAssets().open("flow-program-template070.zip")){return ArtifactPhoto.readBounded(in,65536);}}
 static String packageName(JSONObject goal)throws Exception{compile(goal);return "pl.bob.flow.f"+GoalContract068.digest(goal).substring(0,12);}
 static byte[] manifest(JSONObject goal)throws Exception{
  return ("<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\""+packageName(goal)+"\" android:versionCode=\"1\" android:versionName=\"1.0\"><uses-sdk android:minSdkVersion=\"28\" android:targetSdkVersion=\"35\"/><application android:label=\"Bob Program\" android:theme=\"@android:style/Theme.Material.Light.NoActionBar\" android:allowBackup=\"false\" android:usesCleartextTraffic=\"false\"><activity android:name=\"pl.bob.flow.FlowActivity\" android:exported=\"true\"><intent-filter><action android:name=\"android.intent.action.MAIN\"/><category android:name=\"android.intent.category.LAUNCHER\"/></intent-filter></activity></application></manifest>\n").getBytes(StandardCharsets.UTF_8);
 }
 static Map<String,byte[]> members(byte[] tpl,JSONObject goal)throws Exception{
  JSONObject spec=compile(goal);Map<String,byte[]> t=template(tpl);byte[] runtime=t.get("runtime.js");String hash=Base64.getEncoder().encodeToString(java.security.MessageDigest.getInstance("SHA-256").digest(runtime));
  String head=new String(t.get("head.txt"),StandardCharsets.UTF_8).replace("__CSP__",hash).replace("__TITLE__",spec.getString("title")).replace("__SPEC__",ascii(GoalContract068.canonical(spec)));
  ByteArrayOutputStream html=new ByteArrayOutputStream();html.write(head.getBytes(StandardCharsets.UTF_8));html.write(runtime);html.write("</script></body></html>\n".getBytes(StandardCharsets.UTF_8));
  Map<String,byte[]> out=new TreeMap<>();out.put("AndroidManifest.xml",manifest(goal));out.put("README.txt",t.get("README.txt"));out.put("src/pl/bob/flow/FlowActivity.java",t.get("src/pl/bob/flow/FlowActivity.java"));out.put("assets/goal.json",GoalContract068.canonical(goal).getBytes(StandardCharsets.UTF_8));out.put("assets/app.html",html.toByteArray());return out;
 }
 static byte[] source(byte[] tpl,JSONObject goal)throws Exception{
  Map<String,byte[]> data=members(tpl,goal);ByteArrayOutputStream out=new ByteArrayOutputStream();
  try(ZipOutputStream zip=new ZipOutputStream(out)){for(Map.Entry<String,byte[]> e:data.entrySet()){ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);zip.putNextEntry(item);zip.write(e.getValue());zip.closeEntry();}}
  byte[] raw=out.toByteArray();need(verifySource(tpl,raw));return raw;
 }
 static byte[] source(Context ctx,JSONObject goal)throws Exception{return source(readTemplate(ctx),goal);}
 static boolean verifySource(byte[] tpl,byte[] raw){
  try{Map<String,byte[]> actual=NativeForm069.unzip(raw,NAMES);JSONObject goal=new JSONObject(new String(actual.get("assets/goal.json"),StandardCharsets.UTF_8));Map<String,byte[]> expected=members(tpl,goal);for(String n:NAMES)if(!Arrays.equals(actual.get(n),expected.get(n)))return false;return true;}catch(Exception e){return false;}
 }
 static boolean verifySource(Context ctx,byte[] raw){try{return verifySource(readTemplate(ctx),raw);}catch(Exception e){return false;}}
 static JSONObject goal(Context ctx,byte[] raw)throws Exception{need(verifySource(ctx,raw));return new JSONObject(new String(NativeForm069.unzip(raw,NAMES).get("assets/goal.json"),StandardCharsets.UTF_8));}
 static JSONObject anchor(byte[] raw)throws Exception{String h=ArtifactPhoto.sha(raw);return new JSONObject().put("kind",KIND).put("source_sha",h).put("archive_sha",h).put("build_state","source_ready");}
 static boolean verified(Context ctx,byte[] raw,JSONObject a){try{return GoalContract068.keys(a,"kind","source_sha","archive_sha","build_state")&&KIND.equals(a.opt("kind"))&&"source_ready".equals(a.opt("build_state"))&&ArtifactPhoto.sha(raw).equals(a.opt("source_sha"))&&ArtifactPhoto.sha(raw).equals(a.opt("archive_sha"))&&verifySource(ctx,raw);}catch(Exception e){return false;}}
 static String message(JSONObject goal)throws Exception{return "Przygotowałem zweryfikowane źródła programu Android i HTML (ZIP). "+compile(goal).getString("title")+". Obliczenia, porównania i wyniki lokalnie; nie zapisuję danych. To źródła, nie APK.";}
 static String buildUnavailable(){return "Źródła ZIP są gotowe. Na tym urządzeniu nie potwierdziłem lokalnego Android SDK/JDK, więc nie powstał APK. Niczego nie wysłałem ani nie zainstalowałem.";}
}
