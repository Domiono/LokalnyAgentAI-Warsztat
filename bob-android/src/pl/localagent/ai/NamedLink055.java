package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Select from persisted public link labels, leaving ambiguous matches unopened. */
final class NamedLink055 {
 static String request(String text){
  if(PublicWeb.selection(text)>0)return null;
  Matcher m=Pattern.compile("(?:teraz )?(?:otworz|przeczytaj|odczytaj|wejdz w) (?:link|odnosnik|pozycje o nazwie)\\s+(.{1,100})").matcher(NaturalChat.fold(text).replaceFirst("(?<![ .!?])[ .!?]+$",""));
  return m.matches()?m.group(1).replaceFirst("^[ \"„”]+","").replaceFirst("[ \"„”]+$",""):null;
 }
 static List<String> words(String t){List<String> out=new ArrayList<>();Matcher m=Pattern.compile("[a-z0-9]+").matcher(NaturalChat.fold(t));while(m.find())out.add(m.group());return out;}
 static final class Result{final String address,text;Result(String a,String t){address=a;text=t;}}
 static final class Match{final int number;final String label,address;Match(int i,String l,String a){number=i;label=l;address=a;}}
 static Result choose(JSONObject anchor,String query){
  JSONArray links=anchor==null?null:anchor.optJSONArray("links");String kind=anchor==null?"":anchor.optString("kind");
  if(links==null||!Arrays.asList("web","search").contains(kind))return new Result(null,"Najpierw odczytaj publiczną stronę lub wyszukaj publiczne wyniki.");
  List<String> keys=words(query);if(keys.isEmpty())return new Result(null,"Podaj nazwę linku z zapisanej listy.");
  List<Match> exact=new ArrayList<>(),candidates=new ArrayList<>();
  for(int i=0;i<Math.min(8,links.length());i++){
   JSONObject l=links.optJSONObject(i);if(l==null||!(l.opt("label") instanceof String))continue;
   String label=l.optString("label").replaceAll("[\\p{Cntrl}\\s]+"," ").trim();
   label=label.substring(0,Math.min(100,label.length()));
   String address=l.optString("url");
   try{URI u=new URI(address);PublicWeb.validate(u);
    if(kind.equals("web")){URI origin=new URI(anchor.getString("url"));PublicWeb.validate(origin);
     if(!u.getHost().toLowerCase(Locale.ROOT).replaceFirst("^www\\.","").equals(origin.getHost().toLowerCase(Locale.ROOT).replaceFirst("^www\\.","")))continue;}
   }catch(Exception e){continue;}
   List<String> parts=words(label);if(parts.isEmpty())continue;
   if(parts.equals(keys))exact.add(new Match(i+1,label,address));
   else if(parts.containsAll(keys))candidates.add(new Match(i+1,label,address));
  }
  List<Match> matches=exact.isEmpty()?candidates:exact;
  if(matches.size()==1)return new Result(matches.get(0).address,null);
  if(matches.isEmpty())return new Result(null,"Nie znalazłem nazwy linku w zapisanej liście. Nie wyszukiwałem innych stron.");
  StringBuilder out=new StringBuilder("Znalazłem kilka pasujących linków. Nie otwieram żadnego bez wyboru:");
  for(Match m:matches)out.append("\n").append(m.number).append(". ").append(m.label);
  return new Result(null,out.append("\nNapisz „Otwórz link” i jego numer.").toString());
 }
}
