package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
final class ResearchPair062{
 static final String HOLD="Podaj dwa różne publiczne tematy i wspólne kryterium, np. „Porównaj w internecie Godot i Unity pod kątem licencji”. Nie wysyłam prywatnego kontekstu.";
 static String safe(String x){if(!x.matches("[\\p{L}\\p{N}_ .+()-]{2,65}")||Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|konto|prywatn\\w*|dane|hasl\\w*)\\b").matcher(ResearchPolicy.fold(x)).find())return null;return ResearchRefine061.safe(x);}
 static String[] request(String text){if(text==null||!Pattern.compile("(?iu)^(?:porównaj|porownaj|zestaw)\\s+(?:mi\\s+)?(?:w\\s+internecie|w\\s+sieci)\\b").matcher(text.trim()).find())return null;if(text.length()>240)return new String[0];Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj|zestaw)\\s+(?:mi\\s+)?(?:w\\s+internecie|w\\s+sieci)\\s+(.{2,65}?)\\s+(?:i|oraz|z)\\s+(.{2,65}?)\\s+(?:pod\\s+kątem|pod\\s+katem|według|wedlug)\\s+(.{2,65})").matcher(text.trim().replaceFirst("[ .!?]+$",""));if(!m.matches())return new String[0];String a=safe(m.group(1).trim().replaceAll("\\s+"," ")),b=safe(m.group(2).trim().replaceAll("\\s+"," ")),f=safe(m.group(3).trim().replaceAll("\\s+"," "));if(a==null||b==null||f==null||ResearchPolicy.fold(a).equals(ResearchPolicy.fold(b)))return new String[0];return new String[]{a,b,f};}
 static Set<String> words(String text){Set<String> result=new HashSet<>();Matcher m=Pattern.compile("[a-z0-9]+").matcher(ResearchPolicy.fold(text));while(m.find())result.add(m.group());return result;}
 static String[] facet(String f){switch(ResearchPolicy.fold(f)){
  case "licencji":case "licencja":return new String[]{"license","license","licence","licencja","licencji"};
  case "ceny":case "kosztow":return new String[]{"price","price","pricing","cost","cena","koszt"};
  case "wymagan sprzetowych":return new String[]{"system requirements","system requirements","wymagania sprzetowe","minimum requirements"};
  default:return new String[]{f,f};}}
 static String quote(JSONObject row,String topic,String[] aliases){Set<String> keys=words(topic);for(String value:ResearchAudit059.passages(row)){String[] tokens=value.split("\\s+");for(int at=0;at<tokens.length;at++){String chunk=String.join(" ",Arrays.copyOfRange(tokens,at,Math.min(tokens.length,at+22)));Set<String> w=words(chunk);if(chunk.length()<30||chunk.length()>350||!w.containsAll(keys))continue;for(int j=1;j<aliases.length;j++)if(w.containsAll(words(aliases[j])))return chunk;}}return null;}
 static final class Result{final String text;final JSONObject evidence;Result(String t,JSONObject e){text=t;evidence=e;}}
 static Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=3)return new Result(HOLD,null);String a=spec[0],b=spec[1],f=spec[2];String[] facets=facet(f);if(ResearchRefine061.safe(a+" "+facets[0])==null||ResearchRefine061.safe(b+" "+facets[0])==null)return new Result(HOLD,null);
  StringBuilder out=new StringBuilder("Porównanie publicznych tematów: "+a+" i "+b+". Kryterium: "+f+".\nSzukam osobno dla obu tematów, nie wybieram zwycięzcy bez dowodów.");
  JSONArray links=new JSONArray(),rows=new JSONArray();Set<String> seen=new HashSet<>();boolean shared=false,complete=true;
  for(int side=0;side<2;side++){String topic=side==0?a:b;ResearchStop059.check();progress.report("Porównuję publiczny temat: "+topic);String q=topic+" "+facets[0];PublicResearch.Result r=PublicResearch.runQuestion(q,q,progress,(url,title,body)->preview.show(url,topic+" — "+title,body.replace("źródło [S","odczyt [R")));ResearchStop059.check();out.append("\n\n"+topic+":");int count=0;
   for(int j=0;j<Math.min(r.links.length(),r.readSources.length())&&count<2;j++){String url=r.links.optString(j);JSONObject row=r.readSources.optJSONObject(j);if(row==null||!url.equals(row.optString("url")))continue;try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}String val=quote(row,topic,facets);if(val==null)continue;if(!seen.add(url))shared=true;links.put(url);JSONObject saved=new JSONObject().put("kind","web").put("url",url).put("excerpts",new JSONArray().put(val)).put("citation_indexes",new JSONArray().put(0)).put("research_pair_side063",side);if(row.has("read_at_epoch_ms"))saved.put("read_at_epoch_ms",row.get("read_at_epoch_ms"));rows.put(saved);count++;out.append("\n[S"+links.length()+"] "+url+"\n• „"+val+"”");}
   if(count==0){complete=false;out.append("\nNie znalazłem odczytanego fragmentu zawierającego temat i wspólne kryterium. Nie zgaduję.");}}
  out.append(complete?"\nOba tematy mają odczytane fragmenty z kryterium. To dowody tekstowe, nie gwarancja prawdziwości ani kompletna ocena przewagi.":"\nPorównanie niepełne: nie mam wystarczających dowodów dla obu stron.");
  if(shared)out.append("\nCo najmniej jeden adres pojawił się po obu stronach; nie jest to niezależne potwierdzenie.");
  JSONObject evidence=links.length()==0?null:new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true).put("research_pair062",true).put("research_pair_topics062",new JSONArray().put(a).put(b)).put("research_pair_facet062",f);
  return new Result(out.toString(),evidence);
 }
}
