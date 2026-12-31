package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Natural current public questions with explicit topics, never private context. */
final class CurrentResearch066{
 static final String[] WRAPPERS={"co (?:sie )?(?:teraz|obecnie|aktualnie|dzis|dzisiaj) dzieje (?:sie )?(?:w|z|na) (.+)","co nowego (?:w|z|na|o) (.+)","jak (?:obecnie|teraz|aktualnie|dzisiaj|dzis) wyglada (.+)","jak wyglada (?:obecnie|teraz|aktualnie|dzisiaj|dzis) (.+)"};
 static final String STATUS="(dziala|obowiazuje|istnieje|jest otwart[eya]|jest dostepn[eya]|jest aktywn[eya]|funkcjonuje)";
 static final Pattern AFTER=Pattern.compile("czy (.+?) (?:nadal|wciaz|jeszcze|obecnie|aktualnie) "+STATUS);
 static final Pattern BEFORE=Pattern.compile("czy (?:nadal|wciaz|jeszcze|obecnie|aktualnie) "+STATUS+" (.+)");
 static final Pattern PRIVATE=Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|mnie|mam|bob|lokalnyagentai|projekt\\w*|plik\\w*|konto\\w*|prywatn\\w*|hasl\\w*|token\\w*|pesel\\w*|dane|adres\\w*|telefon\\w*|kod|skrypt\\w*|funkcj\\w*|tutaj|ten|ta|to|tam|tego|niej|nim|niego|nie|bez)\\b");
 static final String TIME="(?:teraz|obecnie|aktualnie|dzis|dzisiaj|aktualn(?:y|a|e|ego|ej|ych)|obecn(?:y|a|e|ego|ej|ych)|najnowsz(?:y|a|e|ego|ej|ych))";
 static final Pattern HEAD=Pattern.compile("^(?:(?:jest|sa) )?"+TIME+" +"),TAIL=Pattern.compile(" +(?:teraz|obecnie|aktualnie|dzis|dzisiaj)$");
 static String naturalCurrent(String text,String general){
  if(general==null||general.isEmpty())return null;
  String topic=TAIL.matcher(HEAD.matcher(general).replaceFirst("")).replaceFirst("");
  if(topic.equals(general))return null;
  String t=ResearchPolicy.fold(text);if(t.matches("^(?:co to(?: jest)?|czym jest|kim jest|jak dziala)\\b.*"))return null;
  if(t.matches("^ile (?:(?:teraz|obecnie|aktualnie|dzis|dzisiaj) )?kosztuje\\b.*"))topic="cena "+topic.replaceFirst("^kosztuje +","");
  if(PRIVATE.matcher(topic).find()||!topic.matches("[a-z0-9 .()+_-]+"))return null;
  Set<String> keys=ResearchPolicy.terms(topic);if(keys.size()<2||keys.size()>8)return null;
  return ResearchRefine061.safe(topic);
 }
 static String request(String text){
  if(text==null||text.length()>200||!PublicWeb.domains(text).isEmpty())return null;
  String general=ResearchPolicy.query(text);if(general!=null)return naturalCurrent(text,general);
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
  try{org.json.JSONObject result=PublicSearch.search(target);ResearchStop059.check();r=PublicResearch.readFresh067(text,q,result,progress,preview);}
  catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){ResearchStop059.check();r=new PublicResearch.Result("Nie udało mi się uzyskać wyników z dostępnych publicznych wyszukiwarek. Nie będę zgadywać."+(e instanceof SearchFailure068?"\n"+((SearchFailure068)e).report:""),new org.json.JSONArray(),new org.json.JSONArray());}

  org.json.JSONObject anchor=ResearchMore054.anchor(q,r,Collections.emptySet(),1);
  if(q.startsWith("cena ")&&r.links.length()>0){String topic=ResearchPair062.safe(q.substring(5));if(topic!=null)anchor.put("research_topic061",topic).put("adaptive_criterion064","price");}
  String headline="To pytanie dotyczy bieżącej sytuacji. Sprawdziłem publiczne wyniki; data odczytu nie potwierdza aktualności zdarzeń.";
  if(r.links.length()==0)return new ResearchPair062.Result("To pytanie dotyczy bieżącej sytuacji. Nie potwierdziłem aktualnych informacji.\n"+r.text,anchor);
  String marker="\nŹródła odczytane przez Boba:";int start=r.text.indexOf(marker);
  String out=headline+"\n"+(start<0?r.text:r.text.substring(0,start))+"\n"+SourceDates065.answer(anchor,0)+"\nNie potwierdzam, że znalezione informacje są najnowsze ani że stan nadal obowiązuje.";
  if(start>=0)out+=r.text.substring(start);
  return new ResearchPair062.Result(out,anchor);
 }
}
