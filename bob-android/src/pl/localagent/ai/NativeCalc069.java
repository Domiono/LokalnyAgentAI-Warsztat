package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.util.*;import java.util.zip.*;import java.nio.charset.StandardCharsets;import java.math.BigDecimal;import org.json.*;
/** Generate only fixed audited source and a validated bounded arithmetic spec. */
final class NativeCalc069{
 static final String KIND="native_calc069",SHA="da6e64f2524189cb6794308d2f54f07a54472615d21f8e9d66e95a30fed3002b",BAD="Nie potwierdziłem wzoru. Podaj proste nazwy pól i działanie plus, minus, razy lub przez, ewentualnie nawiasy i liczby. Niczego nie zbudowałem.";
 static final Set<String> STATIC=new TreeSet<>(Arrays.asList("README.txt","src/pl/bob/calc/CalcActivity.java","src/pl/bob/calc/CalcRules.java")),NAMES=new TreeSet<>(STATIC);
 static{NAMES.add("AndroidManifest.xml");NAMES.add("assets/spec.json");}
 static JSONObject parse(String formula)throws Exception{
  if(formula==null||formula.length()<3||formula.length()>220)throw new IOException(BAD);
  JSONObject old=CalculatorApp064.parseSpec(formula.trim());JSONArray ops=old.getJSONArray("ops"),out=new JSONArray();
  for(int i=0;i<ops.length();i++){JSONArray a=ops.getJSONArray(i);String k=a.getString(0),v="n".equals(k)?BigDecimal.valueOf(a.getDouble(1)).stripTrailingZeros().toPlainString():String.valueOf(a.get(1));out.put(new JSONArray().put(k).put(v));}
  return new JSONObject().put("formula",old.getString("formula")).put("names",old.getJSONArray("names")).put("ops",out);
 }
 static JSONObject checked(JSONObject spec)throws Exception{
  if(spec==null||spec.length()!=3||!(spec.opt("formula") instanceof String))throw new IOException(BAD);
  JSONObject normal=parse(spec.getString("formula"));if(!normal.toString().equals(spec.toString()))throw new IOException(BAD);return normal;
 }
 static byte[] schema(JSONObject spec)throws Exception{return checked(spec).toString().replace("\\/","/").getBytes(StandardCharsets.UTF_8);}
 static String packageName(JSONObject spec)throws Exception{return "pl.bob.calc.f"+ArtifactPhoto.sha(schema(spec)).substring(0,12);}
 static byte[] manifest(JSONObject spec)throws Exception{
  return ("<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\""+packageName(spec)+"\" android:versionCode=\"1\" android:versionName=\"1.0\"><uses-sdk android:minSdkVersion=\"28\" android:targetSdkVersion=\"35\"/><application android:label=\"Bob Kalkulator\" android:theme=\"@android:style/Theme.Material.Light.NoActionBar\" android:allowBackup=\"false\" android:usesCleartextTraffic=\"false\"><activity android:name=\"pl.bob.calc.CalcActivity\" android:exported=\"true\"><intent-filter><action android:name=\"android.intent.action.MAIN\"/><category android:name=\"android.intent.category.LAUNCHER\"/></intent-filter></activity></application></manifest>\n").getBytes(StandardCharsets.UTF_8);
 }
 static Map<String,byte[]> template(Context context)throws Exception{
  try(InputStream in=context.getAssets().open("native-calc-template069.zip")){byte[] raw=ArtifactPhoto.readBounded(in,65536);if(!SHA.equals(ArtifactPhoto.sha(raw)))throw new IOException(BAD);return NativeForm069.unzip(raw,STATIC);}
 }
 static byte[] source(Context context,JSONObject spec)throws Exception{
  Map<String,byte[]> data=template(context);data.put("AndroidManifest.xml",manifest(spec));data.put("assets/spec.json",schema(spec));
  ByteArrayOutputStream out=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(out)){for(Map.Entry<String,byte[]> e:data.entrySet()){ZipEntry item=new ZipEntry(e.getKey());item.setTime(315532800000L);zip.putNextEntry(item);zip.write(e.getValue());zip.closeEntry();}}
  byte[] raw=out.toByteArray();if(!verifySource(context,raw))throw new IOException(BAD);return raw;
 }
 static boolean verifySource(Context context,byte[] raw){
  try{
   Map<String,byte[]> data=NativeForm069.unzip(raw,NAMES),fixed=template(context);JSONObject spec=checked(new JSONObject(new String(data.get("assets/spec.json"),StandardCharsets.UTF_8)));
   if(!Arrays.equals(data.get("assets/spec.json"),schema(spec))||!Arrays.equals(data.get("AndroidManifest.xml"),manifest(spec)))return false;
   for(String n:STATIC)if(!Arrays.equals(data.get(n),fixed.get(n)))return false;return true;
  }catch(Exception e){return false;}
 }
 static JSONObject spec(Context context,byte[] raw)throws Exception{if(!verifySource(context,raw))throw new IOException(BAD);return checked(new JSONObject(new String(NativeForm069.unzip(raw,NAMES).get("assets/spec.json"),StandardCharsets.UTF_8)));}
 static JSONObject anchor(byte[] raw)throws Exception{String h=ArtifactPhoto.sha(raw);return new JSONObject().put("kind",KIND).put("source_sha",h).put("archive_sha",h).put("build_state","source_ready");}
 static boolean verified(Context context,byte[] raw,JSONObject a){
  try{return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&"source_ready".equals(a.optString("build_state"))&&ArtifactPhoto.sha(raw).equals(a.optString("source_sha"))&&ArtifactPhoto.sha(raw).equals(a.optString("archive_sha"))&&verifySource(context,raw);}catch(Exception e){return false;}
 }
 static String message(JSONObject spec)throws Exception{JSONArray names=spec.getJSONArray("names");List<String> list=new ArrayList<>();for(int i=0;i<names.length();i++)list.add(names.getString(i));return "Przygotowałem źródła kalkulatora Android (ZIP). Wzór: "+spec.getString("formula")+". Pola: "+String.join(", ",list)+". Obliczenia dziesiętne lokalnie, wynik do 6 miejsc po przecinku. Nie zapisuję wpisywanych liczb; to źródła, nie APK.";}
 static String buildUnavailable(){return "Źródła kalkulatora ZIP są gotowe. Na telefonie nie potwierdziłem Android SDK/JDK, więc nie powstał APK. Nie wysłałem ani nie zainstalowałem programu.";}
}
