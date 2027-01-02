package pl.localagent.ai;
import java.io.*;import java.nio.*;import java.nio.charset.*;import java.util.*;
import org.json.*;
/** Bounded pure transform graph. File input provided by explicit native host only. */
final class DocumentMergeFlow078{
 static final int TEXT_LIMIT=500000,SMALL_LIMIT=80000,LINES_LIMIT=5000,EXPORT_LIMIT=2000000;
 static void need(boolean b)throws IOException{if(!b)throw new IOException("Niepotwierdzony graf lub dane dokumentu.");}
 static boolean keys(JSONObject o,String... names){Set<String>a=new HashSet<>();Iterator<String> it=o.keys();while(it.hasNext())a.add(it.next());return a.equals(new HashSet<>(Arrays.asList(names)));}
 static String label(Object x,int lim)throws Exception{need(x instanceof String);String s=(String)x;need(!s.isEmpty()&&s.codePointCount(0,s.length())<=lim&&s.trim().equals(s));for(int i=0;i<s.length();i++){char c=s.charAt(i);need(c>=32&&c!=127&&Character.getType(c)!=Character.FORMAT);if(Character.isHighSurrogate(c)){need(i+1<s.length()&&Character.isLowSurrogate(s.charAt(i+1)));i++;}else need(!Character.isLowSurrogate(c));}return s;}
 static boolean one(String s,String...a){return Arrays.asList(a).contains(s);}
 static final class Spec{
  final JSONObject graph;final LinkedHashMap<String,String> types;final List<JSONObject> inputs;
  Spec(JSONObject g,LinkedHashMap<String,String> t,List<JSONObject> f){graph=g;types=t;inputs=f;}
 }
 static void visit(String i,Map<String,List<String>> deps,Set<String> reached){if(reached.add(i)&&deps.containsKey(i))for(String d:deps.get(i))visit(d,deps,reached);}
 static Spec compile(JSONObject input)throws Exception{
  need(input.toString().getBytes(StandardCharsets.UTF_8).length<=8192);
  JSONObject g=new JSONObject(input.toString());
  need(keys(g,"platform","network","title","nodes","outputs")&&"android".equals(g.opt("platform"))&&"none".equals(g.opt("network")));label(g.get("title"),80);
  JSONArray ns=g.getJSONArray("nodes"),os=g.getJSONArray("outputs");need(ns.length()>=1&&ns.length()<=12&&os.length()>=1&&os.length()<=6);
  LinkedHashMap<String,String> types=new LinkedHashMap<>();Map<String,List<String>> deps=new HashMap<>();Map<String,Set<String>> origins=new HashMap<>();int merges=0;List<JSONObject> files=new ArrayList<>();Set<String> labels=new HashSet<>();
  for(int j=0;j<ns.length();j++){
   JSONObject n=ns.getJSONObject(j);Object id=n.get("id"),op=n.get("op");need(id instanceof String&&((String)id).matches("[a-z][a-z0-9_]{0,20}")&&!types.containsKey(id)&&op instanceof String);
   String i=(String)id,o=(String)op,t,d=null;
   if("file".equals(o)){
    String f=n.getString("format");need(one(f,"docx","text","csv")&&("csv".equals(f)?keys(n,"id","op","label","format","separator"):keys(n,"id","op","label","format")));
    need(labels.add(label(n.get("label"),80).toLowerCase(Locale.ROOT)));if("csv".equals(f))need(one(n.getString("separator"),"comma","semicolon","tab"));t="csv".equals(f)?"table":"text";files.add(n);origins.put(i,Collections.singleton(i));
   }else if("merge_equal".equals(o)){
    need(++merges==1&&keys(n,"id","op","left","right","left_key","right_key","left_columns","right_columns"));
    String a=n.getString("left"),b=n.getString("right");
    need(!a.equals(b)&&"table".equals(types.get(a))&&"table".equals(types.get(b))&&Collections.disjoint(origins.get(a),origins.get(b)));
    String ak=label(n.get("left_key"),128),bk=label(n.get("right_key"),128);
    Set<String> names=new HashSet<>();names.add(ak.toLowerCase(Locale.ROOT));
    for(String side:Arrays.asList("left","right")){
     JSONArray cs=n.getJSONArray(side+"_columns");need(cs.length()>=1&&cs.length()<=7);
     for(int k=0;k<cs.length();k++){String c=label(cs.get(k),128);need(!c.equalsIgnoreCase("left".equals(side)?ak:bk)&&names.add(c.toLowerCase(Locale.ROOT)));}
    }
    deps.put(i,Arrays.asList(a,b));Set<String> src=new HashSet<>(origins.get(a));src.addAll(origins.get(b));origins.put(i,src);t="table";
   }else{
    d=n.getString("input");String in=types.get(d);need(in!=null);deps.put(i,Collections.singletonList(d));origins.put(i,origins.get(d));
    switch(o){
     case "lines":need(keys(n,"id","op","input")&&"text".equals(in));t="lines";break;
     case "filter_lines":case "where":
      boolean w="where".equals(o);need((w?keys(n,"id","op","input","column","literal","match","case_sensitive"):keys(n,"id","op","input","literal","match","case_sensitive"))&&(w?"table":"lines").equals(in));
      if(w)label(n.get("column"),128);label(n.get("literal"),160);need(one(n.getString("match"),"contains","equals")&&n.get("case_sensitive") instanceof Boolean);t=in;break;
     case "columns":
      need(keys(n,"id","op","input","columns")&&"table".equals(in));JSONArray cols=n.getJSONArray("columns");need(cols.length()>=1&&cols.length()<=16);Set<String> seen=new HashSet<>();for(int k=0;k<cols.length();k++)need(seen.add(label(cols.get(k),128).toLowerCase(Locale.ROOT)));t="table";break;
     case "take":
      Object lim=n.get("limit");need(keys(n,"id","op","input","limit")&&one(in,"lines","table")&&lim instanceof Integer&&(Integer)lim>=1&&(Integer)lim<=1000);t=in;break;
     case "count":need(keys(n,"id","op","input")&&one(in,"lines","table"));t="number";break;
     case "join":need(keys(n,"id","op","input","separator")&&"lines".equals(in)&&one(n.getString("separator"),"newline","space"));t="text";break;
     default:throw new IOException("Nieobsługiwana operacja.");
    }
   }
   types.put(i,t);
  }
  need(files.size()==2&&merges==1);Set<String> refs=new HashSet<>(),reached=new HashSet<>();labels.clear();
  for(int j=0;j<os.length();j++){
   JSONObject o=os.getJSONObject(j);need(keys(o,"ref","label","export"));String ref=o.getString("ref"),t=types.get(ref);need(t!=null&&refs.add(ref)&&labels.add(label(o.get("label"),80).toLowerCase(Locale.ROOT)));
   need(one(o.getString("export"),"none","table".equals(t)?"csv":"txt"));visit(ref,deps,reached);
  }
  need(reached.equals(types.keySet()));return new Spec(g,types,files);
 }
 interface Source{String read(JSONObject file)throws Exception;}
 static String decode(InputStream in)throws Exception{
  need(in!=null);ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[8192];int n;
  while((n=in.read(b))!=-1){need(n<=SMALL_LIMIT-out.size());if(n==0)continue;out.write(b,0,n);}
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(out.toByteArray())).toString();
  need(s.indexOf(0)<0);return s.startsWith("\ufeff")?s.substring(1):s;
 }
 static String text(String s)throws Exception{need(s!=null&&s.length()<=TEXT_LIMIT&&s.indexOf(0)<0);return s;}
 static List<String> split(String s)throws Exception{
  s=text(s).replace("\r\n","\n").replace("\r","\n");if(s.endsWith("\n"))s=s.substring(0,s.length()-1);
  if(s.isEmpty())return new ArrayList<>();int count=1;for(int j=0;j<s.length();j++)if(s.charAt(j)=='\n')need(++count<=LINES_LIMIT);String[] a=s.split("\n",-1);need(a.length<=LINES_LIMIT);return new ArrayList<>(Arrays.asList(a));
 }
 static List<List<String>> table(String s,String separator)throws Exception{
  need(s.getBytes(StandardCharsets.UTF_8).length<=SMALL_LIMIT&&s.indexOf(0)<0);
  char sep="comma".equals(separator)?',':"semicolon".equals(separator)?';':'\t';
  List<List<String>> rows=CsvCheck053.parse(s,sep);need(!rows.isEmpty());List<String> head=rows.get(0);need(!head.isEmpty());Set<String> seen=new HashSet<>();
  for(String cell:head)need(seen.add(label(cell,128).toLowerCase(Locale.ROOT)));
  for(List<String> r:rows)need(r.size()==head.size());return rows;
 }
 static int col(List<List<String>> table,String name)throws Exception{int k=table.get(0).indexOf(name);need(k>=0);return k;}
 // Deliberately strict complete one-to-one correspondence. No inferred coercion,
 // trimming, case matching, duplicate expansion, partial output or row loss.
 // Pinned Unicode15.0 Cc/Cf/Cs and explicit White_Space intervals; keep
 // every legitimate nonblank codepoint exactly (no trimming/normalization).
 static final int[][] KEY_FORBIDDEN={{0x0,0x1f},{0x7f,0x9f},{0xad,0xad},{0x600,0x605},{0x61c,0x61c},{0x6dd,0x6dd},{0x70f,0x70f},{0x890,0x891},{0x8e2,0x8e2},{0x180e,0x180e},{0x200b,0x200f},{0x202a,0x202e},{0x2060,0x2064},{0x2066,0x206f},{0xd800,0xdfff},{0xfeff,0xfeff},{0xfff9,0xfffb},{0x110bd,0x110bd},{0x110cd,0x110cd},{0x13430,0x1343f},{0x1bca0,0x1bca3},{0x1d173,0x1d17a},{0xe0001,0xe0001},{0xe0020,0xe007f}},KEY_WHITE={{0x9,0xd},{0x20,0x20},{0x85,0x85},{0xa0,0xa0},{0x1680,0x1680},{0x2000,0x200a},{0x2028,0x2029},{0x202f,0x202f},{0x205f,0x205f},{0x3000,0x3000}};
 static boolean inRanges(int cp,int[][] ranges){for(int[] r:ranges)if(cp>=r[0]&&cp<=r[1])return true;return false;}
 static boolean validKey(String k){
  if(k==null||k.isEmpty()||k.codePointCount(0,k.length())>128)return false;
  boolean nonblank=false;for(int i=0;i<k.length();){int cp=k.codePointAt(i);if(inRanges(cp,KEY_FORBIDDEN))return false;if(!inRanges(cp,KEY_WHITE))nonblank=true;i+=Character.charCount(cp);}return nonblank;
 }
 static LinkedHashMap<String,List<String>> keyed(List<List<String>> t,int key)throws Exception{
  LinkedHashMap<String,List<String>> rows=new LinkedHashMap<>();Set<String> folded=new HashSet<>();
  need(t.size()>1&&t.size()<=1001);
  for(int i=1;i<t.size();i++){List<String> r=t.get(i);String k=r.get(key);need(validKey(k));
   need(folded.add(k.toLowerCase(Locale.ROOT))&&rows.put(k,r)==null);}
  return rows;
 }
 static List<List<String>> mergeEqual(List<List<String>> left,List<List<String>> right,JSONObject n)throws Exception{
  int lk=col(left,n.getString("left_key")),rk=col(right,n.getString("right_key"));
  LinkedHashMap<String,List<String>> a=keyed(left,lk),b=keyed(right,rk);need(a.keySet().equals(b.keySet()));
  List<Integer> lc=new ArrayList<>(),rc=new ArrayList<>();List<String> header=new ArrayList<>();header.add(left.get(0).get(lk));
  for(String side:Arrays.asList("left","right")){
   List<List<String>> t="left".equals(side)?left:right;List<Integer> ids="left".equals(side)?lc:rc;JSONArray cols=n.getJSONArray(side+"_columns");
   for(int i=0;i<cols.length();i++){int c=col(t,cols.getString(i));ids.add(c);header.add(t.get(0).get(c));}
  }
  List<List<String>> out=new ArrayList<>();out.add(header);long total=0;
  for(Map.Entry<String,List<String>> e:a.entrySet()){List<String> r=new ArrayList<>();r.add(e.getKey());for(int k:lc)r.add(e.getValue().get(k));for(int k:rc)r.add(b.get(e.getKey()).get(k));for(String x:r){total+=x.length();need(total<=TEXT_LIMIT);}out.add(r);}
  return out;
 }
 static boolean match(String s,JSONObject n)throws Exception{
  String literal=n.getString("literal");if(!n.getBoolean("case_sensitive")){s=s.toLowerCase(Locale.ROOT);literal=literal.toLowerCase(Locale.ROOT);}
  return "equals".equals(n.getString("match"))?s.equals(literal):s.contains(literal);
 }
 @SuppressWarnings("unchecked") static List<String> lines(Object o){return (List<String>)o;}
 @SuppressWarnings("unchecked") static List<List<String>> rows(Object o){return (List<List<String>>)o;}
 static String tablePreview(List<List<String>> rows)throws Exception{
  StringBuilder b=new StringBuilder();for(List<String> row:rows){if(b.length()>TEXT_LIMIT)throw new IOException();for(int k=0;k<row.size();k++){if(k>0)b.append(" | ");b.append(row.get(k).replace("\n","↵").replace("\r","↵"));}b.append('\n');}return b.toString();
 }
 static String guardedCell(String s){
  String t=s;int i=0;while(i<t.length()&&(Character.isWhitespace(t.charAt(i))||Character.isSpaceChar(t.charAt(i))||t.charAt(i)=='\ufeff'))i++;
  // Spreadsheet clients may reinterpret leading whitespace or operator as formula.
  // This export explicitly uses neutralizing apostrophe, never modifies preview.
  if(t.indexOf('\t')==0||t.indexOf('\r')==0||t.indexOf('\n')==0||i<t.length()&&"=+-@＝＋－＠".indexOf(t.charAt(i))>=0)t="'"+t;
  return "\""+t.replace("\"","\"\"")+"\"";
 }
 static byte[] csvExport(List<List<String>> rows)throws Exception{
  StringBuilder b=new StringBuilder();for(List<String> row:rows){for(int j=0;j<row.size();j++){if(j>0)b.append(',');b.append(guardedCell(row.get(j)));}b.append("\r\n");need(b.length()<=EXPORT_LIMIT);}
  byte[] bytes=b.toString().getBytes(StandardCharsets.UTF_8);need(bytes.length<=EXPORT_LIMIT);return bytes;
 }
 static final class Result{
  final String label,preview,format;final byte[] output;
  Result(String l,String p,String fmt,byte[] out){label=l;preview=p;format=fmt;output=out;}
 }
 static List<Result> run(Spec supplied,Source src)throws Exception{
  Spec spec=compile(supplied.graph);JSONArray ns=spec.graph.getJSONArray("nodes"),os=spec.graph.getJSONArray("outputs");Map<String,Object> vals=new HashMap<>();
  for(int j=0;j<ns.length();j++){
   JSONObject n=ns.getJSONObject(j);String id=n.getString("id"),op=n.getString("op");Object v,prior=vals.get(n.optString("input"));
   switch(op){
    case "file":
     String s=text(src.read(n));v="csv".equals(n.getString("format"))?table(s,n.getString("separator")):s;break;
    case "merge_equal":v=mergeEqual(rows(vals.get(n.getString("left"))),rows(vals.get(n.getString("right"))),n);break;
    case "lines":v=split((String)prior);break;
    case "filter_lines":List<String> ls=new ArrayList<>();for(String x:lines(prior))if(match(x,n))ls.add(x);v=ls;break;
    case "where":
     List<List<String>> old=rows(prior),pick=new ArrayList<>();int c=col(old,n.getString("column"));pick.add(old.get(0));for(int i=1;i<old.size();i++)if(match(old.get(i).get(c),n))pick.add(old.get(i));v=pick;break;
    case "columns":
     old=rows(prior);JSONArray columns=n.getJSONArray("columns");List<Integer> ids=new ArrayList<>();for(int i=0;i<columns.length();i++)ids.add(col(old,columns.getString(i)));pick=new ArrayList<>();for(List<String> r:old){List<String> next=new ArrayList<>();for(int k:ids)next.add(r.get(k));pick.add(next);}v=pick;break;
    case "take":int limit=n.getInt("limit");if("table".equals(spec.types.get(id))){old=rows(prior);v=new ArrayList<>(old.subList(0,Math.min(old.size(),limit+1)));}else{List<String> l=lines(prior);v=new ArrayList<>(l.subList(0,Math.min(l.size(),limit)));}break;
    case "count":v=((List<?>)prior).size()-("table".equals(spec.types.get(n.getString("input")))?1:0);break;
    case "join":v=text(String.join("newline".equals(n.getString("separator"))?"\n":" ",lines(prior)));break;
    default:throw new IOException();
   }
   vals.put(id,v);
  }
  List<Result> result=new ArrayList<>();
  for(int i=0;i<os.length();i++){
   JSONObject o=os.getJSONObject(i);String ref=o.getString("ref"),t=spec.types.get(ref),format=o.getString("export");Object value=vals.get(ref);
   String full="table".equals(t)?tablePreview(rows(value)):"lines".equals(t)?String.join("\n",lines(value)):String.valueOf(value);
   byte[] output=null;if(!"none".equals(format)){output="csv".equals(format)?csvExport(rows(value)):full.getBytes(StandardCharsets.UTF_8);need(output.length<=EXPORT_LIMIT);}
   String preview=full.length()>80000?full.substring(0,80000)+"\n[Podgląd skrócony. Eksport zawiera pełny przetworzony wynik.]":full;
   result.add(new Result(o.getString("label"),preview,format,output));
  }
  return result;
 }
}
