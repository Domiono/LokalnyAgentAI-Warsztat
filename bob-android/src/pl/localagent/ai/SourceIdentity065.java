package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
import org.jsoup.nodes.*;
/** Same-document declared canonical/site identity; canonical address never followed. */
final class SourceIdentity065{
 static final String HOLD="Najpierw wykonaj publiczny research z odczytanymi źródłami.";
 static boolean name(String s){
  if(s==null||s.length()<1||s.length()>120)return false;
  return s.codePoints().allMatch(c->Character.isLetterOrDigit(c)||" .-_'&()".indexOf(c)>=0);
 }
 static JSONObject capture(Document document,String url){
  JSONObject out=new JSONObject();
  try{
   for(Element e:document.select("head > meta, head > link")){
    if(e.hasAttr("hidden")||"true".equalsIgnoreCase(e.attr("aria-hidden")))continue;
    String key=null,raw="";
    if(e.normalName().equals("link")&&Arrays.asList(e.attr("rel").toLowerCase(Locale.ROOT).split("\\s+")).contains("canonical")){key="canonical";raw=e.attr("href");}
    else if(e.normalName().equals("meta")&&e.attr("property").equalsIgnoreCase("og:site_name")){key="site_name";raw=e.attr("content");}
    if(key==null)continue;JSONObject entry=out.optJSONObject(key);if(entry==null){entry=new JSONObject().put("values",new JSONArray()).put("invalid",false);out.put(key,entry);}
    String value=null;
    if(raw.length()<=600&&!raw.trim().isEmpty()){
     if(key.equals("canonical"))try{if(!raw.trim().startsWith("//")){String u=new URI(url).resolve(raw.trim()).toString();if(PublicResearch.resourceKey(u)!=null)value=u;}}catch(Exception ignored){}
     else{String s=raw.trim().replaceAll("\\s+"," ");if(name(s))value=s;}
    }
    JSONArray values=entry.getJSONArray("values");boolean dup=false;for(int j=0;j<values.length();j++)dup|=values.optString(j).equals(value);
    if(value==null||values.length()>=4&&!dup)entry.put("invalid",true);else if(!dup)values.put(value);
   }
  }catch(Exception e){return new JSONObject();}
  return out;
 }
 static boolean request(String text){
  if(text==null||text.length()>120)return false;
  return Arrays.asList("sprawdz pochodzenie zrodel","pokaz pochodzenie zrodel","czy te zrodla sa niezalezne","czy zrodla sa niezalezne","sprawdz niezaleznosc zrodel").contains(ResearchPolicy.fold(text).replaceAll("[ .!?]+$",""));
 }
 static String single(JSONObject identity,String key){
  JSONObject entry=identity==null?null:identity.optJSONObject(key);if(entry==null||!Boolean.FALSE.equals(entry.opt("invalid")))return null;
  JSONArray values=entry.optJSONArray("values");if(values==null||values.length()!=1||!(values.opt(0) instanceof String))return null;
  String v=values.optString(0);return key.equals("canonical")?(PublicResearch.resourceKey(v)!=null?v:null):(name(v)?v:null);
 }
 static String answer(JSONObject a){
  if(a==null||!"research".equals(a.optString("kind")))return HOLD;
  JSONArray links=a.optJSONArray("sources"),rows=a.optJSONArray("read_sources");
  if(links==null||rows==null||links.length()!=rows.length()||links.length()<1||links.length()>9||SourceLinks053.verified(a).size()!=links.length())return HOLD;
  StringBuilder out=new StringBuilder("Pochodzenie odczytanych źródeł: deklaracje metadanych, bez ponownego pobierania stron.");
  Map<String,List<String>> canonical=new LinkedHashMap<>(),names=new LinkedHashMap<>();
  for(int i=0;i<rows.length();i++){
   JSONObject identity=rows.optJSONObject(i).optJSONObject("source_identity065");
   String c=single(identity,"canonical"),n=single(identity,"site_name"),label="[S"+(i+1)+"]";
   out.append("\n"+label+" "+links.optString(i)+"\nDeklarowany adres kanoniczny: "+(c==null?"brak lub niejednoznaczny zapis":c)+"\nDeklarowana nazwa witryny: "+(n==null?"brak lub niejednoznaczny zapis":n));
   if(c!=null)canonical.computeIfAbsent(PublicResearch.resourceKey(c),v->new ArrayList<>()).add(label);
   if(n!=null)names.computeIfAbsent(ResearchPolicy.fold(n),v->new ArrayList<>()).add(label);
  }
  int signals=0;
  for(List<String> group:canonical.values())if(group.size()>1){signals++;out.append("\nWspólny deklarowany adres kanoniczny: "+String.join(", ",group)+". To sygnał wspólnego materiału, nie niezależne potwierdzenie.");}
  for(List<String> group:names.values())if(group.size()>1){signals++;out.append("\nWspólna deklarowana nazwa witryny: "+String.join(", ",group)+". Może wskazywać wspólnego wydawcę.");}
  if(signals==0)out.append("\nNie znalazłem wspólnych deklaracji. To nie dowodzi niezależności.");
  return out.append("\nNie otwierałem deklarowanych adresów kanonicznych. Metadane mogą być błędne.").toString();
 }
}
