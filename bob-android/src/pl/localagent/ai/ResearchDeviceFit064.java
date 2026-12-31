package pl.localagent.ai;
import java.math.*;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
final class ResearchDeviceFit064{
 static final String HOLD="Najpierw wyszukaj jednoznaczne wymagania RAM programu lub porównaj dwa programy. Nie wysyłam parametrów urządzenia do internetu.";
 static final BigDecimal GIB=new BigDecimal(1073741824L),GB=new BigDecimal(1000000000L);
 static final Pattern PAT=Pattern.compile("(?:mam ([0-9]{1,4}(?:[.,][0-9]{1,3})?) (gb|gib) (?:wolnego )?ram(?:-u)?[, ]+czy (?:mi )?wystarczy(?: do tego)?|czy wystarczy(?: mi)? ([0-9]{1,4}(?:[.,][0-9]{1,3})?) (gb|gib) (?:wolnego )?ram(?:-u)?(?: do tego)?)");
 static class Req{final String mode;final BigDecimal amount;Req(String m,BigDecimal a){mode=m;amount=a;}}
 static Req request(String text){
  if(text==null||text.length()>150)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(Arrays.asList("czy moj ram wystarczy","czy wystarczy mi ram","sprawdz czy mam wystarczajaco ram","sprawdz czy wolna pamiec ram wystarczy").contains(t))return new Req("live",null);
  Matcher m=PAT.matcher(t);if(!m.matches())return null;
  BigDecimal v=new BigDecimal((m.group(1)!=null?m.group(1):m.group(3)).replace(',','.'));String unit=m.group(2)!=null?m.group(2):m.group(4);
  return v.compareTo(new BigDecimal(".001"))>=0&&v.compareTo(new BigDecimal("4096"))<=0?new Req("given",v.multiply(unit.equals("gib")?GIB:GB)):new Req("invalid",null);
 }
 static String fmt(BigDecimal b,BigDecimal unit){return b.divide(unit,2,RoundingMode.HALF_EVEN).toPlainString();}
 static String answer(JSONObject a,Req req,long live){
  if(req.mode.equals("invalid"))return "Podaj dodatnią ilość wolnego RAM-u (GB lub GiB).";
  try{
   if(a==null||!a.optString("kind").equals("research"))return HOLD;
   JSONArray topics;
   if(a.optBoolean("research_pair062")){topics=a.getJSONArray("research_pair_topics062");if(topics.length()!=2||NaturalChat.fold(topics.getString(0)).equals(NaturalChat.fold(topics.getString(1))))return HOLD;}
   else if(a.optString("adaptive_criterion064").equals("requirements"))topics=new JSONArray().put(a.getString("research_topic061"));
   else return HOLD;
   List<Map<BigDecimal,Set<Integer>>> values=new ArrayList<>();for(int i=0;i<topics.length();i++){if(ResearchPair062.safe(topics.getString(i))==null)return HOLD;values.add(new TreeMap<>());}
   JSONArray urls=a.getJSONArray("sources"),rows=a.getJSONArray("read_sources");if(urls.length()<1||urls.length()>4||urls.length()!=rows.length())return HOLD;
   Map<String,Integer> seen=new HashMap<>();
   for(int i=0;i<urls.length();i++){
    String u=urls.getString(i);JSONObject row=rows.getJSONObject(i);if(!u.equals(row.optString("url")))return HOLD;URI uri=new URI(u);PublicWeb.validate(uri);
    if(topics.length()==2&&!(row.opt("research_pair_side063") instanceof Integer))return HOLD;
    int side=topics.length()==2?row.getInt("research_pair_side063"):0;if(side<0||side>=topics.length())return HOLD;
    String key=PublicResearch.host(u)+":"+uri.getPort()+":"+uri.getRawPath()+":"+uri.getRawQuery();
    if(seen.containsKey(key)&&seen.get(key)!=side)return HOLD;seen.put(key,side);
    for(String q:ResearchAudit059.quoted(row)){
     if(!ResearchPair062.words(q).containsAll(ResearchPair062.words(topics.getString(side))))continue;
     String[] metric=ResearchPairRam063.extract(q);if(metric==null)continue;BigDecimal b=new BigDecimal(metric[0]).multiply(metric[1].equals("gib")?GIB:GB);
     values.get(side).computeIfAbsent(b,k->new TreeSet<>()).add(i+1);
    }
   }
   if(values.stream().allMatch(Map::isEmpty))return HOLD;
   BigDecimal amount=req.mode.equals("live")&&live>0?new BigDecimal(live):req.amount;
   if(amount==null||amount.signum()<=0)return "Nie odczytałem dostępnej pamięci RAM. Podaj np. „Mam 5 GB wolnego RAM, czy wystarczy?”";
   StringBuilder out=new StringBuilder((req.mode.equals("live")?"Odczyt systemu":"Podana ilość pamięci")+": "+fmt(amount,GIB)+" GiB ("+fmt(amount,GB)+" GB). Porównuję lokalnie.");
   for(int i=0;i<topics.length();i++){
    String t=topics.getString(i);Map<BigDecimal,Set<Integer>> data=values.get(i);
    if(data.size()!=1){out.append("\n"+t+": "+(data.isEmpty()?"brak jednoznacznego minimum RAM":"sprzeczne wymagania w odczytach")+". Nie oceniam.");continue;}
    BigDecimal need=data.keySet().iterator().next(),gap=amount.subtract(need);
    String delta=gap.signum()!=0&&gap.abs().compareTo(GIB.multiply(new BigDecimal(".01")))<0?"<0.01":fmt(gap.abs(),GIB);
    String result=gap.signum()==0?"równe minimum":(gap.signum()>0?"zapas ":"brakuje ")+delta+" GiB";
    out.append("\n"+t+": "+result+"; odczytane minimum "+fmt(need,GIB)+" GiB ("+fmt(need,GB)+" GB). ");
    List<String> ids=new ArrayList<>();for(int id:data.get(need))ids.add("[S"+id+"]");out.append(String.join(", ",ids));
   }
   return out.append("\nTo porównanie dostępnej pamięci z zapisanym minimum z dokumentacji/strony, nie test uruchomienia. Minimum może dotyczyć całkowitego RAM-u; nie sprawdziłem procesora, GPU, systemu ani rzeczywistego zużycia.").toString();
  }catch(Exception e){return HOLD;}
 }
}
