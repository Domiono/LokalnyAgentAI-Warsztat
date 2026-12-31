package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Natural comparison, per-cell exact indexed evidence and reuse of previous reads. */
final class ResearchMatrix066{
 static final String HOLD="Podaj dwa publiczne tematy i najwyżej dwa kryteria albo trzy tematy i jedno wspólne kryterium. Nie wysyłam prywatnego kontekstu.",THREE="#matrix3_069";
 static final Pattern START=Pattern.compile("(?iu)^(?:czym różnią się|czym roznia sie|jakie są różnice między|jakie sa roznice miedzy|czym różni się|czym rozni sie|jak wypada|co jest lepsze|który jest lepszy|ktory jest lepszy|porównaj|porownaj|zestaw)\\s+");
 static final Pattern SEP=Pattern.compile("(?iu)\\s+(?:i|oraz|czy|od|a|na tle)\\s+");
 static final Pattern CRITERIA=Pattern.compile("(?iu)\\s+(?:pod względem|pod wzgledem|pod kątem|pod katem|jeśli chodzi o|jesli chodzi o)\\s+");
 static final Pattern BLOCK=Pattern.compile("\\b(?:bob|lokalnyagentai|prywatn\\w*|konto\\w*|adres\\w*|telefon\\w*|moj\\w*|twoj\\w*|nasz\\w*|pesel|token|password|hasl\\w*)\\b");
 static String safe(String x){String s=x.trim().replaceAll("\\s+"," ");return BLOCK.matcher(ResearchPolicy.fold(s)).find()?null:ResearchPair062.safe(s);}
 static final Pattern EXPLICIT=Pattern.compile("(?iu)^(?:porównaj|porownaj|zestaw)\\s+(?:mi\\s+)?(?:w\\s+internecie|w\\s+sieci)\\b");
 static final Set<String> OLD_CRITERIA=new HashSet<>(Arrays.asList("licencji","licencja","ceny","cena","kosztow","wymagan sprzetowych","wymagania sprzetowe"));
 static String[] request(String text){
  if(text==null||ResearchCompare053.request(text)!=null||PypiCompat063.request(text)!=null)return null;String t=text.trim();if(ResearchPolicy.fold(t).matches("(?s)^(?:porownaj|zestaw) (?:publiczn\\w* )?(?:wersje|wydania|pakietu)\\b.*"))return null;Matcher em=EXPLICIT.matcher(t),m=START.matcher(t);boolean explicit=em.find();String rest;
  if(explicit)rest=t.substring(em.end()).trim();else if(m.find()){if(Arrays.asList("porownaj","zestaw").contains(ResearchPolicy.fold(m.group()).trim())&&!CRITERIA.matcher(t).find())return null;rest=t.substring(m.end());}else if(CRITERIA.matcher(t).find()&&SEP.matcher(t).find()&&!ResearchPolicy.fold(t).matches("(?s)^(?:napisz|stworz|zrob|napraw|zmien|sprawdz|przeczytaj|odczytaj|wygeneruj|wykonaj|usun|pokaz)\\b.*"))rest=t;else return null;
  if(text.length()>240)return new String[0];String[] bits=CRITERIA.split(rest.replaceFirst("[ .!?]+$",""),-1);if(bits.length>2)return new String[0];String[] topics=SEP.split(bits[0],-1),criteria=bits.length==2?bits[1].split("(?iu)\\s+(?:i|oraz)\\s+|\\s*;\\s*",-1):new String[0];
  String[] three=bits[0].split("(?iu)\\s*,\\s*(?:(?:i|oraz)\\s+)?|\\s+(?:i|oraz)\\s+",-1);
  if(three.length>=3&&criteria.length>0){
   if(three.length!=3||criteria.length!=1)return new String[0];
   String f=safe(criteria[0]);if(f==null||PageEvidence.localKeys(f).isEmpty())return new String[0];Set<String> seen=new HashSet<>();seen.add(ResearchPolicy.fold(f));
   String[] out={THREE,"","","",f};
   for(int i=0;i<3;i++){String topic=safe(three[i]);if(topic==null||!seen.add(ResearchPolicy.fold(topic))||PageEvidence.localKeys(topic).isEmpty()||PageEvidence.localKeys(topic+" "+f).size()>PageEvidence.MAX_QUERY_TERMS||ResearchPolicy.fold(topic).matches("(?s).*\\b(?:plik\\w*|projekt\\w*|folder\\w*|repozytori\\w*)\\b.*"))return new String[0];out[i+1]=topic;}
   return out;
  }
  if(explicit&&(criteria.length<2||criteria.length==2&&OLD_CRITERIA.contains(ResearchPolicy.fold(criteria[0]))&&OLD_CRITERIA.contains(ResearchPolicy.fold(criteria[1]))))return null;
  if(topics.length!=2||criteria.length>2){if(!explicit&&m.find(0)&&Arrays.asList("porownaj","zestaw").contains(ResearchPolicy.fold(m.group()).trim()))return null;return new String[0];}
  String[] out=new String[2+criteria.length];Set<String> seen=new HashSet<>();for(int i=0;i<out.length;i++){String s=safe(i<2?topics[i]:criteria[i-2]);if(s==null||!seen.add(ResearchPolicy.fold(s))||PageEvidence.localKeys(s).isEmpty()||PageEvidence.localKeys(s).size()>PageEvidence.MAX_QUERY_TERMS||(i<2&&ResearchPolicy.fold(s).matches("(?s).*\\b(?:plik\\w*|projekt\\w*|folder\\w*|repozytori\\w*)\\b.*")))return new String[0];out[i]=s;}for(int i=0;i<2;i++)for(int j=2;j<out.length;j++)if(PageEvidence.localKeys(out[i]+" "+out[j]).size()>PageEvidence.MAX_QUERY_TERMS)return new String[0];return out;
 }
 static String cellQuote(JSONObject row,String topic,String[] aliases){
  for(String value:ResearchAudit059.passages(row)){if(value.length()<30||value.length()>350)continue;Set<String> words=PageEvidence.localWords(value,false);for(int j=1;j<aliases.length;j++){String q=topic+(aliases[j].isEmpty()?"":" "+aliases[j]);Set<String> keys=PageEvidence.localKeys(q);if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS)continue;Set<String> found=new HashSet<>();ResearchPolicy.coverage(keys,words,found,true);if(found.equals(keys)&&new ResearchNumbers066(q).permits(value))return value;}}return null;
 }
 static final class Match {final String key,url,quote;final JSONObject row;Match(String k,JSONObject r,String q){key=k;row=r;url=r.optString("url");quote=q;}}
 static Match choose(Map<String,JSONObject> cache,Map<String,JSONObject> rows,String topic,String[] aliases){
  for(Map.Entry<String,JSONObject> item:cache.entrySet()){String quote=cellQuote(item.getValue(),topic,aliases);if(quote==null)continue;JSONObject saved=rows.get(item.getKey());if(saved!=null){JSONArray vals=saved.optJSONArray("citation_indexes");if(!ResearchAudit059.quoted(saved).contains(quote)&&vals.length()>=3)continue;}return new Match(item.getKey(),item.getValue(),quote);}return null;
 }
 static String[] follow(String text,JSONObject a){try{
  if(a==null||!"research".equals(a.optString("kind"))||a.optJSONArray("natural_matrix066")==null)return null;
  String f=ResearchPairFollow062.request(text,new JSONObject().put("kind","research").put("research_pair062",true));if(f==null)return null;
  LinkedHashSet<String> topics=new LinkedHashSet<>();JSONArray cells=a.getJSONArray("natural_matrix066");
  for(int i=0;i<cells.length();i++){JSONObject cell=cells.optJSONObject(i);if(cell!=null&&cell.opt("topic") instanceof String)topics.add(cell.getString("topic"));}
  f=safe(f);if((topics.size()!=2&&topics.size()!=3)||f==null)return new String[0];for(String t:topics)if(safe(t)==null||PageEvidence.localKeys(t+" "+f).size()>PageEvidence.MAX_QUERY_TERMS)return new String[0];
  String[] t=topics.toArray(new String[0]);return t.length==3?new String[]{THREE,t[0],t[1],t[2],f}:new String[]{t[0],t[1],f};
 }catch(JSONException e){return new String[0];}}
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{return run(spec,progress,preview,null);}
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview,JSONObject prior)throws Exception{
  if(spec.length<2||spec.length>5||spec.length==5&&!THREE.equals(spec[0])||THREE.equals(spec[0])&&spec.length!=5)return new ResearchPair062.Result(HOLD,null);
  String[] topics=THREE.equals(spec[0])?Arrays.copyOfRange(spec,1,4):Arrays.copyOfRange(spec,0,2);
  String[] facets=THREE.equals(spec[0])?new String[]{spec[4]}:spec.length==2?new String[]{""}:Arrays.copyOfRange(spec,2,spec.length);
  StringBuilder out=new StringBuilder("Porównuję publiczne tematy: "+String.join(", ",Arrays.copyOfRange(topics,0,topics.length-1))+" i "+topics[topics.length-1]+". Nie wybieram zwycięzcy bez dowodów.");
  Map<String,JSONObject> cache=new LinkedHashMap<>(),rows=new LinkedHashMap<>();Set<String> seen=new LinkedHashSet<>();List<String> order=new ArrayList<>();JSONArray cells=new JSONArray();int covered=0,searches=0;
  if(prior!=null){JSONArray old=prior.optJSONArray("read_sources");List<SourceLinks053.Link> verified=SourceLinks053.verified(prior);
   if(old!=null&&old.length()==verified.size())for(SourceLinks053.Link link:verified){JSONObject row=old.optJSONObject(link.number-1);String k=PublicResearch.resourceKey(link.url);if(k!=null&&row!=null&&!ResearchAudit059.passages(row).isEmpty())cache.put(k,row);}
   out.append("\nNajpierw sprawdzam zachowane odczyty; wyszukuję tylko brakujące pola. Numery S dotyczą tego zestawienia.");
  }
  for(String f:facets){String criterion=f.isEmpty()?"ogólny opis":f;String[] aliases=f.isEmpty()?new String[]{"",""}:ResearchPair062.facet(f);out.append("\n\nKryterium: "+criterion);
   for(String topic:topics){ResearchStop059.check();String q=topic+(aliases[0].isEmpty()?"":" "+aliases[0]);Match hit=choose(cache,rows,topic,aliases);
    if(hit==null){searches++;progress.report("Porównuję: "+topic+" — "+criterion);PublicResearch.Result read=PublicResearch.runMore(q,q,progress,(u,t,b)->preview.show(u,topic+" — "+criterion+" — "+t,b.replace("źródło [S","odczyt [R")),seen,true);ResearchStop059.check();
     for(int i=0;i<Math.min(read.links.length(),read.readSources.length());i++){String u=read.links.optString(i),key=PublicResearch.resourceKey(u);JSONObject row=read.readSources.optJSONObject(i);if(key==null||rows.containsKey(key)||seen.contains(u)||row==null||!u.equals(row.optString("url")))continue;cache.put(key,row);seen.add(u);}hit=choose(cache,rows,topic,aliases);
    }
    if(hit==null){out.append("\n"+topic+": brak pasującego odczytu. Nie zgaduję.");cells.put(new JSONObject().put("topic",topic).put("criterion",criterion).put("source",0));continue;}
    JSONObject saved=rows.get(hit.key);if(saved==null){List<String> body=new ArrayList<>(ResearchAudit059.passages(hit.row));if(body.size()>32)body=new ArrayList<>(body.subList(0,32));if(!body.contains(hit.quote)){body.add(0,hit.quote);if(body.size()>32)body.remove(32);}JSONArray indexes=new JSONArray();for(int z=0;z<body.size();z++)indexes.put(z);saved=new JSONObject().put("kind","web").put("url",hit.url).put("excerpts",new JSONArray(body)).put("body_indexes",indexes).put("citation_indexes",new JSONArray());for(String k:new String[]{"read_at_epoch_ms","source_dates065","source_identity065"})if(hit.row.has(k))saved.put(k,hit.row.get(k));rows.put(hit.key,saved);order.add(hit.key);}
    JSONArray vals=saved.getJSONArray("excerpts"),cited=saved.getJSONArray("citation_indexes");int pos=-1;for(int z=0;z<vals.length();z++)if(hit.quote.equals(vals.optString(z)))pos=z;boolean contains=false;for(int z=0;z<cited.length();z++)contains|=pos==cited.optInt(z);if(pos>=0&&!contains)cited.put(pos);int index=order.indexOf(hit.key)+1;covered++;cells.put(new JSONObject().put("topic",topic).put("criterion",criterion).put("source",index));out.append("\n"+topic+" [S"+index+"] "+hit.url+"\n• „"+hit.quote+"”");
   }
  }
  out.append("\nPola z pasującym odczytem: "+covered+"/"+(topics.length*facets.length)+". Liczba wyszukiwań: "+searches+".");if(covered>rows.size())out.append("\nWspólne numery S oznaczają ten sam odczyt, nie niezależne potwierdzenie.");out.append("\nTo zestawienie literalnych fragmentów; różnice i przewagę można ocenić tylko przy porównywalnym kontekście. Brak odczytu nie oznacza braku cechy.");
  JSONObject anchor=null;if(!rows.isEmpty()){JSONArray links=new JSONArray(),values=new JSONArray();for(String key:order){JSONObject row=rows.get(key);links.put(row.getString("url"));values.put(row);}anchor=new JSONObject().put("kind","research").put("sources",links).put("read_sources",values).put("research_bundle",true).put("natural_matrix066",cells);}return new ResearchPair062.Result(out.toString(),anchor);
 }
}
