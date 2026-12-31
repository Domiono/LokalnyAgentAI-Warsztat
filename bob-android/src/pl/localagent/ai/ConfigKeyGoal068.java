package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Existing schema plus literal reader; change only one misspelled config key. */
final class ConfigKeyGoal068{
 static final String HOLD="Lokalny odczyt i schemat wskazują problem ustawienia, ale nie potwierdziłem jednej bezpiecznej zamiany nazwy. Nie zmieniłem wartości.",STOP="Zatrzymałem sprawdzanie lokalnego ustawienia. Niczego nie zapisałem.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,47}",KEY="[A-Za-z0-9_.-]{4,64}";
 static final Pattern LOAD=Pattern.compile("("+ID+")\\s*=\\s*json\\.load\\(open\\((['\"])([A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\\.json)\\2(?:\\s*,\\s*encoding\\s*=\\s*(['\"])utf-8\\4)?\\)\\)"),HEAD=Pattern.compile("def ("+ID+")\\(\\):"),RETURN=Pattern.compile("[ \\t]+return[ \\t]+("+ID+")\\[(['\"])("+KEY+")\\2\\]");
 static class ReaderFact{final String path,key;final int line;ReaderFact(String p,String k,int l){path=p;key=k;line=l;}}
 static ReaderFact reader(String source){
  try{
   PythonLocalImport064.check(source);List<String> rows=new ArrayList<>();List<Integer> lines=new ArrayList<>();int i=0;
   for(String raw:source.replace("\r\n","\n").split("\n",-1)){i++;if(raw.trim().isEmpty()||raw.trim().startsWith("#"))continue;rows.add(raw.replaceFirst("[ \\t]+$",""));lines.add(i);}
   if(rows.size()!=4||!rows.get(0).equals("import json"))return null;
   Matcher a=LOAD.matcher(rows.get(1)),h=HEAD.matcher(rows.get(2)),b=RETURN.matcher(rows.get(3));
   if(!a.matches()||!h.matches()||!b.matches()||!a.group(1).equals(b.group(1))||Arrays.asList("json","open").contains(a.group(1))||Arrays.asList("json","open",a.group(1)).contains(h.group(1)))return null;
   Set<String> reserved=new HashSet<>(Arrays.asList("False","None","True","and","as","assert","async","await","break","class","continue","def","del","elif","else","except","finally","for","from","global","if","import","in","is","lambda","nonlocal","not","or","pass","raise","return","try","while","with","yield"));
   if(reserved.contains(a.group(1))||reserved.contains(h.group(1)))return null;
   return new ReaderFact(a.group(3),b.group(3),lines.get(3));
  }catch(Exception e){return null;}
 }
 static class Edit{final String old,next;Edit(String o,String n){old=o;next=n;}}
 static Edit prepare(String source,String spec,String wanted)throws Exception{
  JSONObject doc=SchemaDefaultsRepair067.checked(source),rules=SchemaDefaultsRepair067.checked(spec),props=rules.optJSONObject("properties");JSONArray required=rules.optJSONArray("required");
  if(doc.has(wanted)||!Boolean.FALSE.equals(rules.opt("additionalProperties"))||props==null||required==null)return null;
  String before=JsonSchema056.report(source,spec);
  List<String> missing=new ArrayList<>(),extra=new ArrayList<>();for(int i=0;i<required.length();i++){String k=required.getString(i);if(!doc.has(k))missing.add(k);}for(Iterator<String>i=doc.keys();i.hasNext();){String k=i.next();if(!props.has(k))extra.add(k);}
  if(missing.size()!=1||!missing.get(0).equals(wanted)||extra.size()!=1||!extra.get(0).matches(KEY)||!before.startsWith("Kontrola JSON według schematu: brak wymaganych pól 1, błędne typy 0, niedozwolone dodatkowe pola 1."))return null;
  String old=extra.get(0);Object v=doc.get(old);int d=TraceNameRepair066.distance(old,wanted);
  if(d<1||d>2||v instanceof JSONObject||v instanceof JSONArray||props.optJSONObject(wanted)==null||!SchemaDefaultsRepair067.kind(v).equals(props.getJSONObject(wanted).getString("type")))return null;
  if(v instanceof String&&(((String)v).length()>256||((String)v).matches("(?s).*[\\x00-\\x1F].*")))return null;
  if(v instanceof Number&&(!Double.isFinite(((Number)v).doubleValue())||Math.abs(((Number)v).doubleValue())>1e12))return null;
  for(Iterator<String> i=doc.keys();i.hasNext();){Object val=doc.get(i.next());if(val instanceof JSONObject||val instanceof JSONArray)return null;}
  Matcher m=Pattern.compile("\""+Pattern.quote(old)+"\"(?=\\s*:)").matcher(source);if(!m.find())return null;int start=m.start(),end=m.end();if(m.find())return null;
  String next=source.substring(0,start)+"\""+wanted+"\""+source.substring(end);JSONObject after=SchemaDefaultsRepair067.checked(next);
  if(after.length()!=doc.length()||after.has(old)||!after.has(wanted)||!SchemaDefaultsRepair067.jsonValue(after.get(wanted)).equals(SchemaDefaultsRepair067.jsonValue(v)))return null;
  for(Iterator<String>i=doc.keys();i.hasNext();){String k=i.next();if(k.equals(old))continue;if(!after.has(k)||!SchemaDefaultsRepair067.jsonValue(after.get(k)).equals(SchemaDefaultsRepair067.jsonValue(doc.get(k))))return null;}
  if(!JsonSchema056.report(next,spec).startsWith("Kontrola JSON według schematu: brak wymaganych pól 0, błędne typy 0, niedozwolone dodatkowe pola 0."))return null;
  return new Edit(old,next);
 }
 static class Fault{final String source,path,spec,key;final int line;final Edit edit;Fault(String s,ReaderFact r,String q,Edit e){source=s;path=r.path;spec=q;key=r.key;line=r.line;edit=e;}}
 static Boolean semanticAuthority(String goal){
  if(!"audio".equals(SemanticFileScope068.infer(goal))||!DiagnosisProtocol.symptom(goal))return null;
  Boolean allow=CodingGoalHost068.authority(goal,"diagnosis");
  String clean=CodingGoalHost068.REPAIR.matcher(CodingGoalHost068.NEGATED.matcher(NaturalChat.fold(goal)).replaceAll(" ")).replaceAll("");
  return allow==null||SemanticFileScope068.mixed(clean)?null:allow;
 }
 static boolean semanticMixed(String goal){
  String t=NaturalChat.fold(goal);
  return !ArtifactIntent065.PATH.matcher(goal).find()&&SemanticFileScope068.SCOPE.matcher(t).find()&&SemanticFileScope068.F.get("audio").noun.matcher(t).find()&&DiagnosisProtocol.symptom(goal)&&SemanticFileScope068.mixed(CodingGoalHost068.REPAIR.matcher(CodingGoalHost068.NEGATED.matcher(t).replaceAll(" ")).replaceAll(""));
 }
 static boolean semanticInventory(String goal,Collection<String> paths){
  if(!"audio".equals(SemanticFileScope068.infer(goal)))return true;
  for(String p:paths)if(SemanticFileScope068.extensions("audio").contains(GoalFlow068.ext(p)))return false;
  return true;
 }
 static SchemaDefaultsRepair067.Result scan(String goal,boolean allow,List<String>listing,String project,ProjectAudit052.Reader read)throws Exception{
  Set<String> paths=new TreeSet<>(listing);if(!semanticInventory(goal,paths))return null;if(paths.stream().noneMatch(p->!p.contains("/")&&p.endsWith(".schema.json")&&paths.contains(p.substring(0,p.length()-12)+".json")))return null;Map<String,String> sources=new TreeMap<>(),configs=new TreeMap<>();Map<String,byte[]> marks=new TreeMap<>();long total=0;
  for(String p:paths)if(p.endsWith(".py")){
   if(!FunctionProbe059.safe(p)||sources.size()>=48)return null;byte[] b=ProjectAudit052.read(read,p);total+=b.length;if(total>2000000)return null;
   sources.put(p,TraceAudit052.text(b));marks.put(p,b);
  }
  if(sources.isEmpty()||sources.keySet().stream().filter(p->!DiagnosisProtocol.testFile(p)).count()>8)return null;
  DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(sources.keySet()),sources::get,goal);if(rank.skipped>0)return null;
  List<Fault> faults=new ArrayList<>();
  for(DiagnosisProtocol.Candidate c:rank.candidates){
   if(c.score<5||c.path.contains("/")||DiagnosisProtocol.testFile(c.path))continue;ReaderFact f=reader(sources.get(c.path));if(f==null)continue;String spec=f.path.substring(0,f.path.length()-5)+".schema.json";
   if(!paths.contains(f.path)||!paths.contains(spec))continue;
   for(String p:Arrays.asList(f.path,spec))if(!configs.containsKey(p)){byte[] b=ProjectAudit052.read(read,p);total+=b.length;if(total>2000000)return null;configs.put(p,TraceAudit052.text(b));marks.put(p,b);}
   try{
    JSONObject doc=SchemaDefaultsRepair067.checked(configs.get(f.path)),rule=SchemaDefaultsRepair067.checked(configs.get(spec));JSONArray req=rule.optJSONArray("required");if(doc.has(f.key)||req==null)continue;
    boolean needed=false;for(int i=0;i<req.length();i++)if(f.key.equals(req.get(i)))needed=true;if(!needed)continue;
    Edit edit;try{edit=prepare(configs.get(f.path),configs.get(spec),f.key);}catch(Exception e){edit=null;}faults.add(new Fault(c.path,f,spec,edit));
   }catch(Exception ignored){}
  }
  if(faults.isEmpty())return null;
  for(Map.Entry<String,byte[]> e:marks.entrySet())if(!Arrays.equals(e.getValue(),ProjectAudit052.read(read,e.getKey())))throw new IOException(SchemaDefaultsRepair067.STALE);
  StringBuilder out=new StringBuilder();for(Fault f:faults.subList(0,Math.min(6,faults.size()))){if(out.length()>0)out.append("\n");out.append(ProjectAudit052.label(f.source)).append(":").append(f.line).append(" odczytuje ustawienie ").append(f.key).append(" z ").append(ProjectAudit052.label(f.path)).append(". Istniejący schemat ").append(ProjectAudit052.label(f.spec)).append(" wymaga tego pola, lecz plik go nie zawiera.");}
  if(faults.size()!=1||faults.get(0).edit==null)return new SchemaDefaultsRepair067.Result(out+"\n"+HOLD,null,null,null,null);
  Fault f=faults.get(0);Edit edit=f.edit;
  Pattern oldKey=Pattern.compile("(['\"])"+Pattern.quote(edit.old)+"\\1");
  for(String body:sources.values())if(oldKey.matcher(body).find())return new SchemaDefaultsRepair067.Result(out+"\n"+HOLD+" Istnieje inne odwołanie do starej nazwy.",null,null,null,null);
  out.append("\nPole ").append(edit.old).append(" ma ten sam typ, a jego nazwa różni się najwyżej dwoma znakami. Kontrola według istniejącego schematu po zmianie: zero braków, błędnych typów i dodatkowych pól.");
  if(!allow)return new SchemaDefaultsRepair067.Result(out+"\nMożna zmienić samą nazwę, zachowując obecną wartość. Zgodnie z prośbą tylko sprawdziłem.",null,null,null,null);
  StringBuilder marker=new StringBuilder(project).append('\n').append(goal).append('\n');for(String p:paths)marker.append(p).append('\n');
  for(Map.Entry<String,byte[]> e:marks.entrySet())marker.append(e.getKey()).append('=').append(ExampleMemory059.digest(TraceAudit052.text(e.getValue()))).append('\n');
  String stamp="config_key068:"+ExampleMemory059.digest(marker.toString()+f.path+"\n"+ExampleMemory059.digest(edit.next));
  return new SchemaDefaultsRepair067.Result(out+"\nPrzygotowałem zmianę wyłącznie nazwy "+edit.old+" → "+f.key+"; obecna wartość i reszta pliku bez zmian. Zatwierdź zapis. Nie uruchamiałem projektu.",f.path,edit.next,configs.get(f.path),stamp);
 }
 static JSONObject plan(String goalHash,String project,boolean allow)throws Exception{
  JSONArray steps=new JSONArray().put(new JSONObject().put("id","inspect").put("tool","config_schema_evidence").put("args",new JSONObject().put("candidate",allow)).put("effect",allow?"local_candidate":"local_read"));
  if(allow)steps.put(new JSONObject().put("id","review").put("tool","coding_review").put("args",new JSONObject()).put("effect","review_proposal"));
  return GoalContract068.build(goalHash,project,steps,"none",2);
 }
}
