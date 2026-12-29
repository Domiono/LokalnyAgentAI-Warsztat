package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.text.Normalizer;
final class ResearchPolicy {
 static String fold(String t){return Normalizer.normalize(t.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
 private static final Set<String> STOP=new HashSet<>(Arrays.asList("co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj","kto","kiedy","gdzie","ile","jakie","jaki","jaka","powiedz","cos","czym","kim","dlaczego","dziala","wynosi","aktualnie","obecnie","najnowsz","informacje"));
 static String query(String text){
  if(text==null||text.length()>300)return null;String t=fold(text);
  if(Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|mnie|menedzer|mozesz|potrafisz|umiesz|pamietasz|mam|zrobiles|zrob|napraw|zmien|napisz|wygeneruj|plik\\w*|projekt\\w*|haslo|password|token|pesel|konto|adres\\s+dom\\w*)\\b").matcher(t).find()||!PublicWeb.domains(text).isEmpty()||Pattern.compile("\\b(?:gdzie mieszka|adres zamieszkania|numer(?:ze|u)? telefonu|numer(?:ze|u)? dowodu|dane osobowe|nr konta)\\b").matcher(t).find())return null;
  Matcher m=Pattern.compile("^(?:(?:powiedz|opowiedz)(?: mi)? (?:cos )?o|co to(?: jest)?|czym jest|kim jest|jak dziala|dlaczego|kiedy|gdzie|kto|ile(?: kosztuje| wynosi| ma)?|jakie sa|jaka jest|jaki jest)\\s+(.+)$").matcher(t);
  if(!m.matches())return null;
  try{return PublicSearchPolicy.check(m.group(1).replaceFirst("[ .!?]+$","").trim());}catch(Exception e){return null;}
 }
 static List<String> rank(List<String> rows,String question){
  Set<String> keys=new HashSet<>(Arrays.asList(fold(question).split("[^a-z0-9]+")));keys.removeAll(STOP);keys.removeIf(k->k.length()<3);
  Map<String,Integer> scores=new LinkedHashMap<>();
  for(int i=0;i<Math.min(128,rows.size());i++){String x=rows.get(i);if(x==null)continue;Set<String> words=new HashSet<>(Arrays.asList(fold(x).split("[^a-z0-9]+")));int score=0;for(String k:keys){if(words.contains(k))score+=2;else if(k.length()>=5)for(String w:words)if(w.startsWith(k.substring(0,5))){score++;break;}}if(score>0)scores.put(x,score);}
  List<String> found=new ArrayList<>(scores.keySet());found.sort((a,b)->{int score=Integer.compare(scores.get(b),scores.get(a));return score!=0?score:Boolean.compare(b.length()>=45,a.length()>=45);});return new ArrayList<>(found.subList(0,Math.min(2,found.size())));
 }
}
