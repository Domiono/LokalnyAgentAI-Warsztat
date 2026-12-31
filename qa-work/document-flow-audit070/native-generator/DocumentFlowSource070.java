package pl.localagent.ai;
import android.content.Context;import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import java.util.zip.*;import org.json.*;
/** HOLD Android host source parity for typed document apps; no model dispatch/build/install. */
final class DocumentFlowSource070 {
 static final String KIND="document_flow070",SHA="f96bb1d4b7b01f692e9c4fd43c889f153f14e405caca2e9bb631f087ec6f113f";
 static final Set<String> TEMPLATE=new TreeSet<>(Arrays.asList("src/pl/bob/docxviewer/DocxReader.java","src/pl/localagent/ai/CsvCheck053.java","src/pl/localagent/ai/DocumentFlow.java","src/pl/localagent/ai/DocumentFlowActivity.java"));
 static final Set<String> NAMES=new TreeSet<>();static{NAMES.addAll(TEMPLATE);NAMES.addAll(Arrays.asList("AndroidManifest.xml","assets/goal.json","README.txt"));}
 static byte[] text(String s){return s.getBytes(StandardCharsets.UTF_8);}
 static String packageName(JSONObject goal)throws Exception{DocumentFlow.compile(goal);return "pl.bob.document.f"+GoalContract068.digest(goal).substring(0,12);}
 static byte[] manifest(JSONObject goal)throws Exception{return text("<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\""+packageName(goal)+"\" android:versionCode=\"1\" android:versionName=\"1.0\"><uses-sdk android:minSdkVersion=\"28\" android:targetSdkVersion=\"35\"/><application android:label=\"Bob Dokumenty\" android:theme=\"@android:style/Theme.Material.Light.NoActionBar\" android:allowBackup=\"false\" android:usesCleartextTraffic=\"false\"><activity android:name=\"pl.localagent.ai.DocumentFlowActivity\" android:exported=\"true\"><intent-filter><action android:name=\"android.intent.action.MAIN\"/><category android:name=\"android.intent.category.LAUNCHER\"/></intent-filter></activity></application></manifest>\n");}
 static String describe(JSONObject goal)throws Exception{
  DocumentFlow.compile(goal);JSONArray ns=goal.getJSONArray("nodes"),os=goal.getJSONArray("outputs");Map<String,String> labels=new HashMap<>();
  List<String> lines=new ArrayList<>(Arrays.asList(goal.getString("title"),"Tylko wybrane w systemie lokalne pliki; bez internetu. Eksport to osobny zapis nowego pustego pliku w Pamięci wewnętrznej; wejścia muszą być niepuste i z tej samej pamięci."));
  for(int j=0;j<ns.length();j++){
   JSONObject n=ns.getJSONObject(j);String i=n.getString("id"),op=n.getString("op"),v;
   if("file".equals(op)){String f=n.getString("format");v="Otwórz "+n.getString("label")+" ("+f+("csv".equals(f)?", separator "+n.getString("separator"):"")+")";}
   else{v=labels.get(n.getString("input"));
    switch(op){
     case "lines":v="Wiersze tekstu z "+v;break;
     case "filter_lines":case "where":v="Filtr "+v+("where".equals(op)?" kolumna "+n.getString("column"):"")+", "+n.getString("match")+": „"+n.getString("literal")+"”"+(n.getBoolean("case_sensitive")?" (wielkość liter)":" (bez rozróżnienia wielkości liter)");break;
     case "columns":JSONArray a=n.getJSONArray("columns");List<String> names=new ArrayList<>();for(int k=0;k<a.length();k++)names.add(a.getString(k));v="Kolumny "+String.join(", ",names)+" z "+v;break;
     case "take":v="Pierwsze "+n.getInt("limit")+" z "+v;break;
     case "count":v="Policz pozycje z "+v;break;
     case "join":v="Połącz tekst z "+v+" ("+n.getString("separator")+")";break;
     default:throw new IOException();
    }
   }labels.put(i,v);
  }
  for(int j=0;j<os.length();j++){JSONObject o=os.getJSONObject(j);String exp=o.getString("export");lines.add(o.getString("label")+": "+labels.get(o.getString("ref"))+("none".equals(exp)?"":"; osobny zapis "+exp.toUpperCase(Locale.ROOT)));}
  return String.join("\n",lines);
 }
 static Map<String,byte[]> members(byte[] tpl,JSONObject goal)throws Exception{
  DocumentFlow.compile(goal);DocumentFlow.need(SHA.equals(ArtifactPhoto.sha(tpl)));
  Map<String,byte[]> out=NativeForm069.unzip(tpl,TEMPLATE);
  out.put("AndroidManifest.xml",manifest(goal));out.put("assets/goal.json",text(GoalContract068.canonical(goal)));
  out.put("README.txt",text(describe(goal)+"\nŹródła, nie APK. DOCX tylko treść, bez obrazów/układu. Odczyt lokalnych Pobranych możliwy, eksport tylko z wejść w Pamięci wewnętrznej i do nowego pustego pliku. CSV: jednoznaczne nagłówki, jawny separator, formuły nie są wykonywane; eksport komórek formuł zabezpiecza je apostrofem.\n"));
  return out;
 }
 static byte[] source(byte[] tpl,JSONObject goal)throws Exception{
  Map<String,byte[]> data=members(tpl,goal);ByteArrayOutputStream out=new ByteArrayOutputStream();
  try(ZipOutputStream zip=new ZipOutputStream(out)){for(Map.Entry<String,byte[]> e:data.entrySet()){ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);zip.putNextEntry(item);zip.write(e.getValue());zip.closeEntry();}}
  byte[] raw=out.toByteArray();DocumentFlow.need(verifySource(tpl,raw));return raw;
 }
 static byte[] source(Context ctx,JSONObject goal)throws Exception{try(InputStream in=ctx.getAssets().open("document-flow-template070.zip")){return source(ArtifactPhoto.readBounded(in,65536),goal);}}
 static boolean verifySource(byte[] tpl,byte[] raw){
  try{Map<String,byte[]> actual=NativeForm069.unzip(raw,NAMES);JSONObject goal=new JSONObject(new String(actual.get("assets/goal.json"),StandardCharsets.UTF_8));Map<String,byte[]> expected=members(tpl,goal);for(String n:NAMES)if(!Arrays.equals(actual.get(n),expected.get(n)))return false;return true;}catch(Exception e){return false;}
 }
}
