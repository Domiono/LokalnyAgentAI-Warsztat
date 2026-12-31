package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
final class GithubCandidates062{
 static final String HOLD="Podaj publiczny temat bez prywatnych danych, np. „Znajdź gotowe rozwiązanie Godot pathfinding na GitHubie”. Nie wysyłam prywatnego kontekstu.";
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)^(?:znajdź|znajdz|poszukaj|wyszukaj)\\s+(?:mi\\s+)?gotow(?:e|ego)\\s+(?:rozwiązani|rozwiazani)(?:e|a)\\s+(.+)\\s+na\\s+(?:GitHubie|GitHub)[?!]?$").matcher(text.trim());
  if(!m.matches())return null;String q=m.group(1).trim().replaceAll("\\s+"," ");String valid=ResearchPair062.safe(q);return valid==null?"":valid;
 }
 interface Progress{void update(String msg);}
 static GithubIssueDetail060.Result run(String q,Progress progress)throws Exception{
  if(q.isEmpty())return new GithubIssueDetail060.Result(HOLD,null);
  JSONObject result;try{result=PublicSearch.specialized("github",q);}catch(Exception e){return new GithubIssueDetail060.Result("Nie uzyskałem publicznych kandydatów GitHub. Nie zgaduję.",null);}
  JSONArray rows=result.getJSONArray("links");List<String> candidates=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=0;i<Math.min(5,rows.length());i++)try{
   URI u=new URI(rows.getJSONObject(i).getString("url"));String path=PublicWeb.validate(u);
   if(!"github.com".equals(u.getHost())||!path.matches("/"+GithubIssues056.REPO)||!seen.add(path.toLowerCase(Locale.ROOT)))continue;candidates.add(path.substring(1));
  }catch(Exception e){}
  StringBuilder out=new StringBuilder("Wyszukałem gotowe publiczne rozwiązania na GitHubie: "+q+". Sprawdzam maksymalnie dwa pierwsze różne repozytoria, nie instaluję kodu.");
  JSONArray links=new JSONArray();int verified=0;
  for(int i=0;i<Math.min(2,candidates.size());i++){String repo=candidates.get(i);if(progress!=null)progress.update("Sprawdzam metadane i README: "+repo);
   try{GithubIssueDetail060.Result r=GithubOverview061.run(new String[]{repo,"0"},null);out.append("\n\n").append(r.answer);verified++;
    JSONArray extra=r.anchor.getJSONArray("links");for(int j=0;j<extra.length();j++)links.put(extra.getJSONObject(j));
   }catch(Exception e){out.append("\n\nNie potwierdziłem danych repozytorium ").append(repo).append(".");}
  }
  out.append("\n\nPotwierdzone metadane: ").append(verified).append("/").append(Math.min(2,candidates.size())).append("; dalsi kandydaci bez oceny: ").append(Math.max(0,candidates.size()-2)).append(".");
  out.append("\n\nTo wstępna lista, nie wybór najlepszego rozwiązania. Sprawdź zgodność wersji, treść licencji i wymagania przed użyciem.");
  return new GithubIssueDetail060.Result(out.toString(),links.length()==0?null:new JSONObject().put("kind","search").put("scope","repo_candidates062").put("query",q).put("links",links));
 }
}
