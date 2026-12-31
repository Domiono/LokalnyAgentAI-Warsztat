package pl.localagent.ai;
import java.time.*;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
import org.jsoup.nodes.*;
/** Same-document declared dates only, never inferred from cache date or URL. */
final class SourceDates065{
 static final Pattern DATE=Pattern.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}(?:T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2}))?");
 static String day(String text){
  if(text==null||!DATE.matcher(text.trim()).matches())return null;String d=text.trim();
  try{if(d.length()>10&&Math.abs(OffsetDateTime.parse(d).getOffset().getTotalSeconds())>14*3600)return null;LocalDate date=LocalDate.parse(d.substring(0,10));return date.getYear()>=1900&&date.getYear()<=2100?date.toString():null;}catch(Exception e){return null;}
 }
 static String kind(String x){
  switch(x.toLowerCase(Locale.ROOT)){case "article:published_time":case "datepublished":return "published";case "article:modified_time":case "datemodified":return "updated";default:return null;}
 }
 static JSONObject capture(Document document){
  JSONObject out=new JSONObject();
  try{
   for(Element e:document.select("head > meta")){
    if(e.hasAttr("hidden")||"true".equalsIgnoreCase(e.attr("aria-hidden")))continue;
    Set<String> kinds=new TreeSet<>();for(String attr:new String[]{"property","name","itemprop"}){String k=kind(e.attr(attr));if(k!=null)kinds.add(k);}
    for(String k:kinds){
     JSONObject item=out.optJSONObject(k);if(item==null){item=new JSONObject().put("days",new JSONArray()).put("invalid",false);out.put(k,item);}
     String d=kinds.size()==1?day(e.attr("content")):null;JSONArray days=item.getJSONArray("days");boolean duplicate=false;
     for(int i=0;i<days.length();i++)duplicate|=days.optString(i).equals(d);
     if(d==null||days.length()>=4&&!duplicate)item.put("invalid",true);else if(!duplicate)days.put(d);
    }
   }
  }catch(JSONException e){return new JSONObject();}
  return out;
 }
 static int request(String text){
  if(text==null||text.length()>120)return -1;String t=ResearchPolicy.fold(text).replaceAll("[ .!?]+$","");
  if(Arrays.asList("pokaz daty zrodel","podaj daty zrodel","sprawdz daty publikacji zrodel","kiedy opublikowano te strone","kiedy zaktualizowano te strone","pokaz daty tej strony").contains(t))return 0;
  Matcher m=Pattern.compile("(?:kiedy (?:opublikowano|zaktualizowano)|jaka jest data (?:publikacji|aktualizacji)) (?:zrodlo|zrodla)?\\s*s([0-9]{1,2})").matcher(t);
  return m.matches()&&Integer.parseInt(m.group(1))>0?Integer.parseInt(m.group(1)):-1;
 }
 static String label(JSONObject item){
  if(item==null||!(item.opt("invalid") instanceof Boolean)||item.optJSONArray("days")==null)return "brak deklaracji w zapisanym odczycie";
  JSONArray values=item.optJSONArray("days");List<String> days=new ArrayList<>();
  if(values.length()>4)return "nieprawidłowy zapis";
  for(int i=0;i<values.length();i++){Object raw=values.opt(i);if(!(raw instanceof String)||!raw.equals(day((String)raw))||days.contains(raw))return "nieprawidłowy zapis";days.add((String)raw);}
  if(item.optBoolean("invalid")||days.size()>1)return "niejednoznaczna deklaracja"+(days.isEmpty()?"":" ("+String.join(", ",days)+")");
  return days.isEmpty()?"brak deklaracji w zapisanym odczycie":days.get(0)+(Boolean.TRUE.equals(item.opt("jsonld069"))?" (deklaracja strony; JSON-LD)":" (deklaracja strony)");
 }
 static String answer(JSONObject a,int index){
  if(a==null)return "Najpierw odczytaj publiczną stronę lub źródła.";
  JSONArray rows=new JSONArray();String kind=a.optString("kind");
  if(kind.equals("web"))rows.put(a);
  else if(kind.equals("research")){
   JSONArray links=a.optJSONArray("sources");rows=a.optJSONArray("read_sources");
   if(links==null||rows==null||links.length()!=rows.length()||rows.length()>9)return "Brakuje zapisanych źródeł.";
   for(int i=0;i<rows.length();i++){JSONObject row=rows.optJSONObject(i);if(row==null||!links.optString(i).equals(row.optString("url")))return "Nie potwierdziłem zapisanych źródeł.";}
  }
  if(index>rows.length())return "Nie ma wskazanego odczytanego źródła.";
  if(rows.length()==0)return "Najpierw odczytaj publiczną stronę lub źródła.";
  StringBuilder out=new StringBuilder("Daty deklarowane w metadanych odczytanych stron. Nie są niezależnie zweryfikowane i nie oznaczają aktualności treści.");
  for(int i=0;i<rows.length();i++){
   if(index>0&&index!=i+1)continue;JSONObject row=rows.optJSONObject(i);String url=row.optString("url");
   try{PublicWeb.validate(new URI(url));}catch(Exception e){return "Nie potwierdziłem zapisanych źródeł.";}
   JSONObject dates=row.optJSONObject("source_dates065");
   out.append("\n[S"+(i+1)+"] "+url+"\nPublikacja: "+label(dates==null?null:dates.optJSONObject("published"))+"\nAktualizacja: "+label(dates==null?null:dates.optJSONObject("updated"))+"\n"+CaptureTime053.label(row));
  }
  return out.append("\nNie pobierałem stron ponownie. Nie wnioskuję daty publikacji z daty odczytu.").toString();
 }
}
