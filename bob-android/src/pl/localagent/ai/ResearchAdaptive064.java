package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ResearchAdaptive064{
 static final String HOLD="Podaj jeden publiczny produkt, program lub temat. Nie wysyłam prywatnego kontekstu ani nie zgaduję.";
 static final String[][] CRITERIA={{"price","cena","cena koszt","pricing cost","cena","ceny","koszt","cost","price","pricing","free","bezpłatny","darmowy"},{"license","licencja","licencja warunki","license terms","licencja","licencji","license","licence"},{"requirements","wymagania sprzętowe","wymagania sprzętowe","system requirements","system requirements","minimum requirements","wymagania sprzętowe","wymagania systemowe","minimum ram","minimalna pamięć ram"}};
 static final String[] PREFIX={"(?:ile kosztuje|jaka jest cena) (.+)","(?:jaka jest licencja|jaką licencję ma|jaka licencje ma) (.+)","(?:jakie wymagania(?: sprzętowe| sprzetowe| systemowe)? ma|jakie są wymagania(?: sprzętowe| sprzetowe| systemowe)?|jakie sa wymagania(?: sprzętowe| sprzetowe| systemowe)?) (.+)"};
 static String[] request(String text){
  if(text==null||text.length()>180||CurrentResearch066.request(text)!=null)return null;String t=text.trim().replaceAll("[ .!?]+$","").replaceAll("\\s+"," ");
  if(t.matches(".*[,;].*")||Pattern.compile("(?iu)\\b(?:oraz|i ile|i jaka|i jakie|a ile)\\b").matcher(t).find())return null;
  for(int i=0;i<PREFIX.length;i++){Matcher m=Pattern.compile("(?iu)"+PREFIX[i]).matcher(t);
   if(m.matches()){String topic=ResearchPair062.safe(m.group(1).trim());
    if(topic==null||Pattern.compile("\\b(?:bob|lokalnyagentai|mnie|mam|plik\\w*|projekt\\w*|adres\\w*|konto\\w*)\\b").matcher(ResearchPolicy.fold(topic)).find())return new String[0];
    return new String[]{topic,CRITERIA[i][0]};}}
  return null;
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=2)return new ResearchPair062.Result(HOLD,null);
  String topic=spec[0];String[] c=null;for(String[] row:CRITERIA)if(row[0].equals(spec[1]))c=row;
  if(c==null)return new ResearchPair062.Result(HOLD,null);
  String label=c[1];String[] qs={topic+" "+c[2],topic+" "+c[3]};
  for(String q:qs){String checked=ResearchPolicy.explicitReadQuery("Przeszukaj internet "+q);if(checked==null||checked.isEmpty())return new ResearchPair062.Result(HOLD,null);}
  String[] aliases=new String[c.length-3];aliases[0]=label;System.arraycopy(c,4,aliases,1,c.length-4);
  JSONArray links=new JSONArray(),rows=new JSONArray();Set<String> hosts=new HashSet<>(),seen=new LinkedHashSet<>();
  StringBuilder out=new StringBuilder(topic+" — "+label+". Sprawdzam odczytane fragmenty, nie same wyniki wyszukiwarki.");
  int attempts=0;
  for(String q:qs){
   if(hosts.size()>=2)break;ResearchStop059.check();attempts++;
   progress.report(attempts==1?"Szukam według kryterium: "+label:"Za mało odczytów, sprawdzam inne zapytanie…");
   PublicResearch.Result r=PublicResearch.runMore(q,q,progress,preview,seen);ResearchStop059.check();
   for(int i=0;i<Math.min(r.links.length(),r.readSources.length());i++){
    String u=r.links.optString(i);
    try{PublicWeb.validate(new URI(u));}catch(Exception e){continue;}
    if(!seen.add(u))continue;JSONObject row=r.readSources.optJSONObject(i);if(row==null||!u.equals(row.optString("url")))continue;
    String host=PublicResearch.host(u);if(hosts.contains(host))continue;
    List<String> quotes;boolean uncertain=false;
    if(spec[1].equals("price")){ResearchPriceContext069.Result selected=ResearchPriceContext069.select(row,topic,Arrays.copyOfRange(aliases,1,aliases.length));quotes=selected.quotes;uncertain=selected.uncertain;}
    else{String quote=ResearchPair062.quote(row,topic,aliases);quotes=quote==null?Collections.emptyList():Collections.singletonList(quote);}
    if(quotes.isEmpty())continue;
    hosts.add(host);links.put(u);JSONArray indexes=new JSONArray();for(int k=0;k<quotes.size();k++)indexes.put(k);
    JSONObject saved=new JSONObject().put("kind","web").put("url",u).put("excerpts",new JSONArray(quotes)).put("citation_indexes",indexes);if(row.has("read_at_epoch_ms"))saved.put("read_at_epoch_ms",row.get("read_at_epoch_ms"));
    if(spec[1].equals("price"))saved.put("body_indexes",new JSONArray(indexes.toString())).put("price_context069",uncertain);
    rows.put(saved);out.append("\n[S"+links.length()+"] "+u);for(String v:quotes)out.append("\n• „"+v+"”");
    if(uncertain)out.append("\nW odczycie są dodatkowe lub niepełne warunki ceny. Nie przeliczam jej bez rozstrzygnięcia warunków.");if(hosts.size()>=2)break;
   }
  }
  out.append(links.length()==0?"\nNie potwierdziłem fragmentu odpowiadającego tematowi i kryterium. Nie zgaduję.":hosts.size()==1?"\nMam tylko jeden pasujący odczyt; nie potwierdziłem go na innej domenie.":"\nMam dwa pasujące odczyty z różnych domen; nie oznacza to niezależności ani kompletnej weryfikacji.");
  if(spec[1].equals("price")){
   boolean monthly=false,uncertain=false;Set<String> values=new HashSet<>();
   for(int i=0;i<rows.length();i++){JSONObject saved=rows.getJSONObject(i);uncertain|=saved.optBoolean("price_context069");JSONArray passages=saved.getJSONArray("excerpts");
    for(int k=0;k<passages.length();k++){String v=passages.getString(k);monthly|=ResearchPriceTotal064.AMOUNT.matcher(NaturalChat.fold(v)).find();String[] value=ResearchPriceTotal064.extract(v);if(value==null)uncertain=true;else values.add(String.join(" ",value));}}
   if(monthly&&(uncertain||values.size()!=1))out.append("\nNie potwierdziłem jednej porównywalnej stawki miesięcznej. Zachowuję pełne warunki i różne ceny.");
  }
  out.append("\nLiczba prób wyszukiwania: "+attempts+". To zachowane fragmenty, nie pełna ocena aktualności.");
  JSONObject anchor=ResearchMore054.anchor(qs[0],new PublicResearch.Result(out.toString(),links,rows),seen,attempts).put("research_topic061",topic).put("adaptive_criterion064",spec[1]);
  return new ResearchPair062.Result(out.toString(),anchor);
 }
}
