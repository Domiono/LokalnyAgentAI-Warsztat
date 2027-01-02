package pl.localagent.ai;
import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import java.util.zip.*;import org.json.*;import pl.bob.collection.CollectionRules;
/** Source-only collection graph provider; exact independently tested template. */
final class CollectionSource071 {
 static final String KIND="collection_flow071",SHA="8d9c2a3c28b5c2315cd3e192554f8f231fc6be9928844d5ba04380df4947a0b6";
 static final Set<String> TEMPLATE=new TreeSet<>(Arrays.asList("src/pl/bob/form/FormRules.java","src/pl/bob/collection/CollectionRules.java","src/pl/bob/collection/CollectionActivity.java"));
 static final Set<String> NAMES=new TreeSet<>();static{NAMES.addAll(TEMPLATE);NAMES.addAll(Arrays.asList("AndroidManifest.xml","assets/goal.json","README.txt"));}
 static void label(String s)throws Exception{ProgramBackend071.text(s);DocumentFlow.need(!s.contains("  ")&&!NaturalChat.fold(s).matches(".*(?:secret|token|password|haslo|pesel|credential|private.key).*"));}
 static void compile(JSONObject g)throws Exception{CollectionRules.compile(g);label(g.getString("title"));for(String k:new String[]{"fields","parameters","outputs"}){JSONArray a=g.getJSONArray(k);for(int j=0;j<a.length();j++)label(a.getJSONObject(j).getString("label"));}}
 static String packageName(JSONObject g)throws Exception{compile(g);return "pl.bob.collection.f"+GoalContract068.digest(g).substring(0,12);}
 static byte[] text(String s){return s.getBytes(StandardCharsets.UTF_8);}
 static String preview(JSONObject g)throws Exception{
  compile(g);Map<String,String> fields=new HashMap<>(),params=new HashMap<>(),labels=new HashMap<>();labels.put("records","zapisane wpisy");List<String> fs=new ArrayList<>(),ps=new ArrayList<>();
  JSONArray fa=g.getJSONArray("fields"),pa=g.getJSONArray("parameters"),ns=g.getJSONArray("nodes"),os=g.getJSONArray("outputs");
  for(int j=0;j<fa.length();j++){JSONObject f=fa.getJSONObject(j);fields.put(f.getString("id"),f.getString("label"));fs.add(f.getString("label")+" ("+f.getString("type")+")");}
  for(int j=0;j<pa.length();j++){JSONObject f=pa.getJSONObject(j);params.put(f.getString("id"),f.getString("label"));ps.add(f.getString("label")+" ("+f.getString("type")+")");}
  List<String> rows=new ArrayList<>(Arrays.asList(g.getString("title"),"Nowe wpisy lokalne (maksymalnie 1000). Nie edytuje ani nie usuwa zapisanych wpisów.","Pola: "+String.join(", ",fs),"Parametry widoków: "+String.join(", ",ps)));
  Map<String,String> rel=new HashMap<>();rel.put("eq","równa się");rel.put("contains","zawiera (bez rozróżnienia liter)");rel.put("gte","≥");rel.put("lte","≤");rel.put("gt",">");rel.put("lt","<");
  for(int j=0;j<ns.length();j++){JSONObject n=ns.getJSONObject(j);String id=n.getString("id"),op=n.getString("op"),s=labels.get(n.getString("input")),d;
   switch(op){
    case "where":d="Filtruj "+s+": "+fields.get(n.getString("field"))+" "+rel.get(n.getString("relation"))+" parametrowi "+params.get(n.getString("parameter"));break;
    case "sort":d="Sortuj "+s+" według "+fields.get(n.getString("field"))+("asc".equals(n.getString("direction"))?" rosnąco":" malejąco");break;
    case "columns":{JSONArray a=n.getJSONArray("fields");List<String> x=new ArrayList<>();for(int k=0;k<a.length();k++)x.add(fields.get(a.getString(k)));d="Wybierz kolumny "+String.join(", ",x)+" z "+s;break;}
    case "take":d="Weź pierwsze "+n.getInt("limit")+" z "+s;break;
    case "sum":d="Zsumuj "+fields.get(n.getString("field"))+" z "+s;break;
    case "count":d="Policz pozycje z "+s;break;
    default:throw new IOException();
   }rows.add(id+": "+d);labels.put(id,"kroku "+id);
  }
  for(int j=0;j<os.length();j++){JSONObject o=os.getJSONObject(j);String e=o.getString("export");rows.add("Wynik "+o.getString("label")+": "+labels.get(o.getString("ref"))+("none".equals(e)?"; podgląd":"; osobny zapis "+e.toUpperCase(Locale.ROOT)));}
  return String.join("\n",rows)+"\nBez internetu. Eksport nowego lokalnego pliku; formuły CSV neutralizowane. To źródła, nie APK.";
 }
 static byte[] manifestFor(String packageName){return text("<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\""+packageName+"\" android:versionCode=\"1\" android:versionName=\"1.0\"><uses-sdk android:minSdkVersion=\"28\" android:targetSdkVersion=\"35\"/><application android:label=\"Bob Rejestr\" android:theme=\"@android:style/Theme.Material.Light.NoActionBar\" android:allowBackup=\"false\" android:usesCleartextTraffic=\"false\"><activity android:name=\"pl.bob.collection.CollectionActivity\" android:exported=\"true\"><intent-filter><action android:name=\"android.intent.action.MAIN\"/><category android:name=\"android.intent.category.LAUNCHER\"/></intent-filter></activity></application></manifest>\n");}
 static Map<String,byte[]> members(byte[] tpl,JSONObject g)throws Exception{
  compile(g);DocumentFlow.need(SHA.equals(ArtifactPhoto.sha(tpl)));Map<String,byte[]> out=NativeForm069.unzip(tpl,TEMPLATE);
  out.put("AndroidManifest.xml",manifestFor(packageName(g)));
  out.put("assets/goal.json",text(GoalContract068.canonical(g)));out.put("README.txt",text(preview(g)+"\n"));return out;
 }
 static byte[] source(byte[] tpl,JSONObject g)throws Exception{Map<String,byte[]> data=members(tpl,g);ByteArrayOutputStream o=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(o)){for(Map.Entry<String,byte[]> e:data.entrySet()){ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);z.putNextEntry(item);z.write(e.getValue());z.closeEntry();}}byte[] raw=o.toByteArray();DocumentFlow.need(verifySource(tpl,raw));return raw;}
 static boolean verifySource(byte[] tpl,byte[] raw){try{Map<String,byte[]> actual=NativeForm069.unzip(raw,NAMES);JSONObject g=new JSONObject(new String(actual.get("assets/goal.json"),StandardCharsets.UTF_8));Map<String,byte[]> expected=members(tpl,g);for(String n:NAMES)if(!Arrays.equals(actual.get(n),expected.get(n)))return false;return true;}catch(Exception e){return false;}}
}
