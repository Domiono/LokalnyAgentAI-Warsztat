package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact local dictionary field mismatch and independent ordinary literal tests. No project execution. */
final class PayloadKeyGoal068{
 static final String HOLD="Potwierdziłem nieistniejące pole lokalnego wyniku, ale nie jedną zgodną poprawkę w niezależnych próbach. Niczego nie zmieniłem.",STOP="Zatrzymałem sprawdzanie lokalnego wyniku. Nie zapisałem pliku.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,47}",KEY="[A-Za-z][A-Za-z0-9_]{3,47}";
 static final Pattern IMP=Pattern.compile("from ("+ID+") import ("+ID+")(?: as ("+ID+"))?"),HEAD=Pattern.compile("def ("+ID+")\\(("+ID+"(?:, *"+ID+"){0,2})\\):"),RET=Pattern.compile("[ \\t]+return[ \\t]+("+ID+")\\(("+ID+"(?:, *"+ID+"){0,2})\\)\\[(['\"])("+KEY+")\\3\\]");
 static final String TOKEN="(?:\"[A-Za-z0-9 _.-]{0,96}\"|'[A-Za-z0-9 _.-]{0,96}'|True|False|-?(?:0|[1-9][0-9]{0,7})(?:\\.[0-9]{1,6})?|"+ID+")";
 static final Pattern PAIR=Pattern.compile("\\s*(['\"])("+KEY+")\\1\\s*:\\s*("+TOKEN+")\\s*");
 static final Set<String> RESERVED=new HashSet<>(Arrays.asList("False","None","True","and","as","assert","async","await","break","class","continue","def","del","elif","else","except","finally","for","from","global","if","import","in","is","lambda","nonlocal","not","or","pass","raise","return","try","while","with","yield"));
 static class Row{final String text;final int line;Row(String t,int l){text=t;line=l;}}
 static List<Row> rows(String s)throws Exception{PythonLocalImport064.check(s);List<Row> out=new ArrayList<>();int i=0;for(String line:s.replace("\r\n","\n").split("\n",-1)){i++;if(!line.trim().isEmpty()&&!line.trim().startsWith("#"))out.add(new Row(line.replaceFirst("[ \\t]+$",""),i));}return out;}
 static List<String> params(String s){List<String> v=new ArrayList<>();for(String p:s.split(","))v.add(p.trim());return v;}
 static boolean ids(List<String> p){return p.size()>=1&&p.size()<=3&&new HashSet<>(p).size()==p.size()&&p.stream().noneMatch(RESERVED::contains);}
 static class Consumer{String module,name,missing,quote;List<String> params;int line;Consumer(String m,String n,List<String> p,String k,int l,String q){module=m;name=n;params=p;missing=k;line=l;quote=q;}}
 static Consumer consumer(String source){
  try{List<Row> r=rows(source);if(r.size()!=3)return null;Matcher a=IMP.matcher(r.get(0).text),h=HEAD.matcher(r.get(1).text),b=RET.matcher(r.get(2).text);if(!a.matches()||!h.matches()||!b.matches())return null;
   List<String> p=params(h.group(2));String alias=a.group(3)==null?a.group(2):a.group(3);
   if(!ids(p)||RESERVED.contains(a.group(1))||RESERVED.contains(a.group(2))||RESERVED.contains(alias)||RESERVED.contains(h.group(1))||!alias.equals(b.group(1))||p.contains(alias)||alias.equals(h.group(1))||!p.equals(params(b.group(2))))return null;
   return new Consumer(a.group(1),a.group(2),p,b.group(4),r.get(2).line,b.group(3));
  }catch(Exception e){return null;}
 }
 static class Field{final int param;final Object literal;Field(int p,Object l){param=p;literal=l;}Object value(List<Object> row){return param>=0?row.get(param):literal;}}
 static Map<String,Field> producer(String source,String name,int count){
  try{List<Row> rows=rows(source);if(rows.size()!=2)return null;Matcher h=HEAD.matcher(rows.get(0).text);if(!h.matches()||!h.group(1).equals(name)||RESERVED.contains(name))return null;
   List<String> p=params(h.group(2));if(!ids(p)||p.size()!=count)return null;
   Matcher r=Pattern.compile("[ \\t]+return[ \\t]+\\{(.*)\\}").matcher(rows.get(1).text);if(!r.matches())return null;
   Map<String,Field> fields=new TreeMap<>();for(String pair:r.group(1).split(",",-1)){
    Matcher m=PAIR.matcher(pair);if(!m.matches()||fields.size()>=8||fields.containsKey(m.group(2)))return null;String token=m.group(3);int pos=p.indexOf(token);Field f;
    if(pos>=0)f=new Field(pos,null);else{List<Object> literal=LiteralTestEvidence068.literals(token);if(literal.size()!=1)return null;f=new Field(-1,literal.get(0));}
    fields.put(m.group(2),f);
   }return fields.isEmpty()?null:fields;
  }catch(Exception e){return null;}
 }
 static boolean same(Object a,Object b){if(a instanceof Number&&b instanceof Number)return ((Number)a).doubleValue()==((Number)b).doubleValue();return a!=null&&b!=null&&a.getClass()==b.getClass()&&a.equals(b);}
 static String valueKey(Object a){return a instanceof Number?"number:"+((Number)a).doubleValue():a.getClass().getName()+":"+a;}
 static String replace(String source,Consumer c,String key){
  String[] rows=source.split("(?<=\\n)",-1);if(c.line<1||c.line>rows.length)return null;
  String old="["+c.quote+c.missing+c.quote+"]",next="["+c.quote+key+c.quote+"]";String line=rows[c.line-1];
  if(line.indexOf(old)<0||line.indexOf(old)!=line.lastIndexOf(old))return null;rows[c.line-1]=line.replace(old,next);String result=String.join("",rows);return consumer(result)==null?null:result;
 }
 static CodingWorkflow068.Result hold(String head){return new CodingWorkflow068.Result(head+" "+HOLD,null,null,null,null);}
 static CodingWorkflow068.Result inspect(String goal,List<String> listing,Map<String,String> sources,String project,String regular,String composed)throws Exception{
  List<String> normal=new ArrayList<>();for(String p:sources.keySet())if(!DiagnosisProtocol.testFile(p))normal.add(p);
  if(normal.size()!=2)return null;
  Set<String> paths=new TreeSet<>(listing);DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(sources.keySet()),sources::get,goal);if(rank.skipped>0)return null;
  String path=null,producerPath=null;Consumer selected=null;Map<String,Field> fields=null;
  for(DiagnosisProtocol.Candidate c:rank.candidates){
   if(c.score<5||!normal.contains(c.path))continue;Consumer f=consumer(sources.get(c.path));if(f==null)continue;String q;try{q=HelperComposition066.modulePath(f.module,paths,sources);}catch(Exception e){continue;}
   if(q.equals(c.path)||!normal.contains(q))continue;Map<String,Field> out=producer(sources.get(q),f.name,f.params.size());if(out==null||out.containsKey(f.missing))continue;
   if(path!=null)return null;path=c.path;producerPath=q;selected=f;fields=out;
  }
  if(path==null)return null;final String p=path;final Consumer c=selected;
  String head=ProjectAudit052.label(path)+":"+c.line+" odczytuje pole "+c.missing+" z lokalnego wyniku "+ProjectAudit052.label(producerPath)+", lecz producent nie zwraca takiego pola.";
  String stored=ExampleMemory059.digest(project+"\n"+path);
  if(ExampleMemory059.checked(regular).has(stored)||ExampleMemory059.checked(composed).has(stored)||CodingWorkflow068.companion(path,sources.keySet()).stream().anyMatch(paths::contains))return hold(head);
  List<List<Object>> rows=new ArrayList<>();List<String> names=new ArrayList<>();
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   if(!DiagnosisProtocol.testFile(e.getKey()))continue;
   List<List<Object>> r;try{r=LiteralTestEvidence068.extract(p,sources.get(p),e.getKey(),e.getValue());}catch(Exception err){return hold(head);}
   if(r!=null){rows.addAll(r);names.add(e.getKey());}
   else if(Pattern.compile("\\b"+Pattern.quote(p.substring(0,p.length()-3))+"\\b").matcher(e.getValue()).find())return hold(head);
  }
  if(rows.size()<3||rows.size()>24||rows.stream().anyMatch(r->r.size()!=c.params.size()+1))return hold(head);
  Set<List<String>> args=new HashSet<>();Set<String> expect=new HashSet<>();
  for(List<Object> row:rows){List<String> v=new ArrayList<>();for(int i=0;i<row.size()-1;i++)v.add(valueKey(row.get(i)));args.add(v);expect.add(valueKey(row.get(row.size()-1)));}
  if(args.size()<3||expect.size()<2)return hold(head);
  List<String> matches=new ArrayList<>();for(Map.Entry<String,Field> e:fields.entrySet()){
   int d=TraceNameRepair066.distance(e.getKey(),c.missing);if(d<1||d>2)continue;boolean ok=true;
   for(List<Object> r:rows)if(!same(e.getValue().value(r),r.get(r.size()-1)))ok=false;if(ok)matches.add(e.getKey());
  }
  if(matches.size()!=1)return hold(head);String key=matches.get(0),next=replace(sources.get(path),c,key);if(next==null)return hold(head);
  StringBuilder stamp=new StringBuilder(project).append('\n').append(goal).append('\n').append(ExampleMemory059.digest(regular)).append('\n').append(ExampleMemory059.digest(composed)).append('\n');
  for(String x:listing)stamp.append(x).append('\n');for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())stamp.append(e.getKey()).append('=').append(ExampleMemory059.digest(e.getValue())).append('\n');
  String marker="payload068:"+ExampleMemory059.digest(stamp.toString()+p+"\n"+ExampleMemory059.digest(next));List<String> labels=new ArrayList<>();for(String n:names)labels.add(ProjectAudit052.label(n));
  return new CodingWorkflow068.Result(head+" Istniejące próby "+String.join(", ",labels)+" wskazały jedną nazwę "+key+": przed 0/"+rows.size()+", po "+rows.size()+"/"+rows.size()+". Zmiana dotyczy tylko odbiorcy; producent i wartości wyniku pozostają bez zmian.",p,sources.get(p),next,marker).evidence(rows.size());
 }
}
