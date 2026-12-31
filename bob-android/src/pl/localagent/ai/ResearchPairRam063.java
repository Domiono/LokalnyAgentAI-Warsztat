package pl.localagent.ai;
import java.math.BigDecimal;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ResearchPairRam063{
 static final String HOLD="Nie potwierdziłem porównywalnego minimum RAM dla obu tematów. Potrzebuję osobnych odczytanych źródeł z jednoznaczną wartością i tą samą jednostką (GB albo GiB). Nie zgaduję.";
 static final String N="([0-9]{1,4}(?:[.,][0-9]{1,2})?)\\s*(gb|gib)\\b";
 static final Pattern PAT=Pattern.compile("\\b(?:minimum(?: ram| pamieci ram)|minimaln[aejy] (?:pamiec )?ram)\\s*[:=]?\\s*"+N+"(?:\\s+ram\\b)?|\\bminimum(?: of)?\\s+"+N+"\\s+ram\\b");
 static boolean request(String t){return Arrays.asList("ktory wymaga wiecej ram i o ile","o ile wiecej ram potrzebuje jeden od drugiego","porownaj minimalne wymagania ram","jaka jest roznica minimalnego ram").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 static String[] extract(String source){
  String t=NaturalChat.fold(source);if(Pattern.compile("\\b(?:vram|video ram|gpu memory|pamiec graficzna|recommended|zalecan\\w*)\\b").matcher(t).find())return null;
  Matcher count=Pattern.compile(N).matcher(t);int n=0;while(count.find())n++;if(n!=1)return null;
  Matcher m=PAT.matcher(t);if(!m.find())return null;BigDecimal value=new BigDecimal((m.group(1)!=null?m.group(1):m.group(3)).replace(',','.'));String unit=m.group(2)!=null?m.group(2):m.group(4);if(m.find()||value.compareTo(new BigDecimal("0.1"))<0||value.compareTo(new BigDecimal("4096"))>0)return null;
  return new String[]{value.stripTrailingZeros().toPlainString(),unit};
 }
 static String answer(JSONObject a){
  try{
   if(a==null||!a.optString("kind").equals("research")||!a.optBoolean("research_pair062"))return HOLD;
   JSONArray topics=a.getJSONArray("research_pair_topics062"),links=a.getJSONArray("sources"),rows=a.getJSONArray("read_sources");
   if(topics.length()!=2||ResearchPair062.safe(topics.getString(0))==null||ResearchPair062.safe(topics.getString(1))==null||NaturalChat.fold(topics.getString(0)).equals(NaturalChat.fold(topics.getString(1)))||links.length()!=rows.length()||links.length()<2||links.length()>4)return HOLD;
   List<Set<String>> values=Arrays.asList(new HashSet<>(),new HashSet<>()),urls=Arrays.asList(new HashSet<>(),new HashSet<>());List<Set<Integer>> ids=Arrays.asList(new TreeSet<>(),new TreeSet<>());
   for(int i=0;i<links.length();i++){String url=links.getString(i);JSONObject row=rows.getJSONObject(i);if(!row.optString("url").equals(url)||!(row.opt("research_pair_side063") instanceof Integer))return HOLD;int side=row.getInt("research_pair_side063");if(side<0||side>1)return HOLD;PublicWeb.validate(new URI(url));urls.get(side).add(url);
    for(String quote:ResearchAudit059.quoted(row)){if(!ResearchPair062.words(quote).containsAll(ResearchPair062.words(topics.getString(side))))continue;String[] metric=extract(quote);if(metric!=null){values.get(side).add(metric[0]+" "+metric[1]);ids.get(side).add(i+1);}}
   }
   if(!Collections.disjoint(urls.get(0),urls.get(1))||values.get(0).size()!=1||values.get(1).size()!=1)return HOLD;
   String[] x=values.get(0).iterator().next().split(" "),y=values.get(1).iterator().next().split(" ");if(!x[1].equals(y[1]))return HOLD;String unit=x[1].equals("gib")?"GiB":"GB";BigDecimal v=new BigDecimal(x[0]),w=new BigDecimal(y[0]);StringBuilder b=new StringBuilder();
   for(int i=0;i<2;i++){if(i>0)b.append("\n");b.append(topics.getString(i)).append(": minimum ").append(i==0?x[0]:y[0]).append(" ").append(unit).append(" ");boolean first=true;for(int s:ids.get(i)){if(!first)b.append(", ");first=false;b.append("[S").append(s).append("]");}}
   b.append("\nRóżnica minimum RAM: ").append(v.subtract(w).abs().stripTrailingZeros().toPlainString()).append(" ").append(unit).append(". ").append(v.compareTo(w)==0?"Wartości są równe.":topics.getString(v.compareTo(w)>0?0:1)+" wymaga więcej według tych fragmentów.");
   return b.append("\nTo arytmetyka na zapisanych wymaganiach, nie pomiar zużycia pamięci ani test zgodności urządzenia.").toString();
  }catch(Exception e){return HOLD;}
 }
}
