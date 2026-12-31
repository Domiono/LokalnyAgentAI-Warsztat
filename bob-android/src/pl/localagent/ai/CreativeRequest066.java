package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** General affirmative creative speech acts; no producer or model invocation. */
final class CreativeRequest066{
 static final String HOLD="Rozpoznałem prośbę o utworzenie zasobu, ale zaznaczasz, żeby go jeszcze nie tworzyć lub nie uruchamiać. Niczego nie przygotowałem ani nie wysłałem.";
 static final String MULTI="W tej prośbie są różne rezultaty do utworzenia. Wybierz jeden: obraz, model 3D albo teksturę. Jeśli chcesz kilka, zleć je osobno. Na razie niczego nie przygotowałem ani nie wysłałem.";
 static final Pattern GREETING=Pattern.compile("^(?:(?:hej|czesc|bob|bobie|pracusiu|asystencie)[, ]+){1,3}");
 static final Pattern DESIRE=Pattern.compile("^(?:chcialbym|chcialabym|potrzebuje|poprosze(?: o)?|prosze o|chce otrzymac|chce)\\s+(?:mi\\s+)?");
 static final String MODIFIER="(?:now\\w*|prost\\w*|realistycz\\w*|fotorealistycz\\w*|ladn\\w*|kolorow\\w*|szczegolow\\w*|drewnian\\w*|metalow\\w*|czerwon\\w*|niebiesk\\w*|brazow\\w*|czarn\\w*|bial\\w*|wysokiej jakosci|szybk\\w*|lokaln\\w*)";
 static final String ASSET="(?:zdjec\\w*|fotografi\\w*|fotk\\w*|obraz\\w*|portret\\w*|ilustracj\\w*|wizualizacj\\w*|render\\w*|model\\w* 3d|3d model\\w*|rekwizyt\\w*|tekstur\\w*|material\\w* pbr)";
 static final Pattern DIRECT_HEAD=Pattern.compile("^(?:"+MODIFIER+"\\s+){0,5}"+ASSET+"\\b");
 static final String[][] ACTIONS={{"zrob","wykonaj wykonac wykonal wykonala zrob zrobic zrobil zrobila zrobisz"},{"stworz","stworz stworzyc stworzyl stworzyla"},{"wygeneruj","wygeneruj wygenerowac wygenerowal wygenerowala"},{"przygotuj","przygotuj przygotowac przygotowal przygotowala"},{"narysuj","narysuj narysowac narysowal narysowala"},{"namaluj","namaluj namalowac namalowal namalowala"},{"utworz","utworz utworzyc utworzyl utworzyla"},{"zbuduj","zbuduj zbudowac zbudowal zbudowala"},{"wymodeluj","wymodeluj wymodelowac wymodelowal wymodelowala"},{"generuj","generuj generowac generowal generowala"}};
 static final Map<String,String> LOOKUP=new HashMap<>();static{for(String[] a:ACTIONS)for(String v:a[1].split(" "))LOOKUP.put(v,a[0]);}
 static final Pattern NEGATIVE=Pattern.compile("\\bnie\\s+(?:generuj|generowac|generowal|generowala|wygeneruj|wygenerowac|tworz|tworzyc|stworz|stworzyc|zrob|zrobic|przygotowuj|przygotuj|przygotowac|renderuj|renderowac|modeluj|wymodeluj|wymodelowac|uruchamiaj|uruchom|uruchomic)\\b");
 static final Pattern CONJ=Pattern.compile("\\b(?:i|oraz|lub|albo|a potem|nastepnie)\\s+(?:"+MODIFIER+"\\s+){0,5}$");
 static final Pattern EXPLICIT_SECOND=Pattern.compile("\\b(?:i|oraz|lub|albo|a potem|nastepnie)\\s+(?:zrob\\w*|stworz\\w*|wygeneruj\\w*|przygotuj\\w*|zbuduj\\w*|narysuj\\w*)\\s+(?:"+MODIFIER+"\\s+){0,5}$");
 static String candidate(String text){
  if(text==null||text.length()>350||text.contains("\n")||text.contains("\r"))return text;
  String t=NaturalChat.fold(text);Matcher pre=PoliteRead066.PREFIX.matcher(t);boolean pref=pre.find();String rest=pref?t.substring(pre.end()):t;
  Matcher g=GREETING.matcher(rest);boolean greet=g.find();if(greet)rest=rest.substring(g.end());
  if(pref||greet){Matcher v=PoliteRead066.WORD.matcher(rest);if(v.find()&&LOOKUP.containsKey(v.group(1)))return LOOKUP.get(v.group(1))+rest.substring(v.end());}
  for(String remaining:new String[]{rest,GREETING.matcher(t).replaceFirst("")}){Matcher d=DESIRE.matcher(remaining);if(d.find()){String b=remaining.substring(d.end());if(DIRECT_HEAD.matcher(b).find())return "zrob "+b;}}
  return text;
 }
 static class Hit{int start,end;String kind;Hit(int s,int e,String k){start=s;end=e;kind=k;}}
 static String ambiguity(String tail,List<Hit> hits){
  if(hits.isEmpty())return null;if(NEGATIVE.matcher(tail).find())return "creative_hold";
  hits.sort(Comparator.comparingInt(h->h.start));Hit first=hits.get(0);Set<String> seen=new HashSet<>();seen.add(first.kind);boolean dependent=false;
  for(int i=1;i<hits.size();i++){Hit hit=hits.get(i);if(!seen.add(hit.kind))continue;String gap=tail.substring(first.end,hit.start);
   if(EXPLICIT_SECOND.matcher(gap).find()||!dependent&&CONJ.matcher(gap).find())return "creative_multi";dependent=true;
  }return null;
 }
}
