package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Strict inert public JSON; use existing duplicate-key/decimal/path parser. */
final class JsonDocument069 {
 static final String KEY="json_document069";static final int CAP=65536,MAX=64;
 static boolean eligible(String url){try{return PublicWeb.validate(new URI(url)).toLowerCase(Locale.ROOT).endsWith(".json");}catch(Exception e){return false;}}
 static boolean safeValue(String value){if(value.length()>160||!ResearchReport068.safe(value))return false;for(int i=0;i<value.length();i++)if(value.charAt(i)<32||value.charAt(i)==127)return false;return true;}
 static JSONObject capture(String text)throws Exception{
  if(text.getBytes(StandardCharsets.UTF_8).length>CAP)throw new java.io.IOException("JSON przekracza limit");
  Map<String,JsonValues057.Rec> records=JsonValues057.records(text);JSONArray rows=new JSONArray();int omitted=0;
  for(Map.Entry<String,JsonValues057.Rec> entry:records.entrySet()){
   String p=entry.getKey();JsonValues057.Rec r=entry.getValue();
   if(r.type.equals("object")||r.type.equals("array"))continue;
   if(p.isEmpty()||!p.equals(JsonValues057.safeLabel(p))||rows.length()>=MAX){omitted++;continue;}
   String v;
   switch(r.type){case "number":v=((BigDecimal)r.value).toPlainString();break;case "boolean":v=r.value.toString();break;case "null":v="null";break;case "string":v=(String)r.value;break;default:omitted++;continue;}
   if(!safeValue(v)){omitted++;continue;}
   rows.put(new JSONArray().put(p).put(r.type).put(v));
  }
  if(rows.length()==0)throw new java.io.IOException("Brak bezpiecznych pól JSON");
  return new JSONObject().put("fields",rows).put("omitted",omitted);
 }
 static boolean matches(String path,String q){
  if(q.startsWith("/"))return path.equals(q);
  Set<String> keys=PageEvidence.localKeys(q);if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)return false;
  String words=path.replaceAll("(?<=[a-z0-9])(?=[A-Z])"," ").replace('/',' ').replace('_',' ').replace('-',' ');
  for(PageEvidence.Scored hit:PageEvidence.matches(Collections.singletonList(words),keys,true))if(hit.found.equals(keys))return true;
  return false;
 }
 static String answer(JSONObject a,String q){
  JSONObject cap=a==null?null:a.optJSONObject(KEY);
  if(cap==null||!"web".equals(a.optString("kind"))||!eligible(a.optString("url")))return "Najpierw przeczytaj wskazany dokument JSON.";
  JSONArray rows=cap.optJSONArray("fields");if(rows==null||rows.length()<1||rows.length()>MAX)return "Nie potwierdziłem zachowanych pól dokumentu JSON.";
  List<JSONArray> valid=new ArrayList<>();
  for(int i=0;i<rows.length();i++){
   JSONArray r=rows.optJSONArray(i);if(r==null||r.length()!=3||!(r.opt(0) instanceof String)||!(r.opt(1) instanceof String)||!(r.opt(2) instanceof String))continue;
   String p=r.optString(0),k=r.optString(1),v=r.optString(2);
   if(p.isEmpty()||!p.equals(JsonValues057.safeLabel(p))||!Arrays.asList("string","number","boolean","null").contains(k)||!safeValue(v))continue;
   if(k.equals("number")&&!v.matches("-?(?:0|[1-9][0-9]*)(?:\\.[0-9]+)?")||k.equals("boolean")&&!Arrays.asList("true","false").contains(v)||k.equals("null")&&!v.equals("null"))continue;
   if(q!=null&&!matches(p,q))continue;valid.add(r);
  }
  if(valid.isEmpty())return "Nie potwierdziłem pasującego pola w zachowanym dokumencie JSON. To nie oznacza braku w pełnym pliku. Źródło: "+a.optString("url");
  StringBuilder out=new StringBuilder("Dokument JSON — odczytane pola: "+a.optString("url"));
  for(int i=0;i<Math.min(8,valid.size());i++){JSONArray r=valid.get(i);out.append("\n[").append(r.optString(0)).append("] (").append(r.optString(1)).append(") = „").append(r.optString(2)).append("”");}
  out.append("\nZachowane wartości skalarne, dokładne ścieżki JSON Pointer; maksymalnie 64 bezpieczne pola, pokazuję najwyżej osiem. Nie wykonuję zawartości dokumentu.");
  if(cap.optInt("omitted")>0)out.append("\nPominięto pola chronione, zbyt długie lub poza limitem.");
  if(q!=null)out.append("\nNie pobierałem dokumentu ponownie.");return out.toString();
 }
}
