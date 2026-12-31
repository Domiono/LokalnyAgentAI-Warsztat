package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.util.*;import java.util.zip.*;import java.nio.charset.StandardCharsets;import org.json.*;
/** Generate source from audited code and validated field schema. No SDK/network/install on phone. */
final class NativeForm069 {
 static final String KIND="native_form069",SHA="2bb8e29439bc29f88d46fe66a4729a75169fdde1f9e702b65a09ef367a086806";
 static final Set<String> STATIC=new TreeSet<>(Arrays.asList("README.txt","src/pl/bob/form/FormActivity.java","src/pl/bob/form/FormRules.java")),NAMES=new TreeSet<>(STATIC);
 static{NAMES.add("AndroidManifest.xml");NAMES.add("assets/fields.json");}
 static final String BAD="Nie potwierdziłem pól formularza. Podaj od 1 do 8 nazw i rodzaj: tekst, liczba lub data. Niczego nie zbudowałem.";
 static JSONArray parse(String body)throws Exception{return FormApp064.parse(body);}
 static JSONArray checked(JSONArray fields)throws Exception{
  if(fields==null||fields.length()<1||fields.length()>8)throw new IOException(BAD);
  StringBuilder b=new StringBuilder();for(int i=0;i<fields.length();i++){JSONObject f=fields.getJSONObject(i);if(f.length()!=2||!(f.opt("label") instanceof String)||!(f.opt("type") instanceof String))throw new IOException(BAD);if(i>0)b.append(", ");b.append(f.getString("label")).append(" (").append(f.getString("type")).append(")");}
  JSONArray normalized=parse(b.toString());for(int i=0;i<fields.length();i++)if(!normalized.getJSONObject(i).getString("label").equals(fields.getJSONObject(i).getString("label"))||!normalized.getJSONObject(i).getString("type").equals(fields.getJSONObject(i).getString("type")))throw new IOException(BAD);return normalized;
 }
 static byte[] schema(JSONArray fields)throws Exception{return checked(fields).toString().getBytes(StandardCharsets.UTF_8);}
 static String packageName(JSONArray fields)throws Exception{return "pl.bob.form.f"+ArtifactPhoto.sha(schema(fields)).substring(0,12);}
 static byte[] manifest(JSONArray fields)throws Exception{
  return ("<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\""+packageName(fields)+"\" android:versionCode=\"1\" android:versionName=\"1.0\"><uses-sdk android:minSdkVersion=\"28\" android:targetSdkVersion=\"35\"/><application android:label=\"Bob Formularz\" android:theme=\"@android:style/Theme.Material.Light.NoActionBar\" android:allowBackup=\"false\" android:usesCleartextTraffic=\"false\"><activity android:name=\"pl.bob.form.FormActivity\" android:exported=\"true\"><intent-filter><action android:name=\"android.intent.action.MAIN\"/><category android:name=\"android.intent.category.LAUNCHER\"/></intent-filter></activity></application></manifest>\n").getBytes(StandardCharsets.UTF_8);
 }
 static Map<String,byte[]> unzip(byte[] raw,Set<String> names)throws Exception{
  if(raw==null||raw.length<22||raw.length>65536||raw[raw.length-22]!=80||raw[raw.length-21]!=75||raw[raw.length-20]!=5||raw[raw.length-19]!=6||raw[raw.length-2]!=0||raw[raw.length-1]!=0)throw new IOException(BAD);
  Map<String,byte[]> out=new TreeMap<>();try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(raw))){
   ZipEntry e;while((e=zip.getNextEntry())!=null){String n=e.getName();if(!names.contains(n)||out.containsKey(n)||e.isDirectory())throw new IOException(BAD);out.put(n,ArtifactPhoto.readBounded(zip,65536));zip.closeEntry();}
  }
  if(!out.keySet().equals(names))throw new IOException(BAD);return out;
 }
 static Map<String,byte[]> template(Context context)throws Exception{
  try(InputStream in=context.getAssets().open("native-form-template069.zip")){byte[] raw=ArtifactPhoto.readBounded(in,65536);if(!SHA.equals(ArtifactPhoto.sha(raw)))throw new IOException(BAD);return unzip(raw,STATIC);}
 }
 static byte[] source(Context context,JSONArray fields)throws Exception{
  Map<String,byte[]> data=template(context);data.put("AndroidManifest.xml",manifest(fields));data.put("assets/fields.json",schema(fields));
  ByteArrayOutputStream out=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(out)){for(Map.Entry<String,byte[]> e:data.entrySet()){ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);zip.putNextEntry(item);zip.write(e.getValue());zip.closeEntry();}}
  byte[] raw=out.toByteArray();if(!verifySource(context,raw))throw new IOException(BAD);return raw;
 }
 static boolean verifySource(Context context,byte[] raw){
  try{
   Map<String,byte[]> data=unzip(raw,NAMES),fixed=template(context);JSONArray fields=checked(new JSONArray(new String(data.get("assets/fields.json"),StandardCharsets.UTF_8)));
   if(!Arrays.equals(data.get("assets/fields.json"),schema(fields))||!Arrays.equals(data.get("AndroidManifest.xml"),manifest(fields)))return false;
   for(String n:STATIC)if(!Arrays.equals(data.get(n),fixed.get(n)))return false;return true;
  }catch(Exception e){return false;}
 }
 static JSONArray fields(Context context,byte[] raw)throws Exception{if(!verifySource(context,raw))throw new IOException(BAD);return checked(new JSONArray(new String(unzip(raw,NAMES).get("assets/fields.json"),StandardCharsets.UTF_8)));}
 static JSONObject anchor(byte[] raw)throws Exception{String h=ArtifactPhoto.sha(raw);return new JSONObject().put("kind",KIND).put("source_sha",h).put("archive_sha",h).put("build_state","source_ready");}
 static boolean verified(Context context,byte[] raw,JSONObject a){
  try{return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&"source_ready".equals(a.optString("build_state"))&&ArtifactPhoto.sha(raw).equals(a.optString("source_sha"))&&ArtifactPhoto.sha(raw).equals(a.optString("archive_sha"))&&verifySource(context,raw);}catch(Exception e){return false;}
 }
 static String message(JSONArray fields)throws Exception{List<String> labels=new ArrayList<>();for(int i=0;i<fields.length();i++)labels.add(fields.getJSONObject(i).getString("label")+" ("+fields.getJSONObject(i).getString("type")+")");return "Przygotowałem źródła aplikacji Android (ZIP). Pola: "+String.join(", ",labels)+". Wpisy (do 1000) pozostają lokalnie także po zamknięciu programu; CSV zapisujesz przez systemowy wybór pliku. To źródła, nie APK.";}
 static String buildUnavailable(){return "Źródła ZIP są gotowe. Na telefonie nie potwierdziłem Android SDK/JDK, więc nie powstał APK. Nie wysłałem ani nie zainstalowałem programu.";}
}
