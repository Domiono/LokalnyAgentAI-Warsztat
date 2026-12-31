package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.util.*;import java.util.zip.*;import java.nio.charset.StandardCharsets;import org.json.*;
/** Generate only fixed audited source and a validated named presets. */
final class NativeTimer069{
 static final String KIND="native_timer069",SHA="68b50bc3fdd56e83a75c0a2a9b88b0f6331aaf3443693fdfe598cb08d2dac5d8",BAD="Nie potwierdziłem nastaw. Podaj do ośmiu różnych nazw i czasy od 1 sekundy do 24 godzin. Niczego nie zbudowałem.";
 static final Set<String> STATIC=new TreeSet<>(Arrays.asList("README.txt","src/pl/bob/timer/TimerActivity.java","src/pl/bob/timer/TimerRules.java")),NAMES=new TreeSet<>(STATIC);
 static{NAMES.add("AndroidManifest.xml");NAMES.add("assets/spec.json");}
 static JSONArray checked(JSONArray spec)throws Exception{
  if(spec==null||spec.length()>8)throw new IOException(BAD);
  JSONArray out=new JSONArray();Set<String> seen=new HashSet<>();
  for(int i=0;i<spec.length();i++){JSONObject p=spec.getJSONObject(i);Object sec=p.opt("seconds"),l=p.opt("label");if(p.length()!=2||!(sec instanceof Integer)||!(l instanceof String))throw new IOException(BAD);
   int n=(Integer)sec;String label=(String)l,key=label.toLowerCase(Locale.ROOT);
   if(n<1||n>86400||!label.matches("[A-Za-z0-9ąćęłńóśźżĄĆĘŁŃÓŚŹŻ][A-Za-z0-9ąćęłńóśźżĄĆĘŁŃÓŚŹŻ _-]{0,47}")||!label.equals(label.trim())||key.equals("stoper")||!seen.add(key))throw new IOException(BAD);
   out.put(new JSONObject().put("label",label).put("seconds",n));
  }return out;
 }
 static byte[] schema(JSONArray spec)throws Exception{return checked(spec).toString().replace("\\/","/").getBytes(StandardCharsets.UTF_8);}
 static String packageName(JSONArray spec)throws Exception{return "pl.bob.timer.f"+ArtifactPhoto.sha(schema(spec)).substring(0,12);}
 static byte[] manifest(JSONArray spec)throws Exception{
  return ("<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\""+packageName(spec)+"\" android:versionCode=\"1\" android:versionName=\"1.0\"><uses-sdk android:minSdkVersion=\"28\" android:targetSdkVersion=\"35\"/><application android:label=\"Bob Minutnik\" android:theme=\"@android:style/Theme.Material.Light.NoActionBar\" android:allowBackup=\"false\" android:usesCleartextTraffic=\"false\"><activity android:name=\"pl.bob.timer.TimerActivity\" android:exported=\"true\"><intent-filter><action android:name=\"android.intent.action.MAIN\"/><category android:name=\"android.intent.category.LAUNCHER\"/></intent-filter></activity></application></manifest>\n").getBytes(StandardCharsets.UTF_8);
 }
 static Map<String,byte[]> template(Context context)throws Exception{
  try(InputStream in=context.getAssets().open("native-timer-template069.zip")){byte[] raw=ArtifactPhoto.readBounded(in,65536);if(!SHA.equals(ArtifactPhoto.sha(raw)))throw new IOException(BAD);return NativeForm069.unzip(raw,STATIC);}
 }
 static byte[] source(Context context,JSONArray spec)throws Exception{
  Map<String,byte[]> data=template(context);data.put("AndroidManifest.xml",manifest(spec));data.put("assets/spec.json",schema(spec));
  ByteArrayOutputStream out=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(out)){for(Map.Entry<String,byte[]> e:data.entrySet()){ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);zip.putNextEntry(item);zip.write(e.getValue());zip.closeEntry();}}
  byte[] raw=out.toByteArray();if(!verifySource(context,raw))throw new IOException(BAD);return raw;
 }
 static boolean verifySource(Context context,byte[] raw){
  try{
   Map<String,byte[]> data=NativeForm069.unzip(raw,NAMES),fixed=template(context);JSONArray spec=checked(new JSONArray(new String(data.get("assets/spec.json"),StandardCharsets.UTF_8)));
   if(!Arrays.equals(data.get("assets/spec.json"),schema(spec))||!Arrays.equals(data.get("AndroidManifest.xml"),manifest(spec)))return false;
   for(String n:STATIC)if(!Arrays.equals(data.get(n),fixed.get(n)))return false;return true;
  }catch(Exception e){return false;}
 }
 static JSONArray presets(Context context,byte[] raw)throws Exception{if(!verifySource(context,raw))throw new IOException(BAD);return checked(new JSONArray(new String(NativeForm069.unzip(raw,NAMES).get("assets/spec.json"),StandardCharsets.UTF_8)));}
 static JSONObject anchor(byte[] raw)throws Exception{String h=ArtifactPhoto.sha(raw);return new JSONObject().put("kind",KIND).put("source_sha",h).put("archive_sha",h).put("build_state","source_ready");}
 static boolean verified(Context context,byte[] raw,JSONObject a){
  try{return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&"source_ready".equals(a.optString("build_state"))&&ArtifactPhoto.sha(raw).equals(a.optString("source_sha"))&&ArtifactPhoto.sha(raw).equals(a.optString("archive_sha"))&&verifySource(context,raw);}catch(Exception e){return false;}
 }
 static String message(JSONArray spec)throws Exception{List<String> labels=new ArrayList<>();for(int i=0;i<checked(spec).length();i++){JSONObject p=spec.getJSONObject(i);labels.add(p.getString("label")+" — "+p.getInt("seconds")+" s");}return "Przygotowałem źródła minutnika i stopera Android (ZIP). Nastawy: "+(labels.isEmpty()?"tylko stoper":String.join(", ",labels))+". Start, pauza, wznowienie, reset i lokalne przywracanie po restarcie procesu. Bez alarmu w tle. To źródła, nie APK.";}
 static String buildUnavailable(){return "Źródła minutnika ZIP są gotowe. Na telefonie nie potwierdziłem Android SDK/JDK, więc nie powstał APK. Nie wysłałem ani nie zainstalowałem programu.";}
}
