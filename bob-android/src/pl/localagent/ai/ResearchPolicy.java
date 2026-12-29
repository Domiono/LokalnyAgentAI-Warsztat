package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.text.Normalizer;
final class ResearchPolicy {
 static String fold(String t){return Normalizer.normalize(t.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim();}
 private static final Set<String> STOP=new HashSet<>(Arrays.asList("co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj","kto","kiedy","gdzie","ile","jakie","jaki","jaka","powiedz","cos","czym","kim","dlaczego","dziala","wynosi","aktualnie","obecnie","najnowsz","informacje"));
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
  else if(m.matches())q=m.group(1).replaceFirst("[ .!?]+$","").trim();else return null;
  try{return PublicSearchPolicy.check(q);}catch(Exception e){return null;}
 }
 static List<String> rank(List<String> rows,String question){
  Set<String> keys=new HashSet<>(Arrays.asList(fold(question).split("[^a-z0-9]+")));keys.removeAll(STOP);keys.removeIf(k->k.length()<3);
  Map<String,Integer> scores=new LinkedHashMap<>();
  for(int i=0;i<Math.min(300,rows.size());i++){String x=rows.get(i);if(x==null)continue;Set<String> words=new HashSet<>(Arrays.asList(fold(x).split("[^a-z0-9]+")));int score=0;for(String k:keys){if(words.contains(k))score+=(k.equals("glb")||k.equals("gltf"))?6:2;else if(k.length()>=5)for(String w:words)if(w.startsWith(k.substring(0,5))){score++;break;}}if(score>0)scores.put(x,score);}
  List<String> found=new ArrayList<>(scores.keySet());found.sort((a,b)->{int score=Integer.compare(scores.get(b),scores.get(a));return score!=0?score:Boolean.compare(b.length()>=45,a.length()>=45);});List<String> substantial=new ArrayList<>();for(String r:found)if(r.length()>=45&&r.split("\\s+").length>=7)substantial.add(r);if(!substantial.isEmpty())found=substantial;return new ArrayList<>(found.subList(0,Math.min(1,found.size())));
 }
}
