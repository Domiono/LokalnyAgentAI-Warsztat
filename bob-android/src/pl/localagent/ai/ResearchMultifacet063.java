package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ResearchMultifacet063{
 static final String HOLD="Podaj dwa publiczne tematy oraz dwa różne kryteria: licencja, cena albo wymagania sprzętowe. Nie wysyłam prywatnego kontekstu.";
 static String facet(String f){switch(f){case "licencji":case "licencja":return "licencji";case "ceny":case "cena":case "kosztow":return "ceny";case "wymagan sprzetowych":case "wymagania sprzetowe":return "wymagan sprzetowych";default:return null;}}
 static String[] request(String t){
  if(t==null||t.length()>240)return null;
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj|zestaw)\\s+(?:mi\\s+)?(?:w\\s+internecie|w\\s+sieci)\\s+(.{2,65}?)\\s+(?:i|oraz|z)\\s+(.{2,65}?)\\s+(?:pod\\s+kątem|pod\\s+katem|według|wedlug)\\s+(.{2,65})").matcher(t.trim().replaceFirst("[ .!?]+$",""));
  if(!m.matches())return null;String[] bits=NaturalChat.fold(m.group(3)).split("\\s+(?:i|oraz)\\s+");if(bits.length!=2)return null;String f=facet(bits[0]),g=facet(bits[1]);if(f==null&&g==null)return null;
  String a=ResearchPair062.safe(m.group(1).trim()),b=ResearchPair062.safe(m.group(2).trim());if(a==null||b==null||NaturalChat.fold(a).equals(NaturalChat.fold(b))||f==null||g==null||f.equals(g))return new String[0];return new String[]{a,b,f,g};
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=4)return new ResearchPair062.Result(HOLD,null);String a=spec[0],b=spec[1],f=spec[2],g=spec[3];
  JSONArray links=new JSONArray(),rows=new JSONArray();StringBuilder out=new StringBuilder("Porównanie: "+a+" i "+b+", dwa kryteria.");int complete=0;
  for(String criterion:new String[]{f,g}){
   ResearchStop059.check();progress.report("Sprawdzam kryterium: "+criterion);
   ResearchPair062.Result r=ResearchPair062.run(new String[]{a,b,criterion},progress,preview);ResearchStop059.check();out.append("\n\nKryterium: ").append(criterion);int[] counts={0,0};
   if(r.evidence!=null){JSONArray src=r.evidence.getJSONArray("sources"),read=r.evidence.getJSONArray("read_sources");for(int i=0;i<Math.min(src.length(),read.length());i++){
     String url=src.getString(i);JSONObject row=read.getJSONObject(i);int side=row.optInt("research_pair_side063",-1);if(!row.optString("url").equals(url)||side<0||side>1)continue;try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
     row.put("research_multi_facet063",criterion);links.put(url);rows.put(row);counts[side]++;out.append("\n").append(side==0?a:b).append(" [S").append(links.length()).append("] ").append(url).append("\n• „").append(row.getJSONArray("excerpts").getString(0)).append("”");
   }}
   for(int i=0;i<2;i++)if(counts[i]==0)out.append("\n").append(i==0?a:b).append(": brak potwierdzonego odczytu dla tego kryterium.");else complete++;
  }
  out.append("\nPotwierdzone pola porównania: ").append(complete).append("/4. Nie zgaduję brakujących danych; powtarzający się adres nie jest niezależnym źródłem.");
  JSONObject evidence=links.length()==0?null:new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true).put("research_multi063",true).put("research_multi_topics063",new JSONArray().put(a).put(b)).put("research_multi_facets063",new JSONArray().put(f).put(g));
  return new ResearchPair062.Result(out.toString(),evidence);
 }
}
