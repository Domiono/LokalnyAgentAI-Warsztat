package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
final class ResearchPlatform064{
 static final String HOLD="Podaj nazwę jednego publicznego programu i system, np. „Czy Godot działa na Androidzie?”. Nie wysyłam prywatnego kontekstu.";
 static String platform(String s){switch(s.toLowerCase(Locale.ROOT)){case "android":case "androidzie":return "Android";case "windows":case "windowsie":return "Windows";case "linux":case "linuxie":return "Linux";default:return "macOS";}}
 static boolean safe(String t){return t!=null&&ResearchPair062.safe(t)!=null&&!Pattern.compile("\\b(?:bob|lokalnyagentai|mnie|mam|plik\\w*|projekt\\w*|adres\\w*|konto\\w*)\\b").matcher(ResearchPolicy.fold(t)).find();}
 static String[] request(String text,JSONObject a){
  if(text==null||text.length()>150)return null;String t=text.trim().replaceAll("[ .!?]+$","").replaceAll("\\s+"," ");
  Matcher m=Pattern.compile("(?iu)czy (.{2,65}?) (?:działa|dziala|jest dostępny|jest dostepny) na (Androidzie|Android|Windowsie|Windows|Linuxie|Linux|macOS)").matcher(t);
  if(m.matches())return safe(m.group(1))?new String[]{m.group(1),platform(m.group(2))}:new String[0];
  m=Pattern.compile("(?iu)a na (Androidzie|Android|Windowsie|Windows|Linuxie|Linux|macOS)(?: też| tez)?").matcher(t);
  if(m.matches()){String topic=a!=null&&"research".equals(a.optString("kind"))?a.optString("platform_topic064"):null;return safe(topic)?new String[]{topic,platform(m.group(1))}:new String[0];}return null;
 }
 static List<String[]> claims(JSONObject row,String topic,String platform){
  String os=platform.equals("Android")?"android(?:zie|a)?":platform.equals("Windows")?"windows(?:ie|a)?":platform.equals("Linux")?"linux(?:ie|a)?":"macos";
  String base=Pattern.quote(ResearchPolicy.fold(topic))+"\\s+";
  String yes=base+"(?:dziala na|jest dostepny na|obsluguje|supports|runs on|is available on)\\s+"+os;
  String no=base+"(?:nie dziala na|nie jest dostepny na|nie obsluguje|does not support|does not run on|is not available on)\\s+"+os;
  List<String[]> out=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(String p:ResearchAudit059.passages(row))for(String q:p.split("(?<=[.!?])\\s+")){
    String qt=q.trim(),t=ResearchPolicy.fold(qt).replaceAll("\\s+"," ").replaceAll("[.!]+$","");
    if(qt.length()<12||qt.length()>350||qt.endsWith("?"))continue;
    String value=t.matches(no)?"no":t.matches(yes)?"yes":null;
    if(value!=null&&seen.add(value+" "+qt))out.add(new String[]{value,qt});if(out.size()==3)return out;
  }return out;
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=2)return new ResearchPair062.Result(HOLD,null);
  String topic=spec[0],platform=spec[1];String[] queries={topic+" "+platform+" obsluga systemu",topic+" "+platform+" supported platforms"};
  for(String q:queries){String c=ResearchPolicy.explicitReadQuery("Przeszukaj internet "+q);if(c==null||c.isEmpty())return new ResearchPair062.Result(HOLD,null);}
  JSONArray links=new JSONArray(),rows=new JSONArray();Set<String> hosts=new HashSet<>(),seen=new LinkedHashSet<>(),values=new HashSet<>();
  int attempts=0;StringBuilder out=new StringBuilder(topic+" na "+platform+": sprawdzam wyraźne deklaracje obsługi systemu.");
  for(String q:queries){if(hosts.size()>=2)break;ResearchStop059.check();attempts++;progress.report(attempts==1?"Sprawdzam obsługę "+platform:"Za mało deklaracji, sprawdzam inne zapytanie…");
   PublicResearch.Result r=PublicResearch.runMore(q,q,progress,preview,seen);ResearchStop059.check();
   for(int i=0;i<Math.min(r.links.length(),r.readSources.length());i++){String u=r.links.optString(i);
    try{PublicWeb.validate(new URI(u));}catch(Exception e){continue;}
    if(!seen.add(u))continue;String host=PublicResearch.host(u);JSONObject row=r.readSources.optJSONObject(i);if(hosts.contains(host)||row==null||!u.equals(row.optString("url")))continue;
    List<String[]> c=claims(row,topic,platform);if(c.isEmpty())continue;hosts.add(host);links.put(u);
    JSONArray excerpts=new JSONArray(),indexes=new JSONArray();out.append("\n[S"+links.length()+"] "+u);for(String[] x:c){indexes.put(excerpts.length());excerpts.put(x[1]);values.add(x[0]);out.append("\n• „"+x[1]+"”");}
    JSONObject saved=new JSONObject().put("kind","web").put("url",u).put("excerpts",excerpts).put("citation_indexes",indexes);if(row.has("read_at_epoch_ms"))saved.put("read_at_epoch_ms",row.get("read_at_epoch_ms"));rows.put(saved);
    if(hosts.size()>=2)break;
   }
  }
  out.append(values.isEmpty()?"\nNie znalazłem jednoznacznej deklaracji obsługi. Nie zgaduję.":values.size()>1?"\nOdczytane deklaracje są sprzeczne. Nie potwierdzam zgodności.":values.contains("yes")?"\nOdczytane źródło lub źródła deklarują obsługę tego systemu.":"\nOdczytane źródło lub źródła deklarują brak obsługi tego systemu.");
  if(hosts.size()==1)out.append("\nTylko jedna domena z jednoznaczną deklaracją.");
  out.append("\nTo deklaracje z zachowanych fragmentów, nie test instalacji ani gwarancja obsługi konkretnej wersji systemu lub sprzętu.");
  JSONObject a=ResearchMore054.anchor(queries[0],new PublicResearch.Result(out.toString(),links,rows),seen,attempts).put("platform_topic064",topic).put("platform064",platform).put("research_topic061",topic);
  return new ResearchPair062.Result(out.toString(),a);
 }
}
