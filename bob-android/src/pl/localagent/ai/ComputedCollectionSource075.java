package pl.localagent.ai;
import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import java.util.zip.*;import org.json.*;
/** Source-only provider for explicit computed-record plans. Existing calculator and collection validation. */
final class ComputedCollectionSource075 {
 static final String KIND="computed_collection075",SHA="f409575f819618160677d3c5173eb0f4a0b4c3f29fd1cb5222771be0eb9f9c23";
 static final Set<String> TEMPLATE=new TreeSet<>(Arrays.asList("src/pl/bob/form/FormRules.java","src/pl/bob/collection/CollectionRules.java","src/pl/bob/collection/CollectionActivity.java","src/pl/bob/calc/CalcRules.java"));
 static final Set<String> NAMES=new TreeSet<>();static{NAMES.addAll(TEMPLATE);NAMES.addAll(Arrays.asList("AndroidManifest.xml","assets/goal.json","plan.json","README.txt"));}
 static final class Compiled{final JSONObject base,runtime;Compiled(JSONObject b,JSONObject r){base=b;runtime=r;}}
 static void need(boolean b)throws Exception{DocumentFlow.need(b);}
 static String id(Object x)throws Exception{need(x instanceof String&&((String)x).matches("[a-z][a-z0-9_]{0,20}")&&!"records".equals(x));return (String)x;}
 static Compiled compile(JSONObject input)throws Exception{
  need(DocumentFlow.keys(input,"platform","network","title","fields","computed","parameters","nodes","outputs")&&"android_records".equals(input.opt("platform"))&&"none".equals(input.opt("network"))&&GoalContract068.canonical(input).getBytes(StandardCharsets.UTF_8).length<=8192);
  JSONObject base=new JSONObject(input.toString()),runtime=new JSONObject(input.toString());JSONArray cs=base.getJSONArray("computed"),fields=base.getJSONArray("fields"),derived=new JSONArray();base.remove("computed");
  need(fields.length()>=1&&cs.length()>=1&&cs.length()<=4&&fields.length()+cs.length()<=8);Map<String,String> available=new LinkedHashMap<>();
  for(int j=0;j<fields.length();j++){JSONObject f=fields.getJSONObject(j);String k=id(f.get("id"));need(DocumentFlow.keys(f,"id","label","type")&&available.put(k,f.getString("type"))==null);}
  for(int j=0;j<cs.length();j++){
   JSONObject c=cs.getJSONObject(j);need(DocumentFlow.keys(c,"id","label","formula")&&c.get("label") instanceof String&&c.get("formula") instanceof String);String k=id(c.get("id")),label=c.getString("label"),formula=c.getString("formula");need(!available.containsKey(k));CollectionSource071.label(label);ProgramBackend071.text(formula);
   JSONObject p=NativeCalc069.parse(formula);JSONArray ns=p.getJSONArray("names"),ops=p.getJSONArray("ops");need(ns.length()>=1&&ns.length()<=6&&ops.length()>=3&&ops.length()<=31);
   for(int a=0;a<ns.length();a++)need("liczba".equals(available.get(ns.getString(a))));
   available.put(k,"liczba");fields.put(new JSONObject().put("id",k).put("label",label).put("type","liczba"));derived.put(new JSONObject().put("id",k).put("label",label).put("names",ns).put("ops",ops));
  }
  runtime.put("computed",derived);CollectionSource071.compile(base);need(GoalContract068.canonical(base).getBytes(StandardCharsets.UTF_8).length<=8192&&GoalContract068.canonical(runtime).getBytes(StandardCharsets.UTF_8).length<=8192);return new Compiled(base,runtime);
 }
 static String packageName(JSONObject g)throws Exception{compile(g);return "pl.bob.collection.f"+GoalContract068.digest(g).substring(0,12);}
 static byte[] text(String s){return s.getBytes(StandardCharsets.UTF_8);}
 static String preview(JSONObject g)throws Exception{
  Compiled plan=compile(g);List<String> rows=new ArrayList<>(),labels=new ArrayList<>();Map<String,String> fields=new HashMap<>();JSONArray fs=g.getJSONArray("fields"),cs=plan.runtime.getJSONArray("computed");
  for(int j=0;j<fs.length();j++){JSONObject f=fs.getJSONObject(j);fields.put(f.getString("id"),f.getString("label"));labels.add(f.getString("label")+" ("+f.getString("type")+")");}
  rows.add(g.getString("title"));rows.add("Wpisy lokalne: "+String.join(", ",labels));rows.add("Wyliczane zawsze, nie wpisywane i nie zapisywane jako osobne dane:");
  for(int j=0;j<cs.length();j++){JSONObject c=cs.getJSONObject(j);JSONArray ns=c.getJSONArray("names"),ops=c.getJSONArray("ops");Deque<String> stack=new ArrayDeque<>();for(int a=0;a<ops.length();a++){JSONArray o=ops.getJSONArray(a);String k=o.getString(0),v=o.getString(1);if("v".equals(k))stack.push(fields.get(ns.getString(Integer.parseInt(v))));else if("n".equals(k))stack.push(v);else{String b=stack.pop(),z=stack.pop();stack.push("("+z+" "+v+" "+b+")");}}need(stack.size()==1);rows.add(c.getString("label")+" = "+stack.pop());fields.put(c.getString("id"),c.getString("label"));}
  rows.add("Do sześciu miejsc po przecinku na każdym kroku. Błędny wynik (np. dzielenie przez zero) blokuje wpis. Bez zmiany istniejących danych.");String[] old=CollectionSource071.preview(plan.base).split("\n",-1);rows.addAll(Arrays.asList(old).subList(3,old.length));return String.join("\n",rows)+"\n";
 }
 static Map<String,byte[]> members(byte[] tpl,JSONObject g)throws Exception{
  Compiled plan=compile(g);need(SHA.equals(ArtifactPhoto.sha(tpl)));Map<String,byte[]> out=NativeForm069.unzip(tpl,TEMPLATE);
  out.put("AndroidManifest.xml",CollectionSource071.manifestFor(packageName(g)));out.put("assets/goal.json",text(GoalContract068.canonical(plan.runtime)));out.put("plan.json",text(GoalContract068.canonical(g)));out.put("README.txt",text(preview(g)));return out;
 }
 static byte[] source(byte[] tpl,JSONObject g)throws Exception{Map<String,byte[]> data=members(tpl,g);ByteArrayOutputStream o=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(o)){for(Map.Entry<String,byte[]> e:data.entrySet()){ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);z.putNextEntry(item);z.write(e.getValue());z.closeEntry();}}byte[] raw=o.toByteArray();need(verifySource(tpl,raw));return raw;}
 static JSONObject goal(byte[] tpl,byte[] raw)throws Exception{Map<String,byte[]> actual=NativeForm069.unzip(raw,NAMES);JSONObject g=new JSONObject(new String(actual.get("plan.json"),StandardCharsets.UTF_8));Map<String,byte[]> expected=members(tpl,g);for(String n:NAMES)need(Arrays.equals(actual.get(n),expected.get(n)));return g;}
 static boolean verifySource(byte[] tpl,byte[] raw){try{goal(tpl,raw);return true;}catch(Exception e){return false;}}
}
