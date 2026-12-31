package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.*;
import org.json.*;

final class TraceAttributeRepair067{
 static final String LABEL="Napraw błąd metody z wklejonego tracebacku (raport nie jest zapisywany)",BAD="Nie potwierdziłem jednej lokalnej poprawki AttributeError. Potrzebuję zgodnego wywołania self i jednoznacznej własnej metody klasy bez dziedziczenia. Niczego nie zmieniłem.",STALE="Klasa, plik lub zakres projektu zmieniły się podczas kontroli metody. Wklej aktualny traceback.",BUSY=TraceNameRepair066.BUSY,ID=HelperComposition066.ID;
 static final Pattern ERROR=Pattern.compile("AttributeError: '("+ID+")' object has no attribute '("+ID+")'(?:\\. Did you mean:? '"+ID+"'\\?)?");
 static final Set<String> HOOKS=new HashSet<>(Arrays.asList("__getattr__","__getattribute__","__setattr__","__new__","__init_subclass__","__class__"));
 static String request(String text){
  if(text==null||text.length()>8000)return null;String[] rows=text.replace("\r\n","\n").split("\n",-1);
  if(rows.length>1&&rows[1].equals(DivisionTrace059.PY)&&Arrays.asList("napraw ten blad","popraw ten blad","pomoz mi naprawic ten blad","napraw blad z raportu").contains(NaturalChat.fold(rows[0]).replaceAll("[ .!?:]+$",""))&&ERROR.matcher(text.trim().substring(text.trim().lastIndexOf('\n')+1)).matches())return String.join("\n",Arrays.asList(rows).subList(1,rows.length));
  return null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static boolean literal(String s){return s.matches("[0-9]{1,12}(?:\\.[0-9]{1,9})?|True|False|None|'[^'\\\\\\r\\n]*'|\"[^\"\\\\\\r\\n]*\"");}
 static boolean value(String s){return literal(s)||s.matches(ID);}
 static class Sig{List<String> params=new ArrayList<>();Set<String> optional=new HashSet<>();}
 static Sig signature(String raw)throws Exception{
  List<String> fields=PythonCallAudit064.split(raw);need(fields!=null&&!fields.isEmpty()&&fields.get(0).equals("self"));Sig s=new Sig();
  for(String x:fields.subList(1,fields.size())){Matcher p=PythonCallAudit064.PARAM.matcher(x);need(p.matches()&&!s.params.contains(p.group(1))&&!p.group(1).equals("self"));if(p.group(2)!=null){need(literal(p.group(2)));s.optional.add(p.group(1));}else need(s.optional.isEmpty());s.params.add(p.group(1));}return s;
 }
 static boolean binds(Sig sig,List<String> args){
  Set<String> used=new HashSet<>();int pos=0;boolean keyword=false;
  for(String x:args){Matcher k=PythonCallAudit064.KEY.matcher(x);if(k.matches()){keyword=true;String n=k.group(1);if(!value(k.group(2))||!sig.params.contains(n)||!used.add(n))return false;}else{if(keyword||!value(x)||pos>=sig.params.size())return false;used.add(sig.params.get(pos++));}}
  for(String p:sig.params)if(!sig.optional.contains(p)&&!used.contains(p))return false;return true;
 }
 static class Edit{String next,name;Edit(String n,String r){next=n;name=r;}}
 static String indent(String s){Matcher m=Pattern.compile("^[ \\t]*").matcher(s);m.find();return m.group();}
 static Edit inspect(String source,int line,String klass,String fn,String missing,String fragment)throws Exception{
  PythonLocalImport064.check(source);String[] raw=source.split("(?<=\\n)",-1), rows=source.split("\\r?\\n",-1);
  need(line>=1&&line<=rows.length&&rows[line-1].trim().equals(fragment)&&rows[line-1].matches("[\\x00-\\x7F]*")&&missing.length()>=4&&!missing.startsWith("_"));
  int start=-1,end=rows.length;Pattern cl=Pattern.compile("class\\s+"+Pattern.quote(klass)+"\\s*:\\s*(?:#.*)?");
  for(int i=0;i<rows.length;i++)if(cl.matcher(rows[i]).matches()){need(start<0);start=i;int p=i-1;while(p>=0&&(rows[p].trim().isEmpty()||rows[p].trim().startsWith("#")))p--;need(p<0||!rows[p].startsWith("@"));}
  need(start>=0&&line-1>start);
  for(int i=start+1;i<rows.length;i++)if(!rows[i].trim().isEmpty()&&!rows[i].trim().startsWith("#")&&indent(rows[i]).isEmpty()){end=i;break;}
  need(line-1<end);
  String methodIndent=null,bodyIndent=null,current=null,callerIndent=null;
  Map<String,Sig> methods=new HashMap<>();List<String> stores=new ArrayList<>();
  Pattern method=Pattern.compile("([ \\t]+)def\\s+("+ID+")\\s*\\(([^()]*)\\)\\s*:\\s*(?:#.*)?");
  Pattern dynamic=Pattern.compile("\\b(?:global|nonlocal)\\b|\\b(?:setattr|delattr|getattr|exec|eval|globals|locals|type|__setattr__|__delattr__|__getattribute__)\\s*\\(|\\b(?:__dict__|__class__)\\b|\\bself\\s*=(?!=)");
  for(int i=start+1;i<end;i++){
   String l=rows[i];if(l.trim().isEmpty()||l.trim().startsWith("#"))continue;String ind=indent(l);Matcher m=method.matcher(l);
   if(methodIndent==null){need(m.matches());methodIndent=m.group(1);}
   if(ind.equals(methodIndent)){
    need(m.matches()&&!HOOKS.contains(m.group(2))&&!missing.equals(m.group(2))&&!methods.containsKey(m.group(2)));current=m.group(2);methods.put(current,signature(m.group(3)));bodyIndent=null;
   }else{
    need(current!=null&&ind.startsWith(methodIndent)&&ind.length()>methodIndent.length()&&!l.trim().startsWith("def ")&&!l.trim().startsWith("class ")&&!dynamic.matcher(l).find());
    if(bodyIndent==null)bodyIndent=ind;
    if(i==line-1){need(current.equals(fn)&&ind.equals(bodyIndent));callerIndent=ind;}
    Matcher store=Pattern.compile("\\bself\\.("+ID+")\\s*(?:=(?!=)|\\+=|-=|\\*=|/=)").matcher(l);while(store.find())stores.add(store.group(1));
   }
  }
  need(callerIndent!=null&&methods.containsKey(fn));for(String n:stores)need(!n.equals(missing)&&!methods.containsKey(n));
  Matcher call=Pattern.compile("(?:(?:"+ID+")\\s*=\\s*|return\\s+)?self\\.("+ID+")\\s*\\((.*)\\)").matcher(fragment);
  need(call.matches()&&call.group(1).equals(missing));List<String> args=PythonCallAudit064.split(call.group(2));need(args!=null);
  List<String> options=new ArrayList<>();for(Map.Entry<String,Sig> e:methods.entrySet()){String n=e.getKey();int d=TraceNameRepair066.distance(n,missing);if(!n.equals(fn)&&!n.startsWith("_")&&d>=1&&d<=2&&binds(e.getValue(),args))options.add(n);}
  need(options.size()==1);String next=options.get(0);int off=callerIndent.length()+call.start(1);need(rows[line-1].substring(off,off+missing.length()).equals(missing));raw[line-1]=raw[line-1].substring(0,off)+next+raw[line-1].substring(off+missing.length());String changed=String.join("",raw);PythonLocalImport064.check(changed);return new Edit(changed,next);
 }
 static class Result{String answer,path,next,source,marker;Result(String a,String p,String n,String s,String m){answer=a;path=p;next=n;source=s;marker=m;}}
 static Result scan(String trace,String stored,List<String> files,String project,ProjectAudit052.Reader reader)throws Exception{
  String path,klass,fn,missing,fragment;int line;String inventory=ExampleMemory059.digest(String.join("\n",files));JSONObject stamp;byte[] b;
  if(stored!=null){
   stamp=new JSONObject(stored);if(!project.equals(stamp.getString("project"))||!inventory.equals(stamp.getString("inventory")))throw new IOException(STALE);
   path=stamp.getString("path");klass=stamp.getString("class");fn=stamp.getString("function");missing=stamp.getString("missing");line=stamp.getInt("line");if(!files.contains(path))throw new IOException(STALE);
   b=ProjectAudit052.read(reader,path);if(!ExampleMemory059.digest(TraceAudit052.text(b)).equals(stamp.getString("sha")))throw new IOException(STALE);String[] rows=TraceAudit052.text(b).split("\\r?\\n",-1);if(line<1||line>rows.length)throw new IOException(STALE);fragment=rows[line-1].trim();
  }else{
   PastedTrace065.inspect(trace,files,reader);String[] rows=trace.split("\\n");Matcher err=ERROR.matcher(rows[rows.length-1]);need(err.matches());klass=err.group(1);missing=err.group(2);
   int pos=-1;for(int i=1;i<rows.length-1;i++)if(TraceReference059.FRAME.matcher(rows[i]).matches())pos=i;
   need(pos>0&&pos+1<rows.length-1);Matcher f=Pattern.compile("  File \"[^\"\\r\\n]{1,400}\\.py\", line [1-9][0-9]{0,6}, in ("+ID+")").matcher(rows[pos]);need(f.matches());fn=f.group(1);fragment=rows[pos+1].trim();
   List<TraceAudit052.Location> hits=TraceAudit052.locations(rows[pos],files);need(hits.size()==1&&FunctionProbe059.safe(hits.get(0).path));path=hits.get(0).path;line=hits.get(0).line;b=ProjectAudit052.read(reader,path);
   stamp=new JSONObject().put("project",project).put("inventory",inventory).put("path",path).put("line",line).put("class",klass).put("function",fn).put("missing",missing).put("sha",ExampleMemory059.digest(TraceAudit052.text(b)));
  }
  String source=TraceAudit052.text(b);Edit edit=inspect(source,line,klass,fn,missing,fragment);need(Arrays.equals(b,ProjectAudit052.read(reader,path)));
  return new Result("AttributeError: zgodny ostatni wiersz "+ProjectAudit052.label(path)+":"+line+". Klasa "+klass+" nie ma własnej metody "+missing+"; jedyna podobna metoda tej samej klasy o zgodnych argumentach to "+edit.name+". Przygotowałem zmianę jednego wywołania self. Kontrola statyczna, nie test wykonania. Zatwierdź zapis.",path,edit.next,source,stamp.toString());
 }
}
