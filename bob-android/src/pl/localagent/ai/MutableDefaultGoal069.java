package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;
/** Exact bounded list/dict mutation and literal sequential Python assertions. No source execution. */
final class MutableDefaultGoal069{
 static final String HOLD="Nie potwierdziłem jednej bezpiecznej naprawy współdzielonego stanu funkcji Python na podstawie lokalnych prób. Niczego nie zmieniłem.",STALE="Funkcja, próby stanowe lub zakres projektu Python zmieniły się podczas kontroli. Ponów diagnozę.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,47}";
 static final Pattern HEADER=Pattern.compile("def ("+ID+")\\(([^()]{3,160})\\):[ \\t]*(\\r?\\n)?"),PARAM=Pattern.compile("("+ID+")[ \\t]*=[ \\t]*(\\[\\]|\\{\\}|None)");
 static boolean has(String s,String p){return Pattern.compile(p).matcher(s).find();}
 static boolean request(String text){if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;String t=NaturalChat.fold(text);return has(t,"\\b(?:python|funkcj\\w*|list\\w*|slownik\\w*|wpis\\w*)\\b")&&has(t,"\\b(?:poprzedni\\w*|ponown\\w*|kolejn\\w*|pamieta\\w*|narast\\w*|reset\\w*|wspoldziel\\w*|domysln\\w*|miesza\\w*|stary\\w*)\\b")&&has(t,"\\b(?:blad\\w*|zle|nie|miesza\\w*|narast\\w*|pamieta\\w*|zostaj\\w*|dopisu\\w*)\\b")&&!has(t,"\\b(?:a potem|nastepnie|rownoczesnie|oraz)\\b");}
 static IOException bad(){return new IOException(HOLD);}
 static boolean testPath(String p){return p.endsWith(".py")&&DiagnosisProtocol.testFile(p);}
 static boolean nameOk(String n){return n!=null&&n.matches(ID)&&!Arrays.asList("None","True","False","assert","return","import","def","class","lambda","async","await","with","for","if","else","elif","while","try","except","finally","raise","pass","break","continue","global","nonlocal","del","yield","and","or","not","is","in","as","from").contains(n);}
 static class Line{int i;String s;Line(int n,String x){i=n;s=x;}}
 static String[] rawLines(String body){return body.split("(?<=\\n)",-1);}
 static List<Line> lines(String body){List<Line> out=new ArrayList<>();String[] all=rawLines(body);for(int i=0;i<all.length;i++)if(!all[i].trim().isEmpty()&&!all[i].trim().startsWith("#"))out.add(new Line(i,all[i]));return out;}
 static class Fn{String name,col,kind,indent,empty;List<String> args;boolean fixed;int header,mutation;}
 static Fn parseFunction(String body)throws Exception{
  if(body.length()>12000||body.contains("-----BEGIN ")||body.indexOf(0)>=0)return null;List<Line> ls=lines(body);if(ls.size()!=3&&ls.size()!=5)return null;Matcher h=HEADER.matcher(ls.get(0).s);if(!h.matches())return null;
  String[] seg=h.group(2).split(",",-1);if(seg.length!=2&&seg.length!=3)return null;Matcher p=PARAM.matcher(seg[seg.length-1].trim());if(!p.matches())return null;Fn f=new Fn();f.name=h.group(1);f.col=p.group(1);f.fixed=p.group(2).equals("None");f.args=new ArrayList<>();Set<String> seen=new HashSet<>(Arrays.asList(f.name,f.col));if(seen.size()!=2)return null;for(int i=0;i<seg.length-1;i++){String v=seg[i].trim();if(!v.matches(ID)||!seen.add(v))return null;f.args.add(v);}if(f.fixed!=(ls.size()==5))return null;
  String mutation=ls.get(ls.size()-2).s,ret=ls.get(ls.size()-1).s;Matcher ind=Pattern.compile("^ {2,8}").matcher(mutation);if(!ind.find())return null;f.indent=ind.group();f.kind=f.args.size()==1?"list":"dict";f.empty=f.kind.equals("list")?"[]":"{}";
  String pat=f.kind.equals("list")?Pattern.quote(f.indent+f.col+".append("+f.args.get(0)+")"):Pattern.quote(f.indent+f.col+"["+f.args.get(0)+"]")+"[ \\t]*=[ \\t]*"+Pattern.quote(f.args.get(1));
  if(!mutation.matches(pat+"[ \\t]*(?:\\r?\\n)?")||!ret.matches(Pattern.quote(f.indent+"return "+f.col)+"[ \\t]*(?:\\r?\\n)?"))return null;
  if(!f.fixed&&!p.group(2).equals(f.empty))return null;
  if(f.fixed&&(!ls.get(1).s.matches(Pattern.quote(f.indent+"if "+f.col+" is None:")+"[ \\t]*(?:\\r?\\n)?")||!ls.get(2).s.matches(Pattern.quote(f.indent+"    "+f.col+" = "+f.empty)+"[ \\t]*(?:\\r?\\n)?")))return null;
  // Keywords cannot be Python identifier bindings; use existing Python lexer guard.
  for(String n:seen)if(FunctionProbe059.RESERVED.contains(n)||Arrays.asList("None","True","False","assert","return","import","def","class","lambda","async","await","with","for","if","else","elif","while","try","except","finally","raise","pass","break","continue","global","nonlocal","del","yield","and","or","not","is","in","as","from").contains(n))return null;
  f.header=ls.get(0).i;f.mutation=ls.get(ls.size()-2).i;return f;
 }
 static String candidate(String body,Fn f)throws Exception{String[] ls=rawLines(body);String header=ls[f.header];int i=header.lastIndexOf(f.empty);if(i<0)throw bad();ls[f.header]=header.substring(0,i)+"None"+header.substring(i+f.empty.length());String newline=ls[f.mutation].endsWith("\r\n")?"\r\n":"\n";
  ls[f.mutation]=f.indent+"if "+f.col+" is None:"+newline+f.indent+"    "+f.col+" = "+f.empty+newline+ls[f.mutation];String next=String.join("",ls);Fn check=parseFunction(next);if(check==null||!check.fixed||!f.name.equals(check.name)||!f.col.equals(check.col)||!f.args.equals(check.args)||!f.kind.equals(check.kind))throw bad();return next;}
 static Object scalar(StaticCheck051.Json j)throws Exception{j.ws();if(j.i>=j.s.length())throw bad();if(j.s.charAt(j.i)=='"'){String s=j.string();if(s.length()>80||s.indexOf(0)>=0)throw bad();return s;}
  int a=j.i;j.number();String n=j.s.substring(a,j.i);if(!n.matches("-?(?:0|[1-9][0-9]{0,7})"))throw bad();return Integer.valueOf(n);}
 static Object literal(String raw,String kind)throws Exception{
  if(raw.length()>1000||raw.contains("\\"))throw bad();StaticCheck051.Json j=new StaticCheck051.Json(raw);j.ws();Object v;
  if(kind==null)v=scalar(j);
  else if(kind.equals("list")){List<Object> out=new ArrayList<>();j.require('[');j.ws();if(!j.take(']'))while(true){out.add(scalar(j));if(out.size()>16)throw bad();j.ws();if(j.take(']'))break;j.require(',');}v=out;}
  else{Map<String,Object> out=new LinkedHashMap<>();j.require('{');j.ws();if(!j.take('}'))while(true){Object key=scalar(j);if(!(key instanceof String)||out.containsKey(key))throw bad();j.ws();j.require(':');out.put((String)key,scalar(j));if(out.size()>16)throw bad();j.ws();if(j.take('}'))break;j.require(',');}v=out;}
  j.ws();if(j.i!=raw.length())throw bad();return v;
 }
 static List<String> split(String s,String sep)throws Exception{
  List<String> out=new ArrayList<>();ArrayDeque<Character> stack=new ArrayDeque<>();boolean quote=false,escape=false;int at=0;
  for(int i=0;i<s.length();i++){char c=s.charAt(i);if(quote){if(escape)escape=false;else if(c=='\\')escape=true;else if(c=='"')quote=false;continue;}if(c=='"'){quote=true;continue;}if("{[(".indexOf(c)>=0){stack.push(c);continue;}if("}])".indexOf(c)>=0){char want=c=='}'?'{':c==']'?'[':'(';if(stack.isEmpty()||stack.pop()!=want)throw bad();continue;}
   if(stack.isEmpty()&&s.startsWith(sep,i)){out.add(s.substring(at,i).trim());i+=sep.length()-1;at=i+1;}
  }if(quote||escape||!stack.isEmpty())throw bad();out.add(s.substring(at).trim());return out;
 }
 static class Row{String kind,name;List<Object> values;Object value;Row(String k,String n,List<Object> a,Object v){kind=k;name=n;values=a;value=v;}}
 static List<List<Row>> testRows(String body,String module,Fn f)throws Exception{
  List<Line> ls=lines(body);if(ls.isEmpty())return null;Pattern target=Pattern.compile("^from "+Pattern.quote(module)+" import (.*)$");int relevant=0;
  for(Line l:ls){Matcher m=target.matcher(l.s.trim());if(m.matches()&&(has(m.group(1),"\\b"+Pattern.quote(f.name)+"\\b")||m.group(1).contains("*")))relevant++;}
  if(relevant==0)return null;if(relevant!=1)throw bad();Matcher imp=Pattern.compile("from "+Pattern.quote(module)+" import "+Pattern.quote(f.name)+"(?:[ \\t]+as[ \\t]+("+ID+"))?[ \\t]*").matcher(ls.get(0).s.trim());if(!ls.get(0).s.startsWith("from ")||!imp.matches())throw bad();String alias=imp.group(1)==null?f.name:imp.group(1);if(!nameOk(alias))throw bad();List<List<Row>> out=new ArrayList<>();List<Row> rows=null;Set<String> vars=new HashSet<>(),testNames=new HashSet<>();String indent=null;
  for(int i=1;i<ls.size();i++){String raw=ls.get(i).s.replaceFirst("\\r?\\n$","");Matcher head=Pattern.compile("def (test_"+ID+")\\(\\):[ \\t]*").matcher(raw);if(head.matches()){
    if(head.group(1).equals(alias)||!testNames.add(head.group(1)))throw bad();if(rows!=null){if(rows.isEmpty())throw bad();out.add(rows);}rows=new ArrayList<>();vars=new HashSet<>();indent=null;continue;
   }
   if(rows==null)throw bad();Matcher in=Pattern.compile("^ {2,8}").matcher(raw);if(!in.find())throw bad();if(indent==null)indent=in.group();if(!indent.equals(in.group()))throw bad();String st=raw.substring(indent.length()).trim();
   Matcher assign=Pattern.compile("("+ID+")[ \\t]*=[ \\t]*(.+)").matcher(st);
   if(assign.matches()&&!st.startsWith("assert ")){String name=assign.group(1);if(!nameOk(name)||name.equals(alias)||!vars.add(name))throw bad();rows.add(new Row("assign",name,null,literal(assign.group(2),f.kind)));continue;}
   if(!st.startsWith("assert "))throw bad();List<String> eq=split(st.substring(7),"==");if(eq.size()!=2)throw bad();Object expected=literal(eq.get(1),f.kind);String left=eq.get(0);
   if(vars.contains(left)){rows.add(new Row("assert_collection",left,null,expected));continue;}
   Matcher call=Pattern.compile(Pattern.quote(alias)+"\\((.*)\\)").matcher(left);if(!call.matches())throw bad();List<String> args=split(call.group(1),",");if(args.size()!=f.args.size()&&args.size()!=f.args.size()+1)throw bad();List<Object> values=new ArrayList<>();for(int k=0;k<f.args.size();k++)values.add(literal(args.get(k),null));if(f.kind.equals("dict")&&!(values.get(0) instanceof String))throw bad();
   if(args.size()==f.args.size())rows.add(new Row("default",null,values,expected));else{String name=args.get(args.size()-1);if(!vars.contains(name))throw bad();rows.add(new Row("explicit",name,values,expected));}
   if(rows.size()>30)throw bad();
  }if(rows==null||rows.isEmpty())throw bad();out.add(rows);if(out.stream().mapToInt(List::size).sum()>60)throw bad();return out;
 }
 static Object empty(Fn f){return f.kind.equals("list")?new ArrayList<>():new LinkedHashMap<>();}
 @SuppressWarnings("unchecked") static Object cloneCollection(Object a){return a instanceof List?new ArrayList<>((List<Object>)a):new LinkedHashMap<>((Map<String,Object>)a);}
 static class Score{int ok,total;boolean proof,otherFailed;}
 @SuppressWarnings("unchecked") static Score score(Fn f,List<List<Row>> tests,boolean fixed)throws Exception{
  Score result=new Score();Object shared=empty(f);Set<List<Object>> defaultValues=new HashSet<>();boolean multi=false,explicitVerified=false;
  for(List<Row> rows:tests){Map<String,Object> vars=new HashMap<>();Set<String> explicit=new HashSet<>();int calls=0;
   for(Row row:rows){if(row.kind.equals("assign")){vars.put(row.name,cloneCollection(row.value));continue;}boolean ok;
    if(row.kind.equals("assert_collection")){ok=vars.get(row.name).equals(row.value);explicitVerified|=explicit.contains(row.name);}
    else{Object col;if(row.kind.equals("default")){defaultValues.add(row.values);calls++;col=fixed?empty(f):shared;}else{col=vars.get(row.name);explicit.add(row.name);}if(f.kind.equals("list")){List<Object> list=(List<Object>)col;list.add(row.values.get(0));if(list.size()>60)throw bad();}else{Map<String,Object> map=(Map<String,Object>)col;map.put((String)row.values.get(0),row.values.get(1));if(map.size()>60)throw bad();}ok=col.equals(row.value);}
    result.total++;if(ok)result.ok++;else if(!row.kind.equals("default"))result.otherFailed=true;
   }multi|=calls>=2;
  }result.proof=multi&&defaultValues.size()>=2&&explicitVerified;return result;
 }
 static class Result{final String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static Result hold(){return new Result(HOLD,null,null,null);}
 static Result inspect(Map<String,String> sources,String project,String goal){
  try{Set<String> tests=new TreeSet<>();for(String p:sources.keySet())if(testPath(p))tests.add(p);if(tests.isEmpty())return null;Result found=null;
   for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){String path=e.getKey(),body=e.getValue();if(tests.contains(path))continue;Fn f=parseFunction(body);if(f==null)continue;String module=path.substring(0,path.length()-3).replace('/','.');String[] parts=path.split("/");boolean pkg=true;for(int i=1;i<parts.length;i++){String parent=String.join("/",Arrays.copyOf(parts,i))+"/__init__.py";if(!sources.containsKey(parent)||!sources.get(parent).trim().isEmpty())pkg=false;}if(!pkg)continue;
    List<List<Row>> related=new ArrayList<>();for(String p:tests){List<List<Row>> r=testRows(sources.get(p),module,f);if(r!=null)related.addAll(r);}if(related.isEmpty())continue;if(related.stream().mapToInt(List::size).sum()>120)return hold();
    Score before=score(f,related,f.fixed);if(!before.proof||before.total<4)return hold();if(before.ok==before.total){if(f.fixed)continue;return hold();}if(f.fixed||before.otherFailed)return hold();Score after=score(f,related,true);if(after.ok!=after.total||found!=null)return hold();
    String next=candidate(body,f);StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(Map.Entry<String,String> source:new TreeMap<>(sources).entrySet())marks.append(source.getKey()).append('=').append(GodotSignalRepair066.hash(source.getValue())).append('\n');String marker=GodotSignalRepair066.hash(marks.toString()+path+"\n"+GodotSignalRepair066.hash(next));
    found=new Result("W "+path+" funkcja "+f.name+" używa jednej wspólnej "+(f.kind.equals("list")?"listy":"mapy")+" jako wartości domyślnej. Lokalne próby powtórnych wywołań potwierdzają mieszanie poprzednich wpisów. Przed poprawką "+before.ok+"/"+before.total+", po zmianie "+after.total+"/"+after.total+" prób; jawnie przekazana kolekcja nadal zmienia się tak jak wcześniej. Tworzę nową kolekcję tylko wtedy, gdy jej nie podano. Nie uruchamiałem kodu.",path,next,marker);
   }return found;
  }catch(Exception e){return hold();}
 }
}
