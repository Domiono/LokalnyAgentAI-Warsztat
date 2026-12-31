package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact project+duplicate-basename inventory choice, no persistent names/paths. */
final class FileChoiceMemory069{
 static final String KEY="file_choice_memory069",BAD="Nie potwierdziłem zapamiętanego wyboru. Najpierw wyszukaj dokładną nazwę i wybierz właściwy plik z pełnej listy. Nie odczytałem treści.",STALE="Lista nazw lub projekt się zmieniły. Nie stosuję poprzedniego wyboru; wyszukaj nazwę ponownie.";
 static final long TTL=30L*86400000L;
 static String[] request(String text){
  if(text==null||text.length()>260)return null;String t=text.trim().replaceFirst("[.!?]+$",""),n=NaturalChat.fold(t);
  if(n.equals("zapamietaj ten wybor pliku"))return new String[]{"save",null};
  if(n.equals("zmien zapamietany wybor pliku"))return new String[]{"replace",null};
  if(n.equals("wybierz zapamietany plik"))return new String[]{"choose",null};
  Matcher m=Pattern.compile("(?iu)usu[ńn] zapami[ęe]tany wyb[oó]r pliku (.+)").matcher(t);
  return m.matches()?new String[]{"drop",m.group(1)}:null;
 }
 static boolean valid(String name,List<String> choices){
  if(name==null||!name.equals(FileLocator056.request("Znajdź plik "+name))||PersonalMemory.sensitive(name)||choices==null||choices.size()<2||choices.size()>10||!choices.equals(new ArrayList<>(new TreeSet<>(choices))))return false;
  for(String p:choices)if(!ProjectRoutines065.safePath(p)||PersonalMemory.sensitive(p)||!ProjectReadPolicy.scrub(p).equals(p)||!p.substring(p.lastIndexOf('/')+1).equalsIgnoreCase(name))return false;
  return true;
 }
 static String key(String project,String name)throws Exception{return ExampleMemory059.digest(project+"\n"+name.toLowerCase(Locale.ROOT));}
 static String finger(List<String> choices)throws Exception{return GoalContract068.digest(new JSONArray(choices));}
 static JSONObject load(String raw)throws Exception{
  SourceMemory067.need(raw!=null&&raw.length()<=10000);JsonFormat052.validate(raw);JSONObject d=new JSONObject(raw);SourceMemory067.need(d.length()<=40);
  Iterator<String> keys=d.keys();while(keys.hasNext()){String k=keys.next();JSONArray r=d.getJSONArray(k);SourceMemory067.need(k.matches("[a-f0-9]{64}")&&r.length()==3&&r.get(0) instanceof String&&r.getString(0).matches("[a-f0-9]{64}")&&r.get(1) instanceof Integer&&r.getInt(1)>=1&&r.getInt(1)<=10&&SourceMemory067.validStamp(r.get(2)));}
  return d;
 }
 static boolean active(JSONArray r,long now)throws Exception{return now>=r.getLong(2)&&now-r.getLong(2)<TTL;}
 static Integer chosen(String raw,String project,String name,List<String> choices,long now)throws Exception{
  if(!valid(name,choices))return null;JSONArray r=load(raw).optJSONArray(key(project,name));
  return r!=null&&r.getString(0).equals(finger(choices))&&active(r,now)&&r.getInt(1)<=choices.size()?r.getInt(1):null;
 }
 static String suggest(String raw,String project,String name,List<String> choices,long now){
  try{Integer i=chosen(raw,project,name,choices,now);if(i!=null)return "\nZapamiętany wybór dla tej samej listy: nr "+i+", "+choices.get(i-1)+". Napisz „Wybierz zapamiętany plik” albo wybierz inny numer.";}catch(Exception ignored){}
  return "";
 }
 static JSONObject selected(String project,String name,List<String> choices,String path)throws Exception{
  JSONObject a=new JSONObject().put("kind","project_read").put("project",project).put("located_path",path);
  if(valid(name,choices))a.put("locator_name067",name).put("locator_candidates067",new JSONArray(choices)).put("choice_verified069",finger(choices));
  return a;
 }
 static class Result{String answer,updated;Integer index;Result(String a,String u,Integer i){answer=a;updated=u;index=i;}Result(String a,String u){this(a,u,null);}Result(String a){this(a,null);}}
 static Result apply(String raw,String project,String[] cmd,JSONObject anchor,List<String> live,long now)throws Exception{
  String mode=cmd[0],arg=cmd[1];JSONObject d=load(raw);
  if("drop".equals(mode)){
   if(arg==null||!arg.equals(FileLocator056.request("Znajdź plik "+arg))||PersonalMemory.sensitive(arg))return new Result(BAD);
   d.remove(key(project,arg));return new Result("Usunąłem zapamiętany wybór pliku dla tej nazwy. Pliki bez zmian.",d.toString());
  }
  List<String> choices=FileSelection067.candidates(anchor,project);String name=anchor==null?null:anchor.optString("locator_name067",null);
  if(!valid(name,choices))return new Result(BAD);
  if(!choices.equals(live))return new Result(STALE);
  if("choose".equals(mode)){
   Integer index=chosen(raw,project,name,choices,now);
   return index==null?new Result(STALE):new Result(FileSelection067.answer(index,choices.get(index-1)),null,index);
  }
  String path=anchor.optString("located_path");
  if(!Arrays.asList("save","replace").contains(mode)||!finger(choices).equals(anchor.optString("choice_verified069"))||!choices.contains(path))return new Result(BAD);
  int index=choices.indexOf(path)+1;String k=key(project,name);JSONArray prior=d.optJSONArray(k);
  JSONObject kept=new JSONObject();Iterator<String> keys=d.keys();while(keys.hasNext()){String i=keys.next();JSONArray r=d.getJSONArray(i);if(active(r,now))kept.put(i,r);}
  if(prior!=null&&active(prior,now)&&(!prior.getString(0).equals(finger(choices))||prior.getInt(1)!=index)&&"save".equals(mode))return new Result("Istnieje inny zapamiętany wybór tej nazwy. Napisz „Zmień zapamiętany wybór pliku” po wskazaniu właściwego pliku.");
  if(!kept.has(k)&&kept.length()>=40)return new Result(BAD);
  kept.put(k,new JSONArray().put(finger(choices)).put(index).put(now));String updated=kept.toString();load(updated);
  return new Result("Zapamiętałem ten wybór na 30 dni dla dokładnie tej nazwy, projektu i listy plików. Zachowuję tylko odciski listy i numer, nie ścieżki ani treści. Kolejny wybór wymaga Twojej decyzji.",updated);
 }
}
