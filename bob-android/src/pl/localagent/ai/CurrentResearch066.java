package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Natural current public questions with explicit topics, never private context. */
final class CurrentResearch066{
 static final String[] WRAPPERS={"co (?:sie )?(?:teraz|obecnie|aktualnie|dzis|dzisiaj) dzieje (?:w|z|na) (.+)","co nowego (?:w|z|na|o) (.+)","jak (?:obecnie|teraz|aktualnie|dzisiaj|dzis) wyglada (.+)","jak wyglada (?:obecnie|teraz|aktualnie|dzisiaj|dzis) (.+)"};
 static final String STATUS="(dziala|obowiazuje|istnieje|jest otwart[eya]|jest dostepn[eya]|jest aktywn[eya]|funkcjonuje)";
 static final Pattern AFTER=Pattern.compile("czy (.+?) (?:nadal|wciaz|jeszcze|obecnie|aktualnie) "+STATUS);
 static final Pattern BEFORE=Pattern.compile("czy (?:nadal|wciaz|jeszcze|obecnie|aktualnie) "+STATUS+" (.+)");
 static final Pattern PRIVATE=Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|mnie|mam|bob|lokalnyagentai|projekt\\w*|plik\\w*|konto\\w*|prywatn\\w*|hasl\\w*|token\\w*|pesel\\w*|dane|adres\\w*|telefon\\w*|kod|skrypt\\w*|funkcj\\w*|tutaj|ten|ta|to|tam|tego|niej|nim|niego|nie|bez)\\b");
 static String request(String text){
  if(text==null||text.length()>200||ResearchPolicy.query(text)!=null||!PublicWeb.domains(text).isEmpty())return null;
  String t=ResearchPolicy.fold(text).replaceFirst("[ .!?]+$",""),topic=null;
  for(String p:WRAPPERS){Matcher m=Pattern.compile(p).matcher(t);if(m.matches()){topic=m.group(1);break;}}
  if(topic==null){Matcher m=AFTER.matcher(t);if(m.matches())topic=m.group(1)+" "+m.group(2);else{m=BEFORE.matcher(t);if(m.matches())topic=m.group(2)+" "+m.group(1);}}
  if(topic==null||PRIVATE.matcher(topic).find()||!topic.matches("[a-z0-9 .()+_-]+"))return null;
  Set<String> keys=ResearchPolicy.terms(topic);if(keys.size()<2||keys.size()>8)return null;
  return ResearchRefine061.safe(topic);
 }
 static ResearchPair062.Result run(String text,String q,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  String target=q+(ResearchPolicy.fold(text).startsWith("czy ")?" aktualny stan":" aktualnosci");
  PublicResearch.Result r;
  progress.report("Szukam bieżących publicznych informacji…");ResearchStop059.check();
  try{org.json.JSONObject result=PublicSearch.search(target);ResearchStop059.check();r=PublicResearch.readRecovery065(text,q,result,progress,preview,Collections.emptySet());}
  catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){ResearchStop059.check();r=new PublicResearch.Result("Nie udało mi się uzyskać wyników z dostępnych publicznych wyszukiwarek. Nie będę zgadywać.",new org.json.JSONArray(),new org.json.JSONArray());}

  org.json.JSONObject anchor=ResearchMore054.anchor(q,r,Collections.emptySet(),1);
  String headline="To pytanie dotyczy bieżącej sytuacji. Sprawdziłem publiczne wyniki; data odczytu nie potwierdza aktualności zdarzeń.";
  if(r.links.length()==0)return new ResearchPair062.Result("To pytanie dotyczy bieżącej sytuacji. Nie potwierdziłem aktualnych informacji.\n"+r.text,anchor);
  String marker="\nŹródła odczytane przez Boba:";int start=r.text.indexOf(marker);
  String out=headline+"\n"+(start<0?r.text:r.text.substring(0,start))+"\n"+SourceDates065.answer(anchor,0)+"\nNie potwierdzam, że znalezione informacje są najnowsze ani że stan nadal obowiązuje.";
  if(start>=0)out+=r.text.substring(start);
  return new ResearchPair062.Result(out,anchor);
 }
}
