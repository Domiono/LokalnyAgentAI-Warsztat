package pl.localagent.ai;
import java.util.*;
import java.util.regex.Pattern;
import org.json.*;
/** Portable bounded public evidence report, no new read/model/raw query/page. */
final class ResearchReport068{
 static final String KEY="research_export_mode068";
 static final Pattern PERSONAL=Pattern.compile("(?i)(?:[\\w.+-]+@[\\w.-]+\\.[a-z]{2,}|(?<!\\d)(?:\\+?48[ .-]?)?(?:\\d[ .-]?){8}\\d(?!\\d)|\\b(?:adres zamieszkania|numer(?:ze|u)? telefonu|dane osobowe|nr dowodu)\\b)");
 static boolean safe(String v){return v!=null&&!PersonalMemory.sensitive(v)&&ProjectReadPolicy.scrub(v).equals(v)&&!PERSONAL.matcher(v).find();}
 static String label(String state){switch(state){
  case "unknown":return "Brak pełnego dopasowania w odczytanych cytatach.";
  case "contextual":return "Dopasowanie wymaga nagłówka i cytatu; sam akapit nie rozstrzyga.";
  case "single":return "Pełne dopasowanie tylko w jednej domenie.";
  case "shared":return "Powtórzony tekst lub deklarowane wspólne pochodzenie; nie jest to niezależne potwierdzenie.";
  case "diverse":return "Różne pasujące fragmenty; nie rozpoznano porównywalnego stwierdzenia.";
  case "agreement":return "Rozpoznano zgodną dosłowną deklarację wartości, nie dowód prawdziwości.";
  case "conflicting":return "Rozpoznano sprzeczne dosłowne wartości; nie rozstrzygnięto która jest prawdziwa.";
  default:return "";
 }}
 static String report(JSONObject a){
  try{
   List<ResearchAudit059.Source> rows=ResearchAudit059.sources(a);if(rows.isEmpty())return null;
   Set<String> hosts=new HashSet<>();for(ResearchAudit059.Source row:rows){if(ResearchAudit059.quoted(row.row).isEmpty())return null;hosts.add(row.host);}
   JSONObject proof=new JSONObject();String q=a.optString("research_query",null);
   if(q!=null&&safe(q)&&rows.size()<=(Boolean.TRUE.equals(a.opt("research_bundle"))?9:3))proof=ResearchSynthesis068.assess(a,q,false,false).data;
   StringBuilder out=new StringBuilder("Bob AI — raport odczytanych publicznych źródeł\nLiczba potwierdzonych odczytów: "+rows.size()+"\nRóżne domeny: "+hosts.size()+". Niezależność wydawców niepotwierdzona.\nRaport zapisany lokalnie z ograniczonego zachowanego odczytu. Nie pobierałem stron ponownie.");
   if(a.optBoolean("interrupted_public068"))out.append("\nOdczyt był przerwany; zapisano tylko ukończone źródła, nie pełną odpowiedź.");
   JSONArray slots=a.optJSONArray("direct_slots068");if(slots!=null&&slots.length()==2){for(int i=0;i<2;i++){JSONObject s=slots.optJSONObject(i);if(s!=null&&!"full".equals(s.optString("state"))){out.append("\nPorównanie wskazanych adresów było niepełne; brakujące adresy nie są źródłami.");break;}}}
   String state=label(proof.optString("state"));if(!state.isEmpty())out.append("\nOcena dostępnych dowodów: ").append(state);
   Set<String> digests=new HashSet<>();JSONObject comparison=proof.optJSONObject("comparison");if(comparison!=null){JSONArray ds=comparison.optJSONArray("quote_digests");if(ds!=null)for(int i=0;i<ds.length();i++)digests.add(ds.optString(i));}
   for(int i=0;i<rows.size();i++){
    ResearchAudit059.Source source=rows.get(i);JSONObject row=source.row;JSONObject dates=row.optJSONObject("source_dates065");if(dates==null)dates=new JSONObject();
    out.append("\n\n[S").append(i+1).append("] ").append(row.getString("url")).append("\n").append(CaptureTime053.label(row)).append("\nDeklarowana publikacja: ").append(SourceDates065.label(dates.optJSONObject("published"))).append("\nDeklarowana aktualizacja: ").append(SourceDates065.label(dates.optJSONObject("updated")));
    String heading=SectionEvidence066.label(row);if(!heading.isEmpty()&&safe(heading))out.append("\n").append(heading);
    List<String> citations=new ArrayList<>(ResearchAudit059.quoted(row));citations=new ArrayList<>(citations.subList(0,Math.min(2,citations.size())));
    for(String v:source.parts)if(!citations.contains(v)&&digests.contains(GoalContract068.digest(v))){while(citations.size()>1)citations.remove(citations.size()-1);citations.add(v);break;}
    for(String v:citations)out.append("\n• ").append(safe(v)?"„"+v+"”":"Pominięto cytat mogący zawierać dane wrażliwe.");
   }
   out.append("\n\nDaty z metadanych to deklaracje stron. Czas odczytu nie potwierdza stanu aktualnego. Cytaty nie dowodzą prawdziwości, kompletności ani niezależności źródeł.\nZakres: do dwóch zapisanych cytatów na źródło, bez surowych stron i treści prywatnej rozmowy.\n");
   return out.length()<=18000?out.toString():null;
  }catch(Exception e){return null;}
 }
}
