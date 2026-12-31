package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** User-defined structural expectations; only exact top-level key/type saved, no values. */
final class JsonRequirements069{
 static final String KEY="json_requirements069",BAD="Nie potwierdziłem wymagania JSON. Wskaż jawny plik projektu, zwykłą nazwę pola i typ. Wymagam poprawnego obiektu JSON bez duplikatów. Nie zmieniam pliku ani pamięci.",MISSING="Nie mam zapamiętanego wymagania dla tego pliku i projektu.",STALE="Plik, projekt lub pamięć wymagań zmieniły się podczas kontroli. Niczego nie zapisałem.";
 static final String PATH="[A-Za-z0-9_./-]{1,155}\\.json",FIELD="[A-Za-z][A-Za-z0-9_-]{0,39}";
 static final Set<String> TYPES=new HashSet<>(Arrays.asList("liczba","tekst","logiczna","obiekt","tablica","null","brak"));
 static final Map<String,String> TO=new HashMap<>(),FROM=new HashMap<>();
 static{String[] a={"liczba","tekst","logiczna","obiekt","tablica","null","brak"},b={"number","string","boolean","object","array","null","absent"};for(int i=0;i<a.length;i++){TO.put(a[i],b[i]);FROM.put(b[i],a[i]);}}
 static boolean safePath(String p){return p!=null&&p.matches("(?i)"+PATH)&&ProjectVocabulary065.pathOk(p);}
 static boolean fieldOk(String k){return k!=null&&k.matches(FIELD)&&!PersonalMemory.sensitive(k)&&ProjectReadPolicy.scrub(k).equals(k)&&!Pattern.compile("secret|credential|password|token|private.?key|api.?key|haslo",Pattern.CASE_INSENSITIVE).matcher(k).find();}
 static class Command{String mode,path,field,type;Command(String m,String p,String f,String t){mode=m;path=p;field=f;type=t;}}
 static Command request(String text){
  if(text==null||text.length()>400)return null;String t=text.trim().replaceFirst("[.!?]+$","");
  Matcher m=Pattern.compile("(?iu)(zapami[ęe]taj|zmie[ńn]) wymaganie JSON w ("+PATH+"):\\s*pole ("+FIELD+") ma by[ćc] ("+String.join("|",TYPES)+")").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(m.group(1)).equals("zmien")?"replace":"save",m.group(2),m.group(3),TO.get(NaturalChat.fold(m.group(4))));
  m=Pattern.compile("(?iu)usu[ńn] wymaganie JSON w ("+PATH+"):\\s*pole ("+FIELD+")").matcher(t);
  if(m.matches())return new Command("drop",m.group(1),m.group(2),null);
  m=Pattern.compile("(?iu)sprawd[źz] zapami[ęe]tane wymagania JSON w ("+PATH+")").matcher(t);
  if(m.matches())return new Command("check",m.group(1),null,null);
  m=Pattern.compile("(?iu)sprawd[źz] JSON ("+PATH+") wed[łl]ug zapami[ęe]tanych wymaga[ńn] z ("+PATH+")").matcher(t);
  if(m.matches())return new Command("compare",m.group(2),m.group(1),null);
  return Pattern.compile("^(?:zapamietaj|zmien|usun) wymaganie json\\b|^sprawdz zapamietane wymagania json\\b").matcher(NaturalChat.fold(t)).find()?new Command("bad",null,null,null):null;
 }
 static void need(boolean b)throws Exception{if(!b)throw new java.io.IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=60000);JsonFormat052.validate(raw);JSONObject data=new JSONObject(raw);need(data.length()<=24);
  Iterator<String> keys=data.keys();while(keys.hasNext()){String k=keys.next();JSONObject rules=data.getJSONObject(k);need(k.matches("[a-f0-9]{64}")&&rules.length()>=1&&rules.length()<=12);Iterator<String> fields=rules.keys();while(fields.hasNext()){String f=fields.next();need(fieldOk(f)&&rules.get(f) instanceof String&&FROM.containsKey(rules.getString(f)));}}
  return data;
 }
 static Map<String,String> shape(String source)throws Exception{
  need(ProjectReadPolicy.scrub(source).equals(source));Map<String,String> paths=JsonShape052.shape(source);need("obiekt".equals(paths.get("")));
  Map<String,String> fields=new HashMap<>();for(Map.Entry<String,String> e:paths.entrySet()){String p=e.getKey();if(p.startsWith("/")&&p.indexOf('/',1)<0&&TO.containsKey(e.getValue()))fields.put(p.substring(1).replace("~1","/").replace("~0","~"),TO.get(e.getValue()));}
  return fields;
 }
 static class Report{int good;String answer;Report(int g,String a){good=g;answer=a;}}
 static Report report(JSONObject rules,Map<String,String> actual)throws Exception{
  int good=0;List<String> keys=new ArrayList<>();rules.keys().forEachRemaining(keys::add);Collections.sort(keys);StringBuilder rows=new StringBuilder();
  for(String f:keys){String expected=rules.getString(f),observed=actual.getOrDefault(f,"absent");boolean ok=expected.equals(observed);if(ok)good++;
   rows.append("\n• ").append(f).append(": oczekiwano ").append(FROM.get(expected)).append(", odczytano ").append(FROM.get(observed)).append(" — ").append(ok?"OK":"NIEZGODNE");}
  return new Report(good,"Kontrola wymagań JSON: "+good+"/"+rules.length()+" zgodnych."+rows+"\nNie pokazuję wartości i nie zmieniam pliku.");
 }
 static class Result{String answer,updated;Result(String a,String u){answer=a;updated=u;}Result(String a){this(a,null);}}
 static Result apply(String raw,String project,Command c,String source,String target)throws Exception{
  need(safePath(c.path)&&project.matches("[a-f0-9]{64}"));String key=ExampleMemory059.digest(project+"\n"+c.path);JSONObject data=load(raw),rules=data.optJSONObject(key);if(rules==null)rules=new JSONObject();
  if("drop".equals(c.mode)){
   if(!fieldOk(c.field)||!rules.has(c.field))return new Result(MISSING);
   rules.remove(c.field);if(rules.length()==0)data.remove(key);return new Result("Usunąłem wymaganie JSON dla pola "+c.field+". Plik bez zmian.",data.toString());
  }
  if("compare".equals(c.mode)){
   if(rules.length()==0)return new Result(MISSING);
   need(safePath(c.field)&&!c.field.equals(c.path));if(report(rules,shape(source)).good!=rules.length())return new Result("Wymagania źródłowe nie są aktualnie spełnione. Nie zastosowałem ich do drugiego pliku.");
   return new Result("Źródło spełnia wszystkie zapamiętane wymagania. Drugi plik: "+report(rules,shape(target)).answer+"\nNie zapisałem wymagań dla drugiego pliku.");
  }
  Map<String,String> actual=shape(source);
  if("check".equals(c.mode))return new Result(rules.length()==0?MISSING:report(rules,actual).answer);
  need(Arrays.asList("save","replace").contains(c.mode)&&fieldOk(c.field)&&FROM.containsKey(c.type));
  if("save".equals(c.mode)&&rules.has(c.field)&&!c.type.equals(rules.getString(c.field)))return new Result("To pole ma już inne wymaganie. Napisz „Zmień wymaganie JSON”, aby je jawnie zastąpić.");
  if("replace".equals(c.mode)&&!rules.has(c.field))return new Result(MISSING);
  need(rules.has(c.field)||rules.length()<12&&(data.has(key)||data.length()<24));
  rules.put(c.field,c.type);data.put(key,rules);String updated=data.toString();load(updated);
  return new Result("Zapamiętałem Twoje wymaganie JSON (typ albo brak pola, nie jego wartość). "+report(rules,actual).answer,updated.equals(raw)?null:updated);
 }
}
