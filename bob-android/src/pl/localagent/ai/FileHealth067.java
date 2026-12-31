package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Choose safe local file-format checks after ordinary nontechnical questions. */
final class FileHealth067{
 static final String HOLD="Nie potwierdziłem jednego wskazanego pliku. Podaj dokładną nazwę lub ścieżkę w bieżącym projekcie.",BAD="Nie potwierdziłem podstawowego odczytu tego pliku. Nie oznacza to automatycznie uszkodzenia; sprawdź format i dostęp.",SCOPE="To podstawowe sprawdzenie struktury/metadanych, nie pełna kontrola poprawności ani test programu. Nie uruchamiam, nie rozpakowuję i nie zmieniam plików.";
 static final Map<String,List<String>> MAP=new HashMap<>();
 static{MAP.put(".csv",Arrays.asList("csvstructure"));MAP.put(".json",Arrays.asList("json"));MAP.put(".png",Arrays.asList("png"));MAP.put(".wav",Arrays.asList("wav"));MAP.put(".zip",Arrays.asList("zip"));MAP.put(".glb",Arrays.asList("glbmeta","glb"));}
 static List<String> kinds(String path){if(path==null||path.lastIndexOf('.')<0)return null;return MAP.get(path.substring(path.lastIndexOf('.')).toLowerCase(Locale.ROOT));}
 static ArtifactIntent065.Cmd explicit(String text){
  if(text==null||text.length()>350||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return null;
  PoliteRead066.Normalized n=PoliteRead066.normalize(text);if(n.hold)return null;
  Matcher m=ArtifactIntent065.PATH.matcher(n.text);if(!m.find())return null;
  String path=m.group(1),q=NaturalChat.fold(n.text.substring(0,m.start())+" "+n.text.substring(m.end())).replaceAll("^[ ?!.]+|[ ?!.]+$","").replaceAll("\\s+"," ");
  List<String> ks=kinds(path);if(m.find()||ks==null||ArtifactIntent065.BLOCK.matcher(q).find())return null;
  if(q.matches("(?:sprawdz(?: mi)?(?: plik)?|sprawdz czy plik (?:jest poprawny|jest uszkodzony|dziala|jest prawidlowy)|czy plik (?:jest poprawny|jest uszkodzony|dziala|jest prawidlowy)|czy z plikiem wszystko (?:jest )?w porzadku|co (?:mozesz mi|mozesz|potrafisz) powiedziec o pliku|co mozesz powiedziec o|powiedz mi cos o pliku|przeanalizuj(?: mi)? plik)"))return new ArtifactIntent065.Cmd(path,ks,false);
  return null;
 }
 static class Cmd{String mode,path;int index;Cmd(String m,String p,int i){mode=m;path=p;index=i;}}
 static Cmd request(String text,JSONObject a,String project){
  Integer selected=FileSelection067.request(text);
  if(a!=null&&"project_read".equals(a.optString("kind"))&&a.optBoolean("file_health_choice067")&&selected!=null)return new Cmd("choice",null,selected);
  ArtifactIntent065.Cmd p=explicit(text);if(p!=null)return new Cmd("path",p.path,0);
  if(text!=null&&text.length()<=350){
   Matcher m=ArtifactIntent065.PATH.matcher(text);
   if(m.find()&&kinds(m.group(1))!=null&&(NaturalChat.fold(text.substring(0,m.start()))+" ").matches("^(?:sprawdz(?: mi)? (?:plik )?|przeanalizuj(?: mi)? plik )$")&&ArtifactIntent065.BLOCK.matcher(NaturalChat.fold(text.substring(m.end()))).find())return new Cmd("hold",null,0);
  }
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  if(Arrays.asList("sprawdz ten plik","sprawdz znaleziony plik","czy ten plik jest poprawny","czy z tym plikiem wszystko w porzadku","przeanalizuj ten plik").contains(t)&&a!=null&&"project_read".equals(a.optString("kind"))&&project!=null&&project.equals(a.optString("project"))&&kinds(a.optString("located_path"))!=null)return new Cmd("selected",a.optString("located_path"),0);
  return null;
 }
 static List<String> choices(JSONObject prior,String project,JSONArray h)throws Exception{
  if(prior==null||!project.equals(prior.optString("project"))||!"project_read".equals(prior.optString("kind"))||!prior.optBoolean("file_health_choice067"))return null;
  String name=prior.optString("name");ArtifactIntent065.Cmd source=explicit(MeasurementFollow067.sourceText(h,prior.optString("source")));
  JSONArray a=prior.optJSONArray("choices");if(source==null||!source.path.equals(name)||a==null||a.length()<2||a.length()>10)return null;
  ArrayList<String> result=new ArrayList<>();for(int i=0;i<a.length();i++)result.add(a.optString(i));return result;
 }
 static String report(String path,ReadonlyBatch065.Reader reader){
  List<String> ks=kinds(path);if(ks==null)return HOLD;ArrayList<NaturalReadPlan066.Read> ops=new ArrayList<>();for(String k:ks)ops.add(new NaturalReadPlan066.Read(k,new String[]{path}));
  return NaturalReadPlan066.report(new NaturalReadPlan066.Step(ops,null),reader);
 }
}
