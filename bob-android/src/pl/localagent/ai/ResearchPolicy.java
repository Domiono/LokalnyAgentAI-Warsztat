package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.text.Normalizer;
final class ResearchPolicy {
 static String fold(String t){return Normalizer.normalize(t.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
 private static final Set<String> STOP=new HashSet<>(Arrays.asList("co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj","kto","kiedy","gdzie","ile","jakie","jaki","jaka","powiedz","cos","czym","kim","dlaczego","dziala","wynosi","aktualnie","obecnie","najnowsz","informacje"));
 static String explicitReadQuery(String text){
  if(text==null||text.length()>350)return null;
  Matcher m=Pattern.compile("(?iu)^(?:(?:teraz|proszę|prosze|to)[, ]+)*(?:(?:czy )?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys)\\s+)?(?:przeszukaj|przeszukać|przeszukac)(?:\\s+mi)?\\s+(?:internet|sieć|siec)(?:\\s*[,;:]\\s*|\\s+)(.+)$").matcher(text.trim());
  if(!m.matches())return null;
  String q=m.group(1).trim().replaceFirst("(?iu)^(?:o|na temat|w poszukiwaniu|w sprawie)\\s+","").replaceFirst("[ .!?]+$","");
  q=q.replaceFirst("(?iu)[,;]\\s*(?:podaj|pokaż|pokaz)\\s+(?:mi\\s+)?(?:linki?|źródła|zrodla)$","");
  String plain=fold(q);
  if(Pattern.compile("\\b(?:moj\\w*|moi\\w*|moja|moje|twoj\\w*|twoi\\w*|twoja|twoje|nasz\\w*|dane osobowe|adres zamieszkania|gdzie mieszka|nr konta|token\\w*|hasl\\w*|password\\w*|pesel\\w*)\\b|[\\\\/]").matcher(plain).find())return "";
  q=ResearchLiteralPhrase069.restore(q,q);if(q==null)return "";
  try{return PublicSearchPolicy.check(q);}catch(Exception e){return "";}
 }
 static boolean newTopic(String text){return text!=null&&text.length()<=300&&Pattern.compile("^(?:z innej beczki|zmienmy temat|inne pytanie|nowe pytanie|na inny temat)[ ,:]+").matcher(fold(text)).find();}
 static String query(String text){
  if(text==null||text.length()>300)return null;String t=fold(text);if(newTopic(text))t=t.replaceFirst("^(?:z innej beczki|zmienmy temat|inne pytanie|nowe pytanie|na inny temat)[ ,:]+","");

  t=t.replaceFirst("^(?:(?:chce|chcialbym|chcialabym) (?:sie dowiedziec|wiedziec)|czy wiesz|czy moglbys mi powiedziec|czy moglabys mi powiedziec|mozesz mi powiedziec)[ ,:]+(?=(?:co to|czym jest|kim jest|jak dziala|dlaczego|kiedy|gdzie|kto|ile|jakie sa|jaka jest|jaki jest|czy)\\b)","");
  boolean comparison=t.startsWith("czy ") && Pattern.compile("\\b(?:blender\\w*|godot\\w*|gltf|glb|python|java|linux|windows|android)\\b").matcher(t).find() && Pattern.compile("\\b(?:lepiej|roznic\\w*|obsluguj\\w*|dziala|wspier\\w*|format\\w*|czy)\\b").matcher(t.substring(4)).find();
  if((!comparison&&Pattern.compile("\\bplik\\w*\\b").matcher(t).find())||t.contains("/")||t.contains("\\")||Pattern.compile("\\b(?:lokalnyagentai|bob)\\b").matcher(t).find())return null;
  if(Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|mnie|menedzer|mozesz|potrafisz|umiesz|pamietasz|mam|zrobiles|zrob|napraw|zmien|napisz|wygeneruj|projekt\\w*|haslo|password|token|pesel|konto|adres\\s+dom\\w*)\\b").matcher(t).find()||!PublicWeb.domains(text).isEmpty()||Pattern.compile("\\b(?:gdzie mieszka|adres zamieszkania|numer(?:ze|u)? telefonu|numer(?:ze|u)? dowodu|dane osobowe|nr konta)\\b").matcher(t).find())return null;
  Matcher m=Pattern.compile("^(?:(?:powiedz|opowiedz)(?: mi)? (?:cos )?o|co to(?: jest)?|czym jest|kim jest|jak dziala|dlaczego|kiedy|gdzie|kto|ile(?: kosztuje| wynosi| ma)?|jakie sa|jaka jest|jaki jest)\\s+(.+)$").matcher(t);
  String q;
  if(comparison){Matcher terms=Pattern.compile("\\b(?:blender\\w*|godot\\w*|gltf|glb|python|java|linux|windows|android|tekstur\\w*|material\\w*|format\\w*|eksport\\w*|import\\w*)\\b(?:\\s+(\\d{1,2}\\.\\d{1,2}))?").matcher(t);LinkedHashSet<String> unique=new LinkedHashSet<>();String[] stems={"blender","godot","gltf","glb","python","java","linux","windows","android","tekstur","material","format","eksport","import"};String[] names={"Blender","Godot","glTF","GLB","Python","Java","Linux","Windows","Android","texture","material","format","export","import"};while(terms.find()){String word=terms.group(0).split("\\s+")[0];for(int i=0;i<stems.length;i++)if(word.startsWith(stems[i])){String version=terms.group(1);unique.add(names[i]+(version!=null&&Arrays.asList("blender","godot","python","java","android").contains(stems[i])?" "+version:""));break;}}q=String.join(" ",unique);}
  else if(m.matches())q=m.group(1).replaceFirst("(?<![ .!?])[ .!?]+$","").trim();else return null;
  q=ResearchLiteralPhrase069.restore(q,text);if(q==null)return null;
  try{return PublicSearchPolicy.check(q);}catch(Exception e){return null;}
 }
 // Require common inflection endings, not just five shared letters.
 private static final Set<String> SUFFIXES=new HashSet<>(Arrays.asList(
     "a","e","i","o","u","y","em","ie","om","ow","ami","ach","iem","ej","ego","ych","ym","s","es"));
 private static final Set<String> FORMATS=new HashSet<>(Arrays.asList("glb","gltf"));

 static Set<String> terms(String question){
  Set<String> keys=PageEvidence.researchWords(question);
  keys.removeAll(STOP);
  keys.removeIf(k->k.length()<3&&!PageEvidence.symbol(k));
  return keys;
 }
 private static boolean identifier(String key){
  return key.length()>5&&(key.endsWith("error")||key.endsWith("exception")||key.endsWith("warning"));
 }
 private static List<String> roots(String word){
  if(word.length()<5||identifier(word))return Collections.emptyList();
  for(int i=0;i<word.length();i++)if(Character.isDigit(word.charAt(i)))return Collections.emptyList();
  List<String> forms=new ArrayList<>();
  forms.add(word);
  for(int n=1;n<=3&&word.length()-n>=5;n++){
   int cut=word.length()-n;
   if(SUFFIXES.contains(word.substring(cut)))forms.add(word.substring(0,cut));
  }
  return forms;
 }
 private static final class Match {
  int score,exact,similar;
  boolean substantial;
  boolean beats(Match previous){
   if(exact+similar!=previous.exact+previous.similar)return exact+similar>previous.exact+previous.similar;
   if(score!=previous.score)return score>previous.score;
   if(exact!=previous.exact)return exact>previous.exact;
   return substantial&&!previous.substantial;
  }
 }
 private static Match match(String row,Set<String> keys){
  Set<String> words=PageEvidence.researchWords(row);
  return match(row, keys, words, null, true);
 }
 // Local history can span paragraphs. Return exactly which terms appear in
 // this row so the two displayed quotes can cover the whole request.
 static int coverage(Set<String> keys, Set<String> words, Set<String> found, boolean standalone){
  Match result=match(null, keys, words, found, standalone);
  return 2*result.exact + result.similar;
 }
 private static Match match(String row,Set<String> keys,Set<String> words,Set<String> found,boolean standalone){
  Set<String> missing=new HashSet<>(),initials=new HashSet<>();
  boolean needsFormat=false,hasFormat=false,needsId=false,hasId=false,missingNumber=false;
  Match result=new Match();
  if(standalone)for(String key:keys)if(PageEvidence.symbol(key)&&!words.contains(key)){if(found!=null)found.clear();return result;}
  for(String key:keys){
   boolean format=FORMATS.contains(key),id=identifier(key);
   needsFormat|=format; needsId|=id;
   if(words.contains(key)){
    result.score+=format?6:2;
    result.exact++;
    if(found!=null)found.add(key);
    hasFormat|=format; hasId|=id;
   }else{
    if(found!=null&&standalone)
     for(int i=0;i<key.length();i++)if(Character.isDigit(key.charAt(i))){missingNumber=true;break;}
    if(key.length()>=5){
     missing.add(key);
     initials.add(key.substring(0,5));
    }
   }
  }
  if(standalone&&((needsFormat&&!hasFormat)||(needsId&&!hasId)||missingNumber)){
   if(found!=null)found.clear();
   return new Match();
  }
  if(!missing.isEmpty()){
   Set<String> candidates=new HashSet<>();
   for(String word:words)if(word.length()>=5&&initials.contains(word.substring(0,5)))
    candidates.addAll(roots(word));
   for(String key:missing)if(!Collections.disjoint(candidates,roots(key))){
    result.score++;
    result.similar++;
    if(found!=null)found.add(key);
   }
  }
  result.substantial=row!=null&&row.length()>=45&&row.split("\\s+",7).length>=7;
  return result;
 }
 static int matchedTerms066(String question,String row){Match m=match(row,terms(question));return m.exact+m.similar;}
 static int termCount066(String question){return terms(question).size();}
 static String reason(String question,String row,boolean precise){
  if(precise)return "Tytuł i początek definicji pasują do pytania.";
  Set<String> keys=terms(question);
  Match result=match(row,keys);
  int found=result.exact+result.similar;
  String message=found==keys.size()?"Pasują wszystkie hasła":"Pasuje część haseł";
  message+=" ("+found+"/"+keys.size()+").";
  if(result.similar>0)message+=" Wynik obejmuje też zbliżone formy słów ("+result.similar+").";
  return message;
 }
 // Explicit multi-part interrogatives only; preserve existing single-topic rank.
 static List<String> facets(List<String> rows,String question){
  String[] clauses=fold(question).replaceAll("[ .!?]+$","").split("(?:[,;]\\s*(?:(?:a|i|oraz)\\s+)?|\\s+(?:a|i|oraz)\\s+)(?=(?:ile|jaka|jaki|jakie|kiedy|gdzie|czy|jak)\\b)",-1);
  if(clauses.length<2||clauses.length>3)return null;
  LinkedHashSet<String> selected=new LinkedHashSet<>();
  for(String clause:clauses){
   Set<String> keys=terms(clause);
   keys.removeAll(Arrays.asList("kosztuje","kosztuja","kosztowac","podaj","wynosi","wynosza","prosze"));
   if(keys.isEmpty())return null;
   List<String> eligible=new ArrayList<>();
   for(String row:rows.subList(0,Math.min(300,rows.size()))){
    if(row==null)continue;
    Set<String> words=PageEvidence.researchWords(row);
    Set<String> found=new HashSet<>();
    coverage(keys,words,found,true);
    if(found.equals(keys))eligible.add(row);
   }
   selected.addAll(rank(eligible,clause));
  }
  return new ArrayList<>(selected);
 }
 static List<String> rank(List<String> rows,String question){
  Set<String> keys=terms(question);
  if(keys.isEmpty())return Collections.emptyList();
  Match best=new Match();
  String quote=null;
  for(int i=0;i<Math.min(300,rows.size());i++){
   String row=rows.get(i);
   if(row==null)continue;
   Match result=match(row,keys);
   if(result.score>0&&result.beats(best)){
    quote=row;
    best=result;
   }
  }
  return quote==null?Collections.emptyList():Collections.singletonList(quote);
 }
}
