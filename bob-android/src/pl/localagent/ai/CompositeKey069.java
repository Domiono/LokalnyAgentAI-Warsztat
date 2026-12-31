package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** User-owned composite CSV uniqueness rule; no values retained. */
final class CompositeKey069{
 static final String KEY="composite_key069",PATH="[A-Za-z0-9_./-]{1,155}\\.csv",COL=JsonRequirements069.FIELD;
 static final String BAD="Nie potwierdziłem składni wymagania lub poprawnego CSV. Nie zmieniam pamięci ani pliku.",MISSING="Nie mam zapamiętanego klucza złożonego dla tego pliku i projektu.",STALE="Plik, projekt lub pamięć zmieniły się podczas kontroli. Niczego nie zapisałem.";
 static boolean safePath(String p){return p!=null&&p.matches("(?i)"+PATH)&&p.split("/",-1).length<=8&&ProjectRoutines065.safePath(p)&&!PersonalMemory.sensitive(p)&&ProjectReadPolicy.scrub(p).equals(p);}
 static class Command{String mode,path,a,b;Command(String m,String p,String a,String b){mode=m;path=p;this.a=a;this.b=b;}}
 static Command request(String text){
  if(text==null||text.length()>400)return null;String t=text.trim().replaceFirst("[.!?]+$","");
  Matcher natural=Pattern.compile("(?iu)zapami[ęe]taj, [żz]e w ("+PATH+") para ("+COL+") i ("+COL+") musi by[ćc] unikalna").matcher(t);
  if(natural.matches())return new Command("save",natural.group(1),natural.group(2),natural.group(3));
  Matcher m=Pattern.compile("(?iu)(zapami[ęe]taj|zmie[ńn]) klucz z[łl]o[żz]ony w ("+PATH+"):\\s*("+COL+") i ("+COL+")").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(m.group(1)).equals("zapamietaj")?"save":"replace",m.group(2),m.group(3),m.group(4));
  m=Pattern.compile("(?iu)(usu[ńn]|sprawd[źz]) zapami[ęe]tany klucz z[łl]o[żz]ony w ("+PATH+")").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(m.group(1)).equals("usun")?"drop":"check",m.group(2),null,null);
  m=Pattern.compile("(?iu)sprawd[źz] klucz z[łl]o[żz]ony w ("+PATH+") wed[łl]ug wymagania z ("+PATH+")").matcher(t);
  if(m.matches())return new Command("compare",m.group(2),m.group(1),null);
  return Pattern.compile("^(?:zapamietaj|zmien|sprawdz|usun) (?:zapamietany )?klucz zlozony\\b").matcher(NaturalChat.fold(t)).find()?new Command("bad",null,null,null):null;
 }
 static void need(boolean b)throws Exception{if(!b)throw new java.io.IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=60000);JsonFormat052.validate(raw);JSONObject d=new JSONObject(raw);need(d.length()<=24);
  Iterator<String> ks=d.keys();while(ks.hasNext()){String k=ks.next();JSONArray r=d.getJSONArray(k);need(k.matches("[a-f0-9]{64}")&&r.length()==2&&r.get(0) instanceof String&&r.get(1) instanceof String&&JsonRequirements069.fieldOk(r.getString(0))&&JsonRequirements069.fieldOk(r.getString(1))&&r.getString(0).compareTo(r.getString(1))<0);}
  return d;
 }
 static String report(String source,List<String> cols)throws Exception{
  need(source!=null&&source.getBytes(StandardCharsets.UTF_8).length<=80000&&ProjectReadPolicy.scrub(source).equals(source));
  int candidates=0;List<List<String>> rows=null;
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=CsvCheck053.parse(source,sep);if(!r.isEmpty()&&r.get(0).size()>1){rows=r;candidates++;}}catch(IllegalArgumentException ignored){}
  need(candidates==1);List<String> h=rows.get(0);need(new HashSet<>(h).size()==h.size()&&h.containsAll(cols)&&h.stream().allMatch(c->!c.trim().isEmpty()));
  int a=h.indexOf(cols.get(0)),b=h.indexOf(cols.get(1)),empty=0,shape=0,repeat=0;
  Map<List<String>,List<Integer>> groups=new LinkedHashMap<>();
  for(int n=1;n<rows.size();n++){List<String> r=rows.get(n);if(r.size()!=h.size()){shape++;continue;}List<String> pair=Arrays.asList(r.get(a),r.get(b));if(pair.stream().anyMatch(c->c.matches("[ \\t\\n\\r\\x0B\\f]*"))){empty++;continue;}groups.computeIfAbsent(pair,k->new ArrayList<>()).add(n+1);}
  StringBuilder detail=new StringBuilder();for(List<Integer> r:groups.values())if(r.size()>1){repeat++;if(repeat<=8){detail.append("\n• Numery rekordów: ");for(int j=0;j<Math.min(10,r.size());j++){if(j>0)detail.append(", ");detail.append(r.get(j));}}}
  String verdict=repeat>0||empty>0||shape>0?"NIEZGODNE":rows.size()>1?"ZGODNE":"NIEPOTWIERDZONE";
  return "Klucz złożony ("+cols.get(0)+" + "+cols.get(1)+"): "+verdict+". Rekordy "+(rows.size()-1)+"; grupy powtórzonych par "+repeat+"; puste składniki "+empty+"; zły układ "+shape+"."+detail+"\nPorównuję dokładne pary pól, nie pojedyncze kolumny. Nie pokazuję ani nie zapamiętuję wartości pól i nie zmieniam CSV.";
 }
 static class Result{String answer,updated;Result(String a,String u){answer=a;updated=u;}Result(String a){this(a,null);}}
 static Result apply(String raw,String project,Command c,String source)throws Exception{
  need(safePath(c.path)&&project.matches("[a-f0-9]{64}"));String key=ExampleMemory059.digest(project+"\n"+c.path);JSONObject data=load(raw);JSONArray cols=data.optJSONArray(key);
  if("drop".equals(c.mode)){if(cols==null)return new Result(MISSING);data.remove(key);return new Result("Usunąłem wymaganie klucza złożonego. CSV bez zmian.",data.toString());}
  if("check".equals(c.mode)||"compare".equals(c.mode)){if(cols==null)return new Result(MISSING);return new Result(report(source,Arrays.asList(cols.getString(0),cols.getString(1)))+("compare".equals(c.mode)?"\nNie zapisałem wymagania dla drugiego pliku.":""));}
  need(Arrays.asList("save","replace").contains(c.mode)&&JsonRequirements069.fieldOk(c.a)&&JsonRequirements069.fieldOk(c.b)&&!c.a.equals(c.b));
  List<String> pair=Arrays.asList(c.a,c.b);Collections.sort(pair);
  if(cols!=null&&(!cols.getString(0).equals(pair.get(0))||!cols.getString(1).equals(pair.get(1)))&&"save".equals(c.mode))return new Result("Jest już inny zapamiętany klucz. Napisz „Zmień klucz złożony”, aby go zastąpić.");
  if("replace".equals(c.mode)&&cols==null)return new Result(MISSING);
  need(cols!=null||data.length()<24);String ans=report(source,pair);data.put(key,new JSONArray(pair));String updated=data.toString();load(updated);
  return new Result("Zapamiętałem Twoje wymaganie unikalności par. "+ans,updated);
 }
}
