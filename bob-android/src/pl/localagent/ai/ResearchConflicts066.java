package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Verify original numbered captured bodies, then rebuild portable TXT locally. */
final class ResearchConflicts066{
 static final String HOLD="Podaj pojedyncze publiczne stwierdzenie, np. „Czy te źródła potwierdzają, że Silnik Alfa obsługuje format XYZ?”. Weryfikuję zapisane odczyty, nie wysyłam danych.";
 static final String NO_SOURCE="Najpierw wykonaj publiczny research z potwierdzonymi odczytami. Nie zgaduję na podstawie samych wyników wyszukiwarki.";
 static final Pattern PREFIX=Pattern.compile("^(?:czy (?:te |odczytane |zapisane )?zrodla (?:potwierdzaja|sa zgodne co do tego|zgadzaja sie co do tego)[, ]+ze|(?:sprawdz|zweryfikuj) w (?:odczytanych|zapisanych) zrodlach[, ]+czy|(?:sprawdz|zweryfikuj) sprzecznosci w zrodlach\\s*:)\\s+");
 static String[] request(String text){if(text==null)return null;String t=text.trim(),plain=ResearchPolicy.fold(t);Matcher m=PREFIX.matcher(plain);if(!m.find())return null;if(t.length()>240||plain.length()!=t.toLowerCase(Locale.ROOT).length())return new String[0];String[] claim=ResearchClaim065.request("Sprawdź w internecie, czy "+t.substring(m.end()));return claim==null?new String[0]:claim;}
 static String polarity(String value,String statement,int index){
  String direct=ResearchClaim065.classify(value,statement,index);if(direct!=null)return direct;
  String line=ResearchPolicy.fold(value).replaceFirst("[.]$","").trim();List<String> expected=new ArrayList<>(Arrays.asList(ResearchPolicy.fold(statement).split(" ")));if(!line.matches("[a-z0-9 -]+")||value.trim().endsWith("...")||index+1>=expected.size())return null;
  expected.add(index,"nie");String[] words=line.split(" ");int at=index+2;if(words.length!=expected.size())return null;for(int j=0;j<words.length;j++)if(j!=at&&!words[j].equals(expected.get(j)))return null;String noun=expected.get(at);return noun.matches("[a-z]{5,}")&&(words[at].equals(noun+"u")||words[at].equals(noun+"a"))?"no":null;
 }
 static String report(JSONObject a,String[] spec){
  if(spec==null||spec.length!=2)return null;List<ResearchAudit059.Source> sources=ResearchAudit059.sources(a);if(sources.isEmpty())return null;
  String statement=spec[0];int index=Integer.parseInt(spec[1]);Set<String> keys=PageEvidence.localKeys(statement),hosts=new HashSet<>();int[] counts=new int[4];StringBuilder out=new StringBuilder("Weryfikacja zapisanego stwierdzenia: "+statement+".\nTylko bieżące odczyty źródeł; bez ponownego pobierania stron.");
  for(int n=0;n<sources.size();n++){ResearchAudit059.Source source=sources.get(n);JSONObject row=source.row;Map<String,String> found=new LinkedHashMap<>();for(String v:source.parts){String status=polarity(v,statement,index);if(status!=null)found.putIfAbsent(status,v);}String label;int i;List<String> values=new ArrayList<>();
   if(!found.isEmpty()){hosts.add(source.host);if(found.size()==2){i=2;label="sprzeczne deklaracje w jednym odczycie";}else if(found.containsKey("yes")){i=0;label="dosłownie zgodna deklaracja";}else{i=1;label="dosłownie przeciwna deklaracja";}for(String status:new String[]{"yes","no"})if(found.containsKey(status))values.add(found.get(status));}
   else{i=3;label="brak jednoznacznego stwierdzenia";for(PageEvidence.Scored hit:PageEvidence.matches(source.parts,keys,true))if(hit.found.equals(keys)){values.add(hit.text);break;}if(!values.isEmpty())label+="; pasujące słowa nie rozstrzygają";}
   counts[i]++;JSONObject dates=row.optJSONObject("source_dates065");out.append("\n[S"+(n+1)+"] "+row.optString("url")+" — "+label+"\n"+CaptureTime053.label(row)+"\nDeklarowana publikacja: "+SourceDates065.label(dates==null?null:dates.optJSONObject("published"))+"\nDeklarowana aktualizacja: "+SourceDates065.label(dates==null?null:dates.optJSONObject("updated")));for(String v:values)out.append("\n• „"+v+"”");
  }
  out.append("\nOdczyty: zgodne "+counts[0]+", przeciwne "+counts[1]+", wewnętrznie sprzeczne "+counts[2]+", nierozstrzygające "+counts[3]+".");if(counts[2]>0||counts[0]>0&&counts[1]>0)out.append("\nOdczytane deklaracje są sprzeczne. Nie rozstrzygam, która jest prawdziwa.");else if(counts[0]>0||counts[1]>0)out.append("\nZnalazłem deklaracje tylko w jednym kierunku. Nie dowodzi to prawdziwości ani kompletności odpowiedzi.");else out.append("\nNie znalazłem jednoznacznego potwierdzenia ani zaprzeczenia. Nie zgaduję.");
  return out.append("\nRóżne domeny z dosłowną deklaracją: "+hosts.size()+"; niezależność wydawców niepotwierdzona. Daty z metadanych to deklaracje, nie weryfikacja aktualności.\n").toString();
 }
 static String savedReport(JSONObject a){if(a==null||!(a.opt("verification_claim066") instanceof String))return null;String[] spec=ResearchClaim065.request("Sprawdź w internecie, czy "+a.optString("verification_claim066"));String text=report(a,spec);return text!=null&&text.length()<=12000?text:null;}
 static ResearchPair062.Result run(JSONObject a,String[] spec)throws JSONException{if(spec==null||spec.length!=2)return new ResearchPair062.Result(HOLD,null);String text=report(a,spec);if(text==null)return new ResearchPair062.Result(NO_SOURCE,null);JSONObject anchor=new JSONObject(a.toString()).put("verification_claim066",spec[0]).put("research_export",true);return new ResearchPair062.Result(text+"Zapisz lokalny raport TXT przy wiadomości.",anchor);}
}
