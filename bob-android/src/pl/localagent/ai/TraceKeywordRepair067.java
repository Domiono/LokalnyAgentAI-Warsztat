package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.*;
import org.json.*;

final class TraceKeywordRepair067{
 static final String LABEL="Napraw błąd argumentu z wklejonego tracebacku (raport nie jest zapisywany)",BAD="Nie potwierdziłem jednej bezpiecznej poprawki argumentu TypeError. Potrzebuję zgodnego prostego wywołania i jawnej, jednoznacznej lokalnej sygnatury funkcji. Niczego nie zmieniłem.",STALE="Wywołanie, lokalna sygnatura lub zakres projektu zmieniły się podczas kontroli. Wklej aktualny traceback.",BUSY=TraceNameRepair066.BUSY,ID=HelperComposition066.ID;
 static final Pattern ERROR=Pattern.compile("TypeError: ("+ID+")\\(\\) got an unexpected keyword argument '("+ID+")'(?:\\. Did you mean:? '"+ID+"'\\?)?");
 static String request(String text){
  if(text==null||text.length()>8000)return null;String[] rows=text.replace("\r\n","\n").split("\n",-1);
  if(rows.length>1&&rows[1].equals(DivisionTrace059.PY)&&Arrays.asList("napraw ten blad","popraw ten blad","pomoz mi naprawic ten blad","napraw blad z raportu").contains(NaturalChat.fold(rows[0]).replaceAll("[ .!?:]+$",""))&&ERROR.matcher(text.trim().substring(text.trim().lastIndexOf('\n')+1)).matches())return String.join("\n",Arrays.asList(rows).subList(1,rows.length));
  return null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static boolean literal(String s){return s.matches("[0-9]{1,12}(?:\\.[0-9]{1,9})?|True|False|None|'[^'\\\\\\r\\n]*'|\"[^\"\\\\\\r\\n]*\"");}
 static boolean value(String s){return literal(s)||s.matches(ID);}
 static class Edit{String next,name,module;Edit(String n,String r,String m){next=n;name=r;module=m;}}
 static Edit inspect(String path,int line,String fn,String missing,String fragment,Set<String> paths,Map<String,String> sources)throws Exception{
  String source=sources.get(path);need(source!=null);PythonLocalImport064.check(source);String[] rows=source.split("(?<=\\n)",-1), plain=source.split("\\r?\\n",-1);need(line>=1&&line<=plain.length&&plain[line-1].trim().equals(fragment)&&plain[line-1].matches("[\\x00-\\x7F]*")&&!plain[line-1].startsWith(" ")&&!plain[line-1].startsWith("\t")&&missing.length()>=4);
  Matcher call=PythonCallAudit064.CALL.matcher(fragment);need(call.matches());String alias=call.group(3),module=null;int imports=0;
  List<String> supplied=PythonCallAudit064.split(call.group(4));need(supplied!=null);
  for(PythonCallAudit064.Row r:PythonCallAudit064.logical(source)){
   if(r.line>=line)break;
   Matcher imp=HelperComposition066.IMP.matcher(r.text),ass=Pattern.compile("("+ID+")\\s*=\\s*(.+)").matcher(r.text);
   if(imp.matches()){need((imp.group(3)==null?imp.group(2):imp.group(3)).equals(alias)&&imp.group(2).equals(fn));module=imp.group(1);imports++;}
   else{need(ass.matches()&&!ass.group(1).equals(alias)&&value(ass.group(2)));}
  }
  need(imports==1);module=HelperComposition066.modulePath(module,paths,sources);need(path.startsWith("src/")==module.startsWith("src/")&&!path.replaceFirst("^src/","").contains("/"));
  String def=sources.get(module);PythonLocalImport064.check(def);
  List<String> params=null;Set<String> optional=null;int defs=0;
  for(PythonCallAudit064.Row row:PythonCallAudit064.logical(def)){
   Matcher d=PythonCallAudit064.DEF.matcher(row.text),ass=Pattern.compile("("+ID+")\\s*=\\s*(.+)").matcher(row.text);
   if(d.matches()){
    List<String> fields=PythonCallAudit064.split(d.group(2));need(fields!=null);List<String> names=new ArrayList<>();Set<String> defaults=new HashSet<>();
    for(String x:fields){Matcher f=PythonCallAudit064.PARAM.matcher(x);need(f.matches()&&!names.contains(f.group(1))&&!f.group(1).matches("True|False|None"));if(f.group(2)!=null){need(literal(f.group(2)));defaults.add(f.group(1));}else need(defaults.isEmpty());names.add(f.group(1));}
    if(d.group(1).equals(fn)){params=names;optional=defaults;defs++;}
   }else need(ass.matches()&&!ass.group(1).equals(fn)&&literal(ass.group(2)));
  }
  need(defs==1&&params!=null);
  Set<String> used=new HashSet<>();List<String> bad=new ArrayList<>();int pos=0;boolean keyword=false;
  for(String arg:supplied){Matcher k=PythonCallAudit064.KEY.matcher(arg);if(k.matches()){keyword=true;String n=k.group(1);need(value(k.group(2))&&!used.contains(n));if(params.contains(n))used.add(n);else bad.add(n);}
   else{need(!keyword&&value(arg)&&pos<params.size());used.add(params.get(pos++));}}
  need(bad.size()==1&&bad.get(0).equals(missing));
  List<String> options=new ArrayList<>();
  for(String p:params)if(!used.contains(p)){int d=TraceNameRepair066.distance(missing,p);if(d<1||d>2)continue;boolean all=true;for(String q:params)if(!optional.contains(q)&&!used.contains(q)&&!p.equals(q))all=false;if(all)options.add(p);}
  need(options.size()==1);String next=options.get(0);
  Matcher at=Pattern.compile("\\b"+Pattern.quote(missing)+"(?=\\s*=)").matcher(plain[line-1]);need(at.find());int start=at.start();need(!at.find());rows[line-1]=rows[line-1].substring(0,start)+next+rows[line-1].substring(start+missing.length());String changed=String.join("",rows);PythonLocalImport064.check(changed);return new Edit(changed,next,module);
 }
 static class Result{String answer,path,next,source,marker;Result(String a,String p,String n,String s,String m){answer=a;path=p;next=n;source=s;marker=m;}}
 static Result scan(String trace,String stored,Set<String> paths,Map<String,String> sources,String project)throws Exception{
  StringBuilder marks=new StringBuilder();for(String p:paths)marks.append(p).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(ExampleMemory059.digest(e.getValue())).append('\n');
  String fingerprint=ExampleMemory059.digest(marks.toString()),path,fn,missing,fragment;int line;JSONObject stamp;
  if(stored!=null){
   stamp=new JSONObject(stored);if(!project.equals(stamp.getString("project"))||!fingerprint.equals(stamp.getString("files")))throw new IOException(STALE);
   path=stamp.getString("path");fn=stamp.getString("function");missing=stamp.getString("missing");line=stamp.getInt("line");String[] rows=sources.get(path).split("\\r?\\n",-1);if(line<1||line>rows.length)throw new IOException(STALE);fragment=rows[line-1].trim();
  }else{
   PastedTrace065.inspect(trace,new ArrayList<>(paths),p->{String s=sources.get(p);return s==null?null:s.getBytes(java.nio.charset.StandardCharsets.UTF_8);});
   String[] rows=trace.split("\\n");Matcher err=ERROR.matcher(rows[rows.length-1]);need(err.matches());fn=err.group(1);missing=err.group(2);
   int pos=-1;for(int i=1;i<rows.length-1;i++)if(TraceReference059.FRAME.matcher(rows[i]).matches())pos=i;
   need(pos>0&&pos+1<rows.length-1&&rows[pos].endsWith("in <module>"));fragment=rows[pos+1].trim();
   List<TraceAudit052.Location> hits=TraceAudit052.locations(rows[pos],new ArrayList<>(paths));need(hits.size()==1&&FunctionProbe059.safe(hits.get(0).path));path=hits.get(0).path;line=hits.get(0).line;
   stamp=new JSONObject().put("project",project).put("files",fingerprint).put("path",path).put("line",line).put("function",fn).put("missing",missing);
  }
  Edit e=inspect(path,line,fn,missing,fragment,paths,sources);
  return new Result("TypeError: zgodny ostatni wiersz "+ProjectAudit052.label(path)+":"+line+". W lokalnej definicji "+ProjectAudit052.label(e.module)+" funkcja "+fn+" nie ma argumentu "+missing+"; jedyny pasujący nieużyty parametr to "+e.name+". Przygotowałem zmianę jednego argumentu; pozostałe argumenty pasują. Kontrola statyczna, nie test wykonania. Zatwierdź zapis.",path,e.next,sources.get(path),stamp.toString());
 }
}
