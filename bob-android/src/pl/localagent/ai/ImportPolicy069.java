package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** User-declared import names, exact local policy and bounded literal audit. */
final class ImportPolicy069{
 static final String KEY="import_policy069",BAD="Nie potwierdziłem ograniczenia lub odczytu Python w wybranym projekcie. Nie zmieniam kodu ani pamięci.",MISSING="Nie mam zapamiętanych zakazów importu dla tego projektu.",STALE="Projekt, plik, propozycja lub pamięć ograniczeń zmieniły się podczas kontroli.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,59}",MOD=ID+"(?:\\."+ID+")*",PART=MOD+"(?:\\s+as\\s+"+ID+")?",FROMPART="(?:\\*|"+ID+"(?:\\s+as\\s+"+ID+")?)";
 static final Pattern IMPORT=Pattern.compile("\\s*import\\s+("+PART+"(?:\\s*,\\s*"+PART+")*)\\s*"),FROM=Pattern.compile("\\s*from\\s+("+MOD+")\\s+import\\s+"+FROMPART+"(?:\\s*,\\s*"+FROMPART+")*\\s*"),TOKEN=Pattern.compile("\\b(?:import|from|__import__|import_module|exec|eval)\\b");
 static String[] request(String text){
  if(text==null||text.length()>400)return null;String t=text.trim().replaceFirst("[.!?]+$","");
  Matcher m=Pattern.compile("(?iu)(zapami[ęe]taj zakaz importu|usu[ńn] zakaz importu) ("+ID+") w tym projekcie").matcher(t);
  if(m.matches())return new String[]{NaturalChat.fold(m.group(1)).startsWith("zapamietaj")?"save":"drop",m.group(2)};
  if(NaturalChat.fold(t).equals("pokaz zakazy importu w tym projekcie"))return new String[]{"show",null};
  if(NaturalChat.fold(t).equals("sprawdz poprawke wedlug zapamietanych zakazow importu"))return new String[]{"draft",null};
  m=Pattern.compile("(?iu)sprawd[źz] plik ([A-Za-z0-9_./-]{1,155}\\.py) wed[łl]ug zapami[ęe]tanych zakaz[oó]w importu").matcher(t);
  return m.matches()?new String[]{"check",m.group(1)}:null;
 }
 static boolean valid(String m){return m!=null&&m.matches(ID)&&!PersonalMemory.sensitive(m)&&ProjectReadPolicy.scrub(m).equals(m)&&!Pattern.compile("secret|credential|password|token|private_key",Pattern.CASE_INSENSITIVE).matcher(m).find();}
 static void need(boolean b)throws Exception{if(!b)throw new java.io.IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=60000);JsonFormat052.validate(raw);JSONObject d=new JSONObject(raw);need(d.length()<=24);
  Iterator<String> keys=d.keys();while(keys.hasNext()){String k=keys.next();JSONArray r=d.getJSONArray(k);need(k.matches("[a-f0-9]{64}")&&r.length()>=1&&r.length()<=16);String previous="";
   for(int i=0;i<r.length();i++){need(r.get(i) instanceof String);String m=r.getString(i);need(valid(m)&&m.compareTo(previous)>0);previous=m;}
  }return d;
 }
 static class Result{String answer,updated;List<String> rules;Result(String a,String u,List<String> r){answer=a;updated=u;rules=r;}Result(String a,String u){this(a,u,null);}Result(String a){this(a,null);}}
 static Result apply(String raw,String project,String[] cmd)throws Exception{
  need(project.matches("[a-f0-9]{64}"));JSONObject d=load(raw);JSONArray prior=d.optJSONArray(project);List<String> rules=new ArrayList<>();if(prior!=null)for(int i=0;i<prior.length();i++)rules.add(prior.getString(i));
  String mode=cmd[0],arg=cmd[1],answer;
  if(mode.equals("show"))return new Result(rules.isEmpty()?MISSING:"Zapamiętane zakazy importu: "+String.join(", ",rules)+".");
  if(mode.equals("save")||mode.equals("drop")){
   need(valid(arg));
   if(mode.equals("save")){
    if(!rules.contains(arg)){need(rules.size()<16&&(d.has(project)||d.length()<24));rules.add(arg);Collections.sort(rules);}
    answer="Zapamiętałem zakaz importu "+arg+" w tym projekcie. Będę go sprawdzał na Twoje polecenie; sam nie zmieniam kodu.";
   }else{
    if(!rules.remove(arg))return new Result(MISSING);
    answer="Usunąłem zakaz importu "+arg+". Kod bez zmian.";
   }
   if(rules.isEmpty())d.remove(project);else d.put(project,new JSONArray(rules));
   String updated=d.toString();load(updated);return new Result(answer,updated);
  }
  return rules.isEmpty()?new Result(MISSING):new Result(null,null,rules);
 }
 static class Evidence{Map<String,Integer> counts=new HashMap<>();int unknown,total;List<String> rows=new ArrayList<>();}
 static Evidence inspect(String source,List<String> rules)throws Exception{
  need(ProjectReadPolicy.scrub(source).equals(source)&&"ok".equals(PythonLexical063.scan(source).status));
  Evidence e=new Evidence();List<String> clean=DiagnosisEvidence065.masked(source.split("\\r?\\n",-1),".py");int i=0;
  for(String line:clean){i++;Matcher m=IMPORT.matcher(line),n=FROM.matcher(line);List<String> modules=new ArrayList<>();
   if(m.matches())for(String v:m.group(1).split(","))modules.add(v.trim().split("\\s+")[0].split("\\.")[0]);
   else if(n.matches())modules.add(n.group(1).split("\\.")[0]);
   else{if(TOKEN.matcher(line).find())e.unknown++;continue;}
   for(String mod:modules)if(rules.contains(mod)){e.total++;e.counts.put(mod,e.counts.getOrDefault(mod,0)+1);if(e.rows.size()<16)e.rows.add("• wiersz "+i+": "+mod);}
  }return e;
 }
 static String report(String path,List<String> rules,String old,String next)throws Exception{
  Evidence b=inspect(old,rules),a=b;String text;
  if(next==null)text="Zakazy importu w "+path+": "+b.total+" jawnych naruszeń; niepotwierdzone konstrukcje "+b.unknown+".";
  else{
   a=inspect(next,rules);int gains=0;for(String k:rules)gains+=Math.max(0,a.counts.getOrDefault(k,0)-b.counts.getOrDefault(k,0));
   text="Zakazy importu w poprawce "+path+": przed "+b.total+", po "+a.total+"; nowe jawne naruszenia "+gains+". Niepotwierdzone konstrukcje: przed "+b.unknown+", po "+a.unknown+".";
   if(gains>0)text+=" Nie zalecam zapisu tej poprawki przed zmianą wyboru bibliotek.";
  }
  return text+(a.rows.isEmpty()?"":"\n"+String.join("\n",a.rows))+"\nTo kontrola jawnych bezwzględnych nazw importu, nie pełne wykrywanie zależności dynamicznych ani instalacji bibliotek. Nie uruchomiłem kodu, nie zmieniłem pliku ani propozycji.";
 }
}
