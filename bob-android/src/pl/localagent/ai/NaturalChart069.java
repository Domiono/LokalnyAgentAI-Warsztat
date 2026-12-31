package pl.localagent.ai;
import java.util.*;import java.util.regex.*;import java.nio.*;import java.nio.charset.*;import org.json.*;
/** Evidence-selected local CSV chart. Exact current bytes, no external/model calls. */
final class NaturalChart069{
 static final String KEY="natural_chart069",HOLD="Nie potwierdziłem jednej bezpiecznej tabeli i rodzaju wykresu. Wskaż nazwę CSV oraz, jeśli trzeba, kolumnę z liczbami i kolumnę grupującą. Nie wysyłam ani nie zmieniam danych.",STALE="Tabela albo wybór zmieniły się od pytania. Nie rysuję na podstawie starej decyzji. Ponów polecenie wykresu.";
 static final Pattern LEAD=Pattern.compile("^(?:(?:a |to |teraz |prosze )?(?:zrob|utworz|przygotuj|pokaz|narysuj|wygeneruj) (?:mi )?wykres(?: sum)?\\b|(?:a |to |teraz )?(?:pokaz|przedstaw) (?:mi )?(?:to|te dane|te wyniki|sumy|[a-z0-9_./-]+\\.csv) na wykresie\\b)");
 static final Pattern FILE=Pattern.compile("(?iu)^(?:a |to |teraz |proszę |prosze )?(?:(?:zrób|zrob|utwórz|utworz|przygotuj|pokaż|pokaz|narysuj|wygeneruj) (?:mi )?wykres( sum)? (?:z|dla|na podstawie) (?:pliku |tabeli )?([A-Za-z0-9_./-]{1,160}\\.csv)|(?:pokaż|pokaz|przedstaw) (?:mi )?([A-Za-z0-9_./-]{1,160}\\.csv) na wykresie)$");
 static final Pattern CONTEXT=Pattern.compile("(?:a |to |teraz |prosze )?(?:(?:zrob|utworz|przygotuj|pokaz|narysuj|wygeneruj) (?:mi )?wykres( sum)?(?: z (?:tej tabeli|tych danych|tych wynikow))?|(?:pokaz|przedstaw) (?:mi )?(?:to|te dane|te wyniki|sumy) na wykresie)");
 static final Pattern PRIVATE=Pattern.compile("(?:^|[^a-z0-9])(?:id|identyfikator|kod|numer|nip|pesel|regon|pin|telefon|phone|email|mail|adres|address|nazwisko|imie|name|osoba|klient|customer|kontakt|login|user|konto|account|karta|card|haslo|password|token|secret|credential|private|api)(?:$|[^a-z0-9])"),STRONG=Pattern.compile("hasl|password|token|secret|credential|private.?key|api.?key|pesel|nazwisk|telefon|email|address"),SAFE=Pattern.compile("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ .-]{0,59}");
 static final class Request{String mode,path;boolean sum;int number;Request(String m,String p,boolean s,int n){mode=m;path=p;sum=s;number=n;}}
 static boolean context(JSONObject a){return a!=null&&Arrays.asList("project_read",KEY,"goal_selective_recheck069").contains(a.optString("kind"));}
 static Request request(String text,JSONObject a){
  if(text==null||text.length()>800)return null;
  if(a!=null&&KEY.equals(a.optString("kind"))&&"choose".equals(a.optString("phase"))){
   String t=NaturalChat.fold(text).replaceFirst("[ .!?]+$","");Matcher c=Pattern.compile("(?:wybieram |wybierz |opcja |numer )?([1-8])").matcher(t);
   if(c.matches())return new Request("choose",null,false,Integer.parseInt(c.group(1)));
   if(Arrays.asList("tak","zgoda","wykonaj","zrob").contains(t))return new Request("choose",null,true,1);
   if(Arrays.asList("nie","anuluj","odrzuc").contains(t))return new Request("cancel",null,false,0);
  }
  String raw=text.trim().replaceAll("\\s+"," ").replaceFirst("[ .!?]+$",""),t=NaturalChat.fold(raw);
  if(!LEAD.matcher(t).find()||CsvChart060.request(text)!=null)return null;
  Matcher m=FILE.matcher(raw);if(m.matches()){
   String p=m.group(2)==null?m.group(3):m.group(2);
   return GoalFlow068.validText(text)&&GoalFlow068.lexical(p)?new Request("path",p,m.group(1)!=null,0):new Request("hold",null,false,0);
  }
  if(CONTEXT.matcher(t).matches()){
   if(context(a))return new Request("context",null,t.contains("sum"),0);
   return Arrays.asList("zrob wykres","pokaz wykres","zrob mi wykres","przygotuj wykres").contains(t)?new Request("hold",null,false,0):null;
  }
  return t.contains(".csv")||context(a)&&Pattern.compile("(?:z tej tabeli|z tych danych|z tych wynikow|(?:to|te dane|te wyniki|sumy) na wykresie|wykres(?: sum)?(?: i | oraz |;|,))").matcher(t).find()?new Request("hold",null,false,0):null;
 }
 static boolean privateHead(String h){String n=NaturalChat.fold(h.replaceAll("(?<=[a-ząćęłńóśźż])(?=[A-ZĄĆĘŁŃÓŚŹŻ])"," "));return PRIVATE.matcher(n).find()||STRONG.matcher(n).find();}
 static final class Table{String text;JSONArray options;Table(String t,JSONArray o){text=t;options=o;}}
 static Table candidates(byte[] raw)throws Exception{
  if(raw==null||raw.length<1||raw.length>80000)throw new IllegalArgumentException(HOLD);
  String text=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();
  if(PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))throw new IllegalArgumentException(HOLD);
  List<List<String>> rows=null;int n=0;for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=CsvCheck053.parse(text,sep);if(!r.isEmpty()&&r.get(0).size()>1){rows=r;n++;}}catch(IllegalArgumentException ignored){}
  if(n!=1||rows==null||rows.size()<2||rows.size()>1001)throw new IllegalArgumentException(HOLD);
  List<String> head=new ArrayList<>();Set<String> seen=new HashSet<>();for(String h:rows.get(0)){h=h.trim();if(h.isEmpty()||!seen.add(NaturalChat.fold(h)))throw new IllegalArgumentException(HOLD);head.add(h);}
  if(head.size()<2||head.size()>32)throw new IllegalArgumentException(HOLD);
  for(List<String> r:rows)if(r.size()!=head.size())throw new IllegalArgumentException(HOLD);
  List<String> measures=new ArrayList<>(),groups=new ArrayList<>();List<Boolean> repeated=new ArrayList<>();
  for(int i=0;i<head.size();i++){
   String h=head.get(i);if(!SAFE.matcher(h).matches()||privateHead(h)||PersonalMemory.sensitive(h)||!ProjectReadPolicy.scrub(h).equals(h))continue;
   boolean numeric=true,category=true;Set<String> labels=new HashSet<>();
   for(int j=1;j<rows.size();j++){String v=rows.get(j).get(i).trim();numeric&=CsvStats054.NUM.matcher(v).matches();category&=SAFE.matcher(v).matches()&&!PersonalMemory.sensitive(v)&&ProjectReadPolicy.scrub(v).equals(v);labels.add(v);}
   if(numeric)measures.add(h);else if(category&&labels.size()>=1&&labels.size()<=12){groups.add(h);repeated.add(labels.size()<rows.size()-1);}
  }
  JSONArray options=new JSONArray();for(String v:measures)for(int j=0;j<groups.size();j++){if(options.length()>=8)throw new IllegalArgumentException(HOLD);options.put(new JSONArray().put(v).put(groups.get(j)).put(repeated.get(j)));}
  if(options.length()==0)throw new IllegalArgumentException(HOLD);return new Table(text,options);
 }
 interface Reader{byte[] read(String path)throws Exception;}
 static List<String> historicalPaths(JSONArray history,JSONObject a,String content,GoalFlow068.Host host)throws Exception{
  if(a==null||!host.project.equals(a.optString("project")))return Collections.emptyList();
  GoalFlow068.Evidence e=null;
  if(GoalSelectiveRecheck069.KEY.equals(a.optString("kind")))e=GoalSelectiveRecheck069.evidence(history,a,host);
  else if(a.optBoolean("goal_flow068"))e=GoalFlow068.savedEvidence(history,new GoalFlow068.Action("",a),host);
  if(e!=null){Set<String> p=new LinkedHashSet<>();for(int i=0;i<e.reports.size();i++)if("csvstructure".equals(e.steps.get(i).kind))p.add(e.steps.get(i).path);return new ArrayList<>(p);}
  if("project_read".equals(a.optString("kind"))){
   JSONObject marker=content==null?MeasurementFollow067.previous(history,a,host.project):MeasurementFollow067.validatedMarker(history,a,host.project);
   if(marker!=null&&Arrays.asList("csvstructure").equals(MeasurementFollow067.kinds(marker))){
    ArtifactIntent065.Cmd origin=MeasurementFollow067.parseSource(MeasurementFollow067.sourceText(history,marker.optString("measurement_source067")));
    JSONObject last=history.optJSONObject(history.length()-1);String report=content==null?(last==null?"":last.optString("content")):content;
    if(origin!=null&&origin.path.toLowerCase(Locale.ROOT).endsWith(".csv")&&report.contains("Podstawowe sprawdzenie pliku "+origin.path+":")&&report.contains("CSV: separator ")&&report.contains("rekordy danych "))return Collections.singletonList(origin.path);
   }
  }
  return Collections.emptyList();
 }
 static List<String> originPaths(JSONArray h,String source,GoalFlow068.Host host)throws Exception{
  for(int i=h.length()-1;i>=Math.max(1,h.length()-40);i--){JSONObject row=h.optJSONObject(i);if(row==null||row.optBoolean("context_reset"))break;
   if("user".equals(row.optString("role"))&&TextWorkshop065.digest(row.optString("content")).equals(source)){JSONObject prev=h.optJSONObject(i-1);if(prev==null||!prev.optString("role").equals("assistant")||prev.optBoolean("context_reset"))return Collections.emptyList();return historicalPaths(h,prev.optJSONObject("anchor"),prev.optString("content"),host);}
  }
  return Collections.emptyList();
 }
 static final class Result{String answer;JSONObject anchor;byte[] png;Result(String a,JSONObject m,byte[] p){answer=a;anchor=m;png=p;}}
 static Result run(JSONArray history,JSONObject a,String text,Request req,GoalFlow068.Host host,Reader reader){
  String mode=req.mode,path=req.path;
  try{
   if(mode.equals("cancel"))return new Result("Anulowałem przygotowanie wykresu. Plik bez zmian.",null,null);
   if(mode.equals("hold")||!host.scope.valid())return new Result(HOLD,null,null);
   if(mode.equals("context")){List<String> paths=historicalPaths(history,a,null,host);if(paths.size()!=1)return new Result(HOLD+(paths.isEmpty()?"":" W poprzednim odczycie: "+String.join(", ",paths)+"."),null,null);path=paths.get(0);}
   String source=TextWorkshop065.digest(text);byte[] raw;Table table;JSONArray choice;
   if(mode.equals("choose")){
    if(a==null||a.length()!=8||!host.project.equals(a.optString("project"))||!"choose".equals(a.optString("phase")))throw new IllegalArgumentException(STALE);
    source=a.getString("source");String origin=MeasurementFollow067.sourceText(history,source);Request old=request(origin,new JSONObject().put("kind","project_read"));path=a.getString("path");
    if(old==null||!Arrays.asList("path","context").contains(old.mode)||old.mode.equals("path")&&!path.equals(old.path)||old.sum!=a.getBoolean("sum")||old.mode.equals("context")&&!Collections.singletonList(path).equals(originPaths(history,source,host)))throw new IllegalArgumentException(STALE);
    raw=reader.read(path);table=candidates(raw);if(!ArtifactPhoto.sha(raw).equals(a.optString("sha"))||!GoalContract068.canonical(table.options).equals(GoalContract068.canonical(a.getJSONArray("choices")))||req.number<1||req.number>table.options.length())throw new IllegalArgumentException(STALE);
    if(req.sum&&table.options.length()!=1)return new Result("Wybierz numer jednego z "+table.options.length()+" wykresów. Nie wybrałem za Ciebie.",a,null);
    choice=table.options.getJSONArray(req.number-1);
   }else{
    raw=reader.read(path);table=candidates(raw);choice=table.options.getJSONArray(0);
    if(table.options.length()!=1||choice.getBoolean(2)&&!req.sum){
     JSONObject m=new JSONObject().put("kind",KEY).put("project",host.project).put("phase","choose").put("path",path).put("sha",ArtifactPhoto.sha(raw)).put("choices",table.options).put("source",source).put("sum",req.sum);
     List<String> labels=new ArrayList<>();for(int i=0;i<table.options.length();i++){JSONArray x=table.options.getJSONArray(i);labels.add((i+1)+". Suma "+x.getString(0)+" według "+x.getString(1));}
     return new Result("Z aktualnego pliku "+path+" mogę bez zgadywania utworzyć następujące wykresy. Wybierz numer: "+String.join("; ",labels)+". Każdy słupek oznacza sumę liczbową w grupie. Nie generowałem jeszcze wykresu.",m,null);
    }
   }
   if(!host.scope.valid())throw new IllegalArgumentException(STALE);
   CsvChart060.Result result=CsvChart060.build(table.text,choice.getString(0),choice.getString(1));
   String hash=ArtifactPhoto.sha(raw);JSONObject m=new JSONObject().put("kind",KEY).put("project",host.project).put("phase","done").put("path",path).put("sha",hash).put("value",choice.getString(0)).put("group",choice.getString(1));
   return new Result("Utworzyłem lokalny wykres z odczytanej kopii "+path+": suma "+choice.getString(0)+" według "+choice.getString(1)+".\n"+result.answer+"\nSHA-256 odczytanej tabeli: "+hash+". Oryginał bez zmian; niczego nie wysłałem.",m,result.png);
  }catch(Exception e){return new Result(mode.equals("choose")?STALE:HOLD,null,null);}
 }
}
