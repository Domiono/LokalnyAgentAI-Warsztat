package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class TypedFunctionCases067{
 static final String BAD="Nie potwierdziłem testów tekstów i warunków. Wymagam jednej prostej funkcji return, CSV z nagłówkami argumentów + expected oraz wartości tekst:, bool:true/false lub int:. Nie uruchamiam projektu.",NAME=FunctionProbe059.NAME;
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String[] request(String t){Matcher m=Pattern.compile("(?iu)(?:przetestuj|sprawdź|sprawdz)\\s+(?:teksty i warunki|warunki|teksty)\\s+funkcji\\s+w\\s+pliku\\s+("+FunctionProbe059.PATH+")\\s+z\\s+testami\\s+(?:z\\s+pliku\\s+)?([A-Za-z0-9_./-]{1,140}\\.csv)[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String bounded(String s)throws IOException{need(s.length()<=300&&s.matches("[ -~ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]*"));return s;}
 static boolean bool(Object v)throws IOException{need(v instanceof Boolean);return (Boolean)v;}
 static String str(Object v)throws IOException{need(v instanceof String);return (String)v;}
 static Object typed(String s)throws IOException{
  if(s.startsWith("tekst:"))return bounded(s.substring(6));
  if(s.startsWith("bool:")){String x=s.substring(5);need(x.equals("true")||x.equals("false"));return x.equals("true");}
  if(s.startsWith("int:")){String x=s.substring(4);need(x.matches("-?(?:0|[1-9][0-9]{0,7})"));return Integer.parseInt(x);}
  throw new IOException(BAD);
 }
 interface Expr{Object eval(Map<String,Object> m)throws Exception;}
 static Expr binary(String op,Expr a,Expr b){return m->{
  Object x=a.eval(m);
  if(op.equals("and"))return bool(x)&&bool(b.eval(m));
  if(op.equals("or"))return bool(x)||bool(b.eval(m));
  Object y=b.eval(m);
  if(op.equals("+"))return bounded(str(x)+str(y));
  if(op.equals("in"))return str(y).contains(str(x));
  need(x.getClass()==y.getClass());
  if(op.equals("=="))return x.equals(y);
  if(op.equals("!="))return !x.equals(y);
  need(x instanceof Integer);int l=(Integer)x,r=(Integer)y;
  switch(op){case "<":return l<r;case ">":return l>r;case "<=":return l<=r;case ">=":return l>=r;default:throw new IOException(BAD);}
 };}
 static final Set<String> PY0=new HashSet<>(Arrays.asList("strip","lower","upper")),PY1=new HashSet<>(Arrays.asList("startswith","endswith")),GD0=new HashSet<>(Arrays.asList("strip_edges","to_lower","to_upper","length")),GD1=new HashSet<>(Arrays.asList("begins_with","ends_with","contains"));
 static Expr method(String k,Expr obj,Expr p){return scope->{String s=str(obj.eval(scope));switch(k){
  case "strip":case "strip_edges":return s.replaceFirst("^ +","").replaceFirst(" +$","");
  case "lower":case "to_lower":return bounded(s.toLowerCase(Locale.ROOT));
  case "upper":case "to_upper":return bounded(s.toUpperCase(Locale.ROOT));
  case "length":return s.length();
  case "startswith":case "begins_with":return s.startsWith(str(p.eval(scope)));
  case "endswith":case "ends_with":return s.endsWith(str(p.eval(scope)));
  case "contains":return s.contains(str(p.eval(scope)));
  default:throw new IOException(BAD);
 }};}
 static final Pattern TOK=Pattern.compile("\\s*(?:\"[^\"\\\\\\r\\n]*\"|[0-9]{1,8}|[A-Za-z_][A-Za-z_0-9]{0,47}|==|!=|<=|>=|[<>()+.,-])");
 static class Parser{
  final boolean gd;final Set<String> names;final List<String> t=new ArrayList<>();int i=0;Expr root;
  Parser(String body,boolean g,List<String> args)throws Exception{gd=g;names=new HashSet<>(args);need(body.length()>0&&body.length()<=512);Matcher m=TOK.matcher(body);int at=0;while(at<body.length()){m.region(at,body.length());need(m.lookingAt()&&t.size()<96);t.add(m.group().trim());at=m.end();}root=expr();need(i==t.size());}
  boolean take(String s){if(i<t.size()&&t.get(i).equals(s)){i++;return true;}return false;}
  String get()throws Exception{need(i<t.size());return t.get(i++);}
  Expr expr()throws Exception{Expr x=and();while(take("or"))x=binary("or",x,and());return x;}
  Expr and()throws Exception{Expr x=not();while(take("and"))x=binary("and",x,not());return x;}
  Expr not()throws Exception{if(take("not")){Expr n=not();return m->!bool(n.eval(m));}return cmp();}
  Expr cmp()throws Exception{Expr x=plus();for(String op:new String[]{"==","!=","<",">","<=",">=","in"})if(take(op))return binary(op,x,plus());return x;}
  Expr plus()throws Exception{Expr x=primary();while(take("+"))x=binary("+",x,primary());return x;}
  Expr primary()throws Exception{
   Expr x;
   if(take("(")){x=expr();need(take(")"));}
   else{
    String s=get();
    if(s.equals("len")&&!gd){need(take("("));Expr n=expr();need(take(")"));x=m->str(n.eval(m)).length();}
    else if(names.contains(s))x=m->m.get(s);
    else if(Arrays.asList(gd?"true":"True",gd?"false":"False").contains(s))x=m->s.equalsIgnoreCase("true");
    else if(s.startsWith("\"")){String v=bounded(s.substring(1,s.length()-1));x=m->v;}
    else if(s.equals("-")){String n=get();need(n.matches("[0-9]{1,8}"));int v=-Integer.parseInt(n);x=m->v;}
    else if(s.matches("[0-9]{1,8}")){int v=Integer.parseInt(s);x=m->v;}
    else throw new IOException(BAD);
   }
   while(take(".")){String k=get();boolean has=(gd?GD1:PY1).contains(k);need(has||(gd?GD0:PY0).contains(k));need(take("("));Expr p=has?expr():null;need(take(")"));x=method(k,x,p);}
   return x;
  }
 }
 static class Function{
  List<String> params=new ArrayList<>(),types=new ArrayList<>();Expr node;String ret;
  Function(String path,String source)throws Exception{
   need(FunctionProbe059.safe(path)&&source.length()<=12000);boolean gd=path.endsWith(".gd");List<String> rows=new ArrayList<>();
   for(String l:source.split("\\r?\\n"))if(!l.trim().isEmpty()&&!l.trim().startsWith("#"))rows.add(l.replaceFirst("[ \\t]+$",""));
   if(gd)need(!rows.isEmpty()&&rows.remove(0).equals("extends RefCounted"));else PythonLocalImport064.check(source);
   need(rows.size()==2);Matcher h=Pattern.compile((gd?"func":"def")+" "+NAME+"\\(([^()]*)\\)(?:\\s*->\\s*(str|String|bool|int))?\\s*:").matcher(rows.get(0));need(h.matches());ret=h.group(2);
   for(String a:h.group(1).split(",",-1)){Matcher p=Pattern.compile("("+NAME+")(?:\\s*:\\s*(str|String|bool|int))?").matcher(a.trim());need(p.matches()&&!params.contains(p.group(1))&&!Arrays.asList("len","true","false","True","False","and","or","not","in").contains(p.group(1))&&(!gd||p.group(2)!=null)&&!(gd?"str":"String").equals(p.group(2)));params.add(p.group(1));types.add(p.group(2));}
   need(params.size()>=1&&params.size()<=3&&(gd?Arrays.asList("String","bool","int").contains(ret):ret==null||Arrays.asList("str","bool","int").contains(ret)));
   Matcher r=Pattern.compile("[ \\t]+return\\s+(.+)").matcher(rows.get(1));need(r.matches());node=new Parser(r.group(1),gd,params).root;
  }
  static boolean matches(Object x,String t){return t==null||x instanceof String&&Arrays.asList("str","String").contains(t)||x instanceof Boolean&&t.equals("bool")||x instanceof Integer&&t.equals("int");}
  Object call(List<Object> args)throws Exception{need(args.size()==params.size());Map<String,Object> m=new HashMap<>();for(int i=0;i<args.size();i++){need(matches(args.get(i),types.get(i)));m.put(params.get(i),args.get(i));}Object out=node.eval(m);need(matches(out,ret));return out;}
 }
 static List<List<Object>> cases(String text,List<String> params)throws Exception{
  need(text.length()<=80000);List<String> h1=new ArrayList<>(params),h2=new ArrayList<>(params);h1.add("expected");h2.add("wynik");List<List<List<Object>>> valid=new ArrayList<>();
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> rows=CsvCheck053.parse(text,sep);if(rows.size()<2||rows.size()>101||!rows.get(0).equals(h1)&&!rows.get(0).equals(h2))continue;List<List<Object>> out=new ArrayList<>();
   for(int i=1;i<rows.size();i++){List<String> r=rows.get(i);need(r.size()==params.size()+1);List<Object> row=new ArrayList<>();for(String v:r)row.add(typed(v));out.add(row);}valid.add(out);
  }catch(Exception e){continue;}
  need(valid.size()==1);return valid.get(0);
 }
 static List<String> results(String path,String source,String csv)throws Exception{
  Function f=new Function(path,source);List<String> out=new ArrayList<>();
  for(List<Object> r:cases(csv,f.params))try{Object g=f.call(r.subList(0,r.size()-1));out.add(g.equals(r.get(r.size()-1))?"pass":"fail");}catch(Exception e){out.add("unknown");}return out;
 }
 static String report(String path,String source,String csv)throws Exception{
  List<String> out=results(path,source,csv),issues=new ArrayList<>();int ok=0,fail=0,unknown=0;
  for(int i=0;i<out.size();i++)switch(out.get(i)){case "pass":ok++;break;case "fail":fail++;if(issues.size()<10)issues.add(""+(i+2));break;default:unknown++;}
  return "Testy tekstów i warunków: "+ok+"/"+out.size()+" zaliczone; błędne wyniki "+fail+"; niepotwierdzone "+unknown+"."+(issues.isEmpty()?"":"\nNiezgodne rekordy: "+String.join(", ",issues)+".")+"\nOgraniczona ocena wyrażenia return; bez uruchamiania projektu, bez zmian plików.";
 }
}
