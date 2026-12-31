package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** General public research of explicit facets, with stable and deduplicated citations. */
final class ResearchInvestigation065{
 static final String HOLD="Podaj publiczny temat oraz od dwóch do trzech zagadnień, np. „Zbadaj w internecie Godot: wydajność renderowania; kompatybilność Android”. Nie wysyłam prywatnego kontekstu.";
 static final Pattern PREFIX=Pattern.compile("(?iu)^(?:zbadaj|przeanalizuj|sprawdź dokładnie|sprawdz dokladnie)\\s+(?:mi\\s+)?(?:w internecie|w sieci)\\s+");
 static final Set<String> STOP=new HashSet<>(Arrays.asList("czy","jak","jaki","jaka","jakie","ile","kiedy","gdzie","dlaczego","co","jest","sa","ma","mozna","sie","tego","ten","tym","oraz","dla","pod","katem","temat","tematu","informacje"));
 static final Pattern PRIVATE=Pattern.compile("\\b(?:bob|lokalnyagentai|projekt\\w*|plik\\w*|konto\\w*|adres\\w*|telefon\\w*|moj\\w*|twoj\\w*|nasz\\w*|prywatn\\w*|mnie|mam|hasl\\w*|dane|pesel|token)\\b");
 static Set<String> terms(String text){Set<String> a=ResearchPair062.words(text);a.removeAll(STOP);return a;}
 static String safe(String text){String t=ResearchPair062.safe(text.replaceAll("^[ .!?]+|[ .!?]+$","").replaceAll("\\s+"," "));return t!=null&&!PRIVATE.matcher(ResearchPolicy.fold(t)).find()&&!terms(t).isEmpty()?t:null;}
 static String[] request(String text){
  if(text==null)return null;Matcher m=PREFIX.matcher(text.trim());if(!m.find())return null;
  if(text.length()>300)return new String[0];String[] bits=text.trim().substring(m.end()).split(":",-1);
  if(bits.length!=2)return new String[0];String topic=safe(bits[0]);String[] facets=bits[1].split(";",-1);
  if(topic==null||facets.length<2||facets.length>3)return new String[0];Set<String> seen=new HashSet<>();
  String[] out=new String[facets.length+1];out[0]=topic;
  for(int i=0;i<facets.length;i++){String f=safe(facets[i]);if(f==null||!seen.add(ResearchPolicy.fold(f))||ResearchRefine061.safe(topic+" "+f)==null)return new String[0];Set<String> k=terms(f);k.removeAll(terms(topic));if(k.isEmpty())return new String[0];out[i+1]=f;}
  return out;
 }
 static String relevant(JSONObject row,String topic,String facet){
  Set<String> needed=terms(topic);needed.addAll(terms(facet));
  for(String body:ResearchAudit059.passages(row)){if(body.length()<30||body.length()>350)continue;Set<String> found=new HashSet<>();ResearchPolicy.coverage(needed,ResearchPair062.words(body),found,true);if(found.equals(needed))return body;}
  return null;
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length<3||spec.length>4)return new ResearchPair062.Result(HOLD,null);
  String topic=spec[0];Map<String,JSONObject> cache=new LinkedHashMap<>(),rows=new LinkedHashMap<>();Set<String> seen=new LinkedHashSet<>();List<String> sources=new ArrayList<>();
  StringBuilder out=new StringBuilder("Publiczny research: "+topic+". Zbadałem osobno każde zagadnienie z polecenia; fragmenty nie są gwarancją prawdziwości.");int checked=0;
  for(int i=1;i<spec.length;i++){
   final int index=i;String facet=spec[i],q=topic+" "+facet;
   ResearchStop059.check();progress.report("Sprawdzam zagadnienie "+i+"/"+(spec.length-1)+": "+facet);
   PublicResearch.Result r=PublicResearch.runMore(q,q,progress,(url,title,body)->preview.show(url,index+"/"+(spec.length-1)+" — "+title,body.replace("źródło [S","odczyt [R")),seen);ResearchStop059.check();
   for(int j=0;j<Math.min(r.links.length(),r.readSources.length());j++){
    String url=r.links.optString(j),key=PublicResearch.resourceKey(url);if(key==null)continue;
    JSONObject row=r.readSources.optJSONObject(j);if(cache.containsKey(key)||row==null||!url.equals(row.optString("url")))continue;cache.put(key,row);seen.add(url);
   }
   out.append("\n\n"+facet+":");Set<String> hosts=new HashSet<>();
   for(Map.Entry<String,JSONObject> e:cache.entrySet()){
    String key=e.getKey();JSONObject row=e.getValue();String url=row.optString("url"),host=PublicResearch.host(url);
    if(hosts.contains(host))continue;String quote=relevant(row,topic,facet);if(quote==null)continue;hosts.add(host);
    JSONObject saved=rows.get(key);if(saved==null){saved=new JSONObject().put("kind","web").put("url",url).put("excerpts",new JSONArray()).put("citation_indexes",new JSONArray());if(row.has("read_at_epoch_ms"))saved.put("read_at_epoch_ms",row.get("read_at_epoch_ms"));if(row.optJSONObject("source_dates065")!=null)saved.put("source_dates065",row.getJSONObject("source_dates065"));if(row.optJSONObject("source_identity065")!=null)saved.put("source_identity065",row.getJSONObject("source_identity065"));rows.put(key,saved);sources.add(key);}
    JSONArray excerpts=saved.getJSONArray("excerpts");boolean has=false;for(int z=0;z<excerpts.length();z++)has|=quote.equals(excerpts.optString(z));
    if(!has){saved.getJSONArray("citation_indexes").put(excerpts.length());excerpts.put(quote);}
    out.append("\n[S"+(sources.indexOf(key)+1)+"] "+url+"\n• „"+quote+"”");if(hosts.size()>=2)break;
   }
   if(hosts.isEmpty())out.append("\nBrak pasującego odczytanego tekstu. Nie zgaduję.");
   else{checked++;out.append(hosts.size()>1?"\nDwie różne domeny; niezależność niepotwierdzona.":"\nJeden pasujący odczyt; nie mam drugiej domeny.");}
  }
  out.append("\nZagadnienia z pasującym tekstem: "+checked+"/"+(spec.length-1)+". Nieznalezione informacje pozostają niewyjaśnione.");
  JSONObject anchor=null;if(!sources.isEmpty()){
   JSONArray links=new JSONArray(),values=new JSONArray();for(String key:sources){JSONObject row=rows.get(key);links.put(row.getString("url"));values.put(row);}
   anchor=new JSONObject().put("kind","research").put("sources",links).put("read_sources",values).put("research_bundle",true).put("research_investigation065",true);
  }
  return new ResearchPair062.Result(out.toString(),anchor);
 }
}
