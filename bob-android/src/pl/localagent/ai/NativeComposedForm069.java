package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.util.*;import java.util.zip.*;import java.nio.charset.StandardCharsets;import java.math.BigDecimal;import org.json.*;
/** Generate only fixed audited source and a validated bounded arithmetic spec. */
final class NativeComposedForm069{
 static final String KIND="native_composed_form069",SHA="ee2801ec5e0ed08e032202d43207f9664c90893e15790e27991fe3221562fb97",BAD="Nie potwierdziłem połączenia pól i wzoru. Podaj do 7 pól, nazwę wyniku i wzór używający tylko istniejących pól liczbowych. Niczego nie zbudowałem.";
 static final String FORM_RULES="src/pl/bob/form/FormRules.java",CALC_RULES="src/pl/bob/calc/CalcRules.java";
 static final Set<String> OWN=new TreeSet<>(Arrays.asList("README.txt","src/pl/bob/ledger/LedgerActivity.java","src/pl/bob/ledger/CalculatedFormRules.java")),STATIC=new TreeSet<>(OWN),NAMES=new TreeSet<>();
 static{STATIC.add(FORM_RULES);STATIC.add(CALC_RULES);NAMES.addAll(STATIC);NAMES.add("AndroidManifest.xml");NAMES.add("assets/spec.json");}
 static JSONObject makeSpec(JSONArray fields,String result,String formula)throws Exception{
  fields=NativeForm069.checked(fields);if(fields.length()>7||result==null)throw new IOException(BAD);
  JSONArray extended=new JSONArray(fields.toString()).put(new JSONObject().put("label",result).put("type","liczba"));NativeForm069.checked(extended);
  JSONObject calc=NativeCalc069.parse(formula);JSONArray names=calc.getJSONArray("names"),bound=new JSONArray();Map<String,Integer> by=new HashMap<>();
  for(int i=0;i<fields.length();i++){String key=NaturalChat.fold(fields.getJSONObject(i).getString("label")).replace(" ","_");if(by.put(key,i)!=null)throw new IOException(BAD);}
  if(by.containsKey(NaturalChat.fold(result).replace(" ","_")))throw new IOException(BAD);
  for(int i=0;i<names.length();i++){Integer index=by.get(names.getString(i));if(index==null||!fields.getJSONObject(index).getString("type").equals("liczba"))throw new IOException(BAD);bound.put(index);}
  return new JSONObject().put("fields",fields).put("result",result).put("calc",calc).put("bindings",bound);
 }
 static JSONObject checked(JSONObject spec)throws Exception{
  if(spec==null||spec.length()!=4||!(spec.opt("result") instanceof String))throw new IOException(BAD);
  JSONObject normal=makeSpec(spec.getJSONArray("fields"),spec.getString("result"),spec.getJSONObject("calc").getString("formula"));
  if(!normal.toString().equals(spec.toString()))throw new IOException(BAD);return normal;
 }
 static byte[] schema(JSONObject spec)throws Exception{return checked(spec).toString().replace("\\/","/").getBytes(StandardCharsets.UTF_8);}
 static String packageName(JSONObject spec)throws Exception{return "pl.bob.ledger.f"+ArtifactPhoto.sha(schema(spec)).substring(0,12);}
 static byte[] manifest(JSONObject spec)throws Exception{
  return ("<manifest xmlns:android=\"http://schemas.android.com/apk/res/android\" package=\""+packageName(spec)+"\" android:versionCode=\"1\" android:versionName=\"1.0\"><uses-sdk android:minSdkVersion=\"28\" android:targetSdkVersion=\"35\"/><application android:label=\"Bob Formularz z obliczeniami\" android:theme=\"@android:style/Theme.Material.Light.NoActionBar\" android:allowBackup=\"false\" android:usesCleartextTraffic=\"false\"><activity android:name=\"pl.bob.ledger.LedgerActivity\" android:exported=\"true\"><intent-filter><action android:name=\"android.intent.action.MAIN\"/><category android:name=\"android.intent.category.LAUNCHER\"/></intent-filter></activity></application></manifest>\n").getBytes(StandardCharsets.UTF_8);
 }
 static Map<String,byte[]> template(Context context)throws Exception{
  try(InputStream in=context.getAssets().open("native-composed-form-template069.zip")){byte[] raw=ArtifactPhoto.readBounded(in,65536);if(!SHA.equals(ArtifactPhoto.sha(raw)))throw new IOException(BAD);Map<String,byte[]> data=NativeForm069.unzip(raw,OWN);data.put(FORM_RULES,NativeForm069.template(context).get(FORM_RULES));data.put(CALC_RULES,NativeCalc069.template(context).get(CALC_RULES));return data;}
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
 static String message(JSONObject spec)throws Exception{JSONArray fields=spec.getJSONArray("fields");List<String> labels=new ArrayList<>();for(int i=0;i<fields.length();i++){JSONObject f=fields.getJSONObject(i);labels.add(f.getString("label")+" ("+f.getString("type")+")");}return "Przygotowałem źródła formularza z obliczeniami Android (ZIP). Pola: "+String.join(", ",labels)+". Obliczany wynik: "+spec.getString("result")+" = "+spec.getJSONObject("calc").getString("formula")+". Wynik jest sprawdzany przed zapisem i przy odczycie danych; wpisy (do 1000) pozostają lokalnie, CSV przez systemowy wybór pliku. To źródła, nie APK.";}
 static String buildUnavailable(){return "Źródła formularza z obliczeniami ZIP są gotowe. Na telefonie nie potwierdziłem Android SDK/JDK, więc nie powstał APK. Nie wysłałem ani nie zainstalowałem programu.";}
}
