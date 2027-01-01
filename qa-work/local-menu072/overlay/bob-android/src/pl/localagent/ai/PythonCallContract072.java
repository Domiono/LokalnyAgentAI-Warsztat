package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
/** Read-only structural binding proof for a strict flat Python project subset.
 * No source execution, routing or save authority. Caller must supply a complete fresh scoped map.
 */
final class PythonCallContract072 {
 static final String ID=PythonCallAudit064.ID;
 static final Pattern FILE=Pattern.compile("(?:src/)?"+ID+"\\.py");
 static final Set<String> RESERVED=new HashSet<>(Arrays.asList("False","None","True","and","as","assert","async","await","break","class","continue","def","del","elif","else","except","finally","for","from","global","if","import","in","is","lambda","nonlocal","not","or","pass","raise","return","try","while","with","yield"));
 static void need(boolean b){if(!b)throw new IllegalArgumentException("unsupported scope or syntax");}
 static boolean name(String s){return s!=null&&s.matches(ID)&&!RESERVED.contains(s)&&!s.startsWith("__");}
 static boolean literal(String s){return s.matches("(?:0|[1-9][0-9]{0,11})(?:\\.[0-9]{1,9})?|True|False|None|'[^'\\\\\\r\\n]*'|\"[^\"\\\\\\r\\n]*\"")&&s.length()<=128;}
 static class Signature {
  String path,fn; int line;
  List<String> params=new ArrayList<>(); Set<String> defaults=new HashSet<>();
 }
 static class Call {
  String path,target,alias,fn,raw; int line,decl; Signature signature;
  List<String> names=new ArrayList<>(),values=new ArrayList<>(),issues=new ArrayList<>();
 }
 static class Report {
  String status="hold",scope;
  List<Call> calls=new ArrayList<>();
  int faults(){int n=0;for(Call c:calls)if(!c.issues.isEmpty())n++;return n;}
 }
 static List<PythonCallAudit064.Row> physical(String source)throws Exception {
  PythonLocalImport064.check(source);need(source.indexOf('\t')<0&&source.length()<=16000);
  List<PythonCallAudit064.Row> out=new ArrayList<>();
  int n=0; for(String row:source.split("\\r?\\n",-1)){n++;if(row.trim().isEmpty()||row.trim().startsWith("#"))continue;out.add(new PythonCallAudit064.Row(n,row));}
  need(!out.isEmpty()&&out.size()<=200);
  return out;
 }
 static Map<String,Signature> signatures(String path,List<PythonCallAudit064.Row> rows)throws Exception {
  Map<String,Signature> defs=new TreeMap<>();
  for(int i=0;i<rows.size();i+=2){
   need(i+1<rows.size());PythonCallAudit064.Row row=rows.get(i),body=rows.get(i+1);
   Matcher def=PythonCallAudit064.DEF.matcher(row.text);need(def.matches()&&name(def.group(1)));
   Signature sig=new Signature();sig.fn=def.group(1);sig.path=path;sig.line=row.line;
   List<String> fields=PythonCallAudit064.split(def.group(2));need(fields!=null);
   for(String field:fields){Matcher f=PythonCallAudit064.PARAM.matcher(field);need(f.matches()&&name(f.group(1))&&!sig.params.contains(f.group(1)));sig.params.add(f.group(1));if(f.group(2)!=null){need(literal(f.group(2)));sig.defaults.add(f.group(1));}else need(sig.defaults.isEmpty());}
   // Restrict body to one plain return; the expression itself is NOT evaluated or validated semantically.
   need(body.text.matches("    return [^;]+")&&!body.text.contains("#"));
   need(defs.put(sig.fn,sig)==null);
  }return defs;
 }
 static void bind(Call c,Signature s){
  Set<String> used=new HashSet<>();int pos=0;boolean keyword=false;
  for(String n:c.names){
   if(n==null){need(!keyword);if(pos>=s.params.size())c.issues.add("too_many_positional");else used.add(s.params.get(pos++));}
   else{keyword=true;if(!s.params.contains(n))c.issues.add("unexpected:"+n);else if(!used.add(n))c.issues.add("duplicate:"+n);}
  }
  for(String p:s.params)if(!used.contains(p)&&!s.defaults.contains(p))c.issues.add("missing:"+p);
 }
 static Report inspect(Map<String,String> sources,String project){
  try{
   need(project!=null&&project.length()>=1&&project.length()<=256&&sources!=null&&sources.size()>=2&&sources.size()<=24);
   Map<String,List<PythonCallAudit064.Row>> rows=new TreeMap<>();Map<String,Map<String,Signature>> providers=new TreeMap<>();
   Boolean src=null;int total=0;
   for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
    String p=e.getKey(),s=e.getValue();need(FILE.matcher(p).matches()&&s!=null&&name(p.substring(p.lastIndexOf('/')+1,p.length()-3)));
    boolean root=p.startsWith("src/");need(src==null||src==root);src=root;total+=s.getBytes(StandardCharsets.UTF_8).length;need(total<=128000);
    List<PythonCallAudit064.Row> lines=physical(s);rows.put(p,lines);
    if(lines.get(0).text.startsWith("def "))providers.put(p,signatures(p,lines));
   }
   Report result=new Report();result.scope=JavaImportGroup069.stamp(project,sources);
   for(Map.Entry<String,List<PythonCallAudit064.Row>> entry:rows.entrySet()){
    String path=entry.getKey();if(providers.containsKey(path))continue;
    Map<String,Signature> imports=new HashMap<>();Set<String> locals=new HashSet<>();boolean calls=false;int count=0;
    List<PythonCallAudit064.Row> physical=entry.getValue();
    for(int ri=0;ri<physical.size();ri++){
     PythonCallAudit064.Row row=physical.get(ri);
     Matcher imp=HelperComposition066.IMP.matcher(row.text);
     if(imp.matches()){
      need(!calls&&name(imp.group(1))&&name(imp.group(2)));String alias=imp.group(3)==null?imp.group(2):imp.group(3);need(name(alias));
      String target=HelperComposition066.modulePath(imp.group(1),sources.keySet(),sources);
      Map<String,Signature> p=providers.get(target);need(p!=null&&p.containsKey(imp.group(2))&&imports.put(alias,p.get(imp.group(2)))==null);continue;
     }
     calls=true;Set<String> params=Collections.emptySet();String expression=row.text;
     if(row.text.startsWith("def ")){
      need(ri+1<physical.size());PythonCallAudit064.Row body=physical.get(++ri);
      Map<String,Signature> wrappers=signatures(path,Arrays.asList(row,body));need(wrappers.size()==1);
      Signature wrapper=wrappers.values().iterator().next();need(!imports.containsKey(wrapper.fn)&&locals.add(wrapper.fn));
      params=new HashSet<>(wrapper.params);need(Collections.disjoint(params,imports.keySet()));row=body;expression=body.text.substring("    return ".length());
     }
     Matcher m=PythonCallAudit064.CALL.matcher(expression);need(m.matches()&&name(m.group(3))&&imports.containsKey(m.group(3)));
     if(m.group(1)!=null){need(expression.equals(row.text)&&name(m.group(1))&&!imports.containsKey(m.group(1))&&locals.add(m.group(1)));}
     Signature sig=imports.get(m.group(3));Call c=new Call();c.path=path;c.target=sig.path;c.fn=sig.fn;c.decl=sig.line;c.alias=m.group(3);c.line=row.line;c.raw=row.text;c.signature=sig;
     List<String> args=PythonCallAudit064.split(m.group(4));need(args!=null);Set<String> keys=new HashSet<>();
     for(String arg:args){Matcher k=PythonCallAudit064.KEY.matcher(arg);if(k.matches()){need(name(k.group(1))&&keys.add(k.group(1))&&(literal(k.group(2))||params.contains(k.group(2))));c.names.add(k.group(1));c.values.add(k.group(2));}else{need(literal(arg)||params.contains(arg));c.names.add(null);c.values.add(arg);}}
     bind(c,sig);result.calls.add(c);need(++count<=8&&result.calls.size()<=64);
    }
    need(count>0);
   }
   need(result.calls.size()>0);result.status="structural_only";return result;
  }catch(Exception e){return new Report();}
 }
 static class Review{String status="hold",before,after;int faultsBefore,faultsAfter;}
 // Caller supplies the candidate source map. Only keyword names on previously faulty calls may differ.
 static Review review(Map<String,String> current,Map<String,String> candidate,String project,String expectedScope,boolean explicitReview){
  try{
   need(explicitReview);Report a=inspect(current,project),b=inspect(candidate,project);
   need(a.status.equals("structural_only")&&b.status.equals("structural_only")&&a.scope.equals(expectedScope)&&a.faults()>0&&b.faults()==0&&a.calls.size()==b.calls.size()&&current.keySet().equals(candidate.keySet()));
   Map<String,String[]> reconstructed=new TreeMap<>();
   for(int i=0;i<a.calls.size();i++){
    Call x=a.calls.get(i),y=b.calls.get(i);need(x.path.equals(y.path)&&x.target.equals(y.target)&&x.fn.equals(y.fn)&&x.alias.equals(y.alias)&&x.line==y.line&&x.decl==y.decl&&x.values.equals(y.values)&&x.names.size()==y.names.size());
    if(x.raw.equals(y.raw))continue;need(!x.issues.isEmpty());boolean changed=false;
    for(int j=0;j<x.names.size();j++)if(!Objects.equals(x.names.get(j),y.names.get(j))){need(x.names.get(j)!=null&&y.names.get(j)!=null);changed=true;}
    need(changed);String[] lines=reconstructed.computeIfAbsent(x.path,p->current.get(p).split("(?<=\\n)",-1));String old=lines[x.line-1];need(old.startsWith(x.raw));lines[x.line-1]=y.raw+old.substring(x.raw.length());
   }
   need(!reconstructed.isEmpty());for(String p:current.keySet()){String[] lines=reconstructed.get(p);need((lines==null?current.get(p):String.join("",lines)).equals(candidate.get(p)));}
   Review r=new Review();r.before=a.scope;r.after=b.scope;r.faultsBefore=a.faults();r.faultsAfter=b.faults();r.status="review_only";return r;
  }catch(Exception e){return new Review();}
 }
 // Multiple candidate alternatives must be independently checked; never choose between two structural successes.
 static Review reviewUnique(Map<String,String> current,List<Map<String,String>> alternatives,String project,String expectedScope,boolean explicitReview){
  if(alternatives==null||alternatives.size()<1||alternatives.size()>3)return new Review();
  Review unique=null;
  for(Map<String,String> candidate:alternatives){Review r=review(current,candidate,project,expectedScope,explicitReview);if(!r.status.equals("review_only"))continue;if(unique!=null)return new Review();unique=r;}
  return unique==null?new Review():unique;
 }
}
