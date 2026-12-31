package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Recovery only after successful general results but no actual matching body text. */
final class ResearchRecovery065{
 static final String PREFIX="Wyniki wyszukiwania: Publiczne wyniki DuckDuckGo (HTML, bez logowania).";
 static PublicResearch.Result run(String question,String q,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  Set<String> visited=new LinkedHashSet<>();
  PublicResearch.Preview observe=(url,title,body)->{if(PublicResearch.resourceKey(url)!=null)visited.add(url);preview.show(url,title,body);};
  PublicResearch.Result first=PublicResearch.runMore(question,q,progress,observe,Collections.emptySet(),true);
  for(int z=0;z<first.readSources.length();z++){JSONObject row=first.readSources.optJSONObject(z);if(row!=null&&Boolean.TRUE.equals(row.opt(ResearchTableRows069.KEY)))return first;}
  boolean providerOk=(first.text.startsWith(PREFIX)||first.text.contains("Zakres: "+PREFIX.substring("Wyniki wyszukiwania: ".length())))&&(!first.text.contains("Nieudane: limit")||first.text.contains("Nieudane: limit 0, błąd odczytu 0,"));
  boolean contextual=false;for(int z=0;z<first.readSources.length();z++){JSONObject row=first.readSources.optJSONObject(z);if(row!=null&&row.has("section_context066"))contextual=true;}
  if(providerOk&&!contextual&&(first.links.length()==0||first.text.contains("Pierwszeństwo pełnych dopasowań: 0;"))){
   ResearchBilingual067.Plan bilingual=ResearchBilingual067.plan(q);
   if(bilingual!=null){
    ResearchStop059.check();progress.report("Sprawdzam także angielskie odpowiedniki techniczne…");
    String heading="Druga próba w języku angielskim, wyłącznie znane odpowiedniki: "+String.join(", ",bilingual.changes)+". ";
    try{
     JSONObject result=PublicSearch.general(bilingual.target);
     PublicResearch.Result second=PublicResearch.readRecovery065(bilingual.target,bilingual.target,result,progress,(u,t,b)->observe.show(u,t,b.replace("źródło [S","odczyt [R")),visited);
     ResearchStop059.check();
     if(second.links.length()>0&&!second.text.contains("Pierwszeństwo pełnych dopasowań: 0;"))return new PublicResearch.Result(heading+"Cytuję rzeczywiste fragmenty w języku źródła.\n"+second.text,second.links,second.readSources);
    }catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){ResearchStop059.check();}
    return new PublicResearch.Result(heading+"Nie potwierdziłem mocniejszego odczytu. Zachowuję wynik pierwszej próby.\n"+first.text,first.links,first.readSources);
   }
  }
  if(first.links.length()>0&&first.text.contains("Zakres: "+PREFIX.substring("Wyniki wyszukiwania: ".length()))&&(!first.text.contains("Nieudane: limit")||first.text.contains("Nieudane: limit 0, błąd odczytu 0,"))){
   String focused=ResearchFocus066.plan(q,first.readSources);
   if(focused!=null){
    ResearchStop059.check();progress.report("Słabe dopasowanie; zawężam zapytanie do dokładnej frazy: "+focused);
    try{
     JSONObject result=PublicSearch.general(focused);
     PublicResearch.Result second=PublicResearch.readRecovery065(question,q,result,progress,(u,t,b)->observe.show(u,t,b.replace("źródło [S","odczyt [R")),visited);
     ResearchStop059.check();
     if(second.links.length()>0&&!second.text.contains("Pierwszeństwo pełnych dopasowań: 0;"))return new PublicResearch.Result("Dopytałem wyszukiwarkę dokładniejszą frazą: "+focused+". Pierwsza próba miała tylko częściowe dopasowania.\n"+second.text,second.links,second.readSources);
    }catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){ResearchStop059.check();}
    return new PublicResearch.Result("Dopytałem wyszukiwarkę dokładniejszą frazą: "+focused+". Nie uzyskałem mocniejszego odczytu; zachowuję pierwsze częściowe wyniki.\n"+first.text,first.links,first.readSources);
   }
  }
  if(first.links.length()>0||!first.text.startsWith(PREFIX))return first;
  Set<String> keys=PageEvidence.localKeys(q);if(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS||ResearchRefine061.safe(q)==null)return first;
  String scope=PublicSearchPolicy.fallbackScope(q),label=scope.equals("github")?"publicznych repozytoriach GitHub":"polskiej Wikipedii";
  ResearchStop059.check();progress.report("Brak pasujących stron; sprawdzam w "+label+"…");
  JSONObject found;try{found=PublicSearch.specialized(scope,q);}
  catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){found=new JSONObject();}
  String host=scope.equals("github")?"github.com":"pl.wikipedia.org";
  JSONArray selected=new JSONArray(),candidates=found.optJSONArray("links");
  if(candidates!=null)for(int j=0;j<Math.min(5,candidates.length());j++){
   JSONObject row=candidates.optJSONObject(j);if(row==null)continue;String u=row.optString("url");
   try{if(PublicResearch.resourceKey(u)!=null&&host.equals(new URI(u).getHost()))selected.put(row);}catch(Exception e){continue;}
  }
  found.put("links",selected);
  PublicResearch.Result fallback=PublicResearch.readRecovery065(question,q,found,progress,(url,title,body)->observe.show(url,title,body.replace("źródło [S","odczyt [R")),visited);
  ResearchStop059.check();JSONArray links=new JSONArray(),rows=new JSONArray();
  StringBuilder out=new StringBuilder("Ogólne wyniki nie dały pasującego tekstu. Sprawdziłem dodatkowo tylko publiczny zakres: "+label+".");
  for(int j=0;j<Math.min(fallback.links.length(),fallback.readSources.length());j++){
   JSONObject row=fallback.readSources.optJSONObject(j);if(row==null||!fallback.links.optString(j).equals(row.optString("url")))continue;
   List<String> body=ResearchAudit059.passages(row),matches=new ArrayList<>();for(PageEvidence.Scored hit:PageEvidence.matches(body,keys,true))if(hit.found.equals(keys)&&new ResearchNumbers066(q).permits(hit.text)&&matches.size()<2)matches.add(hit.text);
   if(matches.isEmpty())continue;JSONArray ids=new JSONArray();for(int k=0;k<matches.size();k++)ids.put(k);
   // Preserve only verified indexed body passages; keep original observed
   // link metadata for the separately authorized follow-up, not a new GET.
   Set<String> unique=new LinkedHashSet<>(matches);unique.addAll(body);JSONArray passages=new JSONArray(),positions=new JSONArray();for(String v:unique){if(passages.length()>=32)break;positions.put(passages.length());passages.put(v);}
   JSONObject saved=new JSONObject().put("kind","web").put("url",row.optString("url")).put("excerpts",passages).put("citation_indexes",ids).put("body_indexes",positions);
   for(String k:new String[]{"host","read_at_epoch_ms","source_dates065","source_identity065","links",PublicReferences068.KEY,InternalReferences069.KEY})if(row.has(k))saved.put(k,row.get(k));
   links.put(row.optString("url"));rows.put(saved);out.append("\n[S"+rows.length()+"] "+row.optString("url"));for(String v:matches)out.append("\n• „"+v+"”");
  }
  out.append(rows.length()==0?"\nNadal nie potwierdziłem pasującego odczytu. Nie zgaduję odpowiedzi.":"\nTo ograniczony zakres źródeł, nie niezależne potwierdzenie kompletnej odpowiedzi.");
  return new PublicResearch.Result(out.toString(),links,rows);
 }
}
