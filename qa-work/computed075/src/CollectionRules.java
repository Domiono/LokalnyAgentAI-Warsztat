package pl.bob.collection;
import java.util.*;import java.io.*;import java.math.BigDecimal;import java.nio.charset.StandardCharsets;import org.json.*;import pl.bob.form.FormRules;import pl.bob.calc.CalcRules;
/** Typed table graph; immutable input rows and independent output views. No SQL/eval. */
public final class CollectionRules {
 static void need(boolean b)throws IOException{if(!b)throw new IOException("Niepotwierdzony plan lub wpis.");}
 static boolean keys(JSONObject j,String... k){Set<String>s=new HashSet<>();Iterator<String> it=j.keys();while(it.hasNext())s.add(it.next());return s.equals(new HashSet<>(Arrays.asList(k)));}
 static boolean one(String v,String...a){return Arrays.asList(a).contains(v);}
 static String label(Object o)throws Exception{need(o instanceof String);String s=(String)o;need(s.matches("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,35}")&&s.trim().equals(s));return s;}
 static boolean id(String s){return s!=null&&s.matches("[a-z][a-z0-9_]{0,20}")&&!"records".equals(s);}
 static final class Field{final String id,label,type;Field(JSONObject j)throws Exception{need(keys(j,"id","label","type"));id=j.getString("id");need(id(id));label=CollectionRules.label(j.get("label"));type=j.getString("type");need(one(type,"tekst","liczba","data"));}}
 static LinkedHashMap<String,Field> typed(JSONArray a,int limit,boolean empty)throws Exception{
  need(a.length()>=(empty?0:1)&&a.length()<=limit);LinkedHashMap<String,Field> by=new LinkedHashMap<>();Set<String> names=new HashSet<>();
  for(int j=0;j<a.length();j++){Field f=new Field(a.getJSONObject(j));need(!by.containsKey(f.id)&&names.add(f.label.toLowerCase(Locale.ROOT)));by.put(f.id,f);}return by;
 }
 public static final class Spec{
  final JSONObject graph;final LinkedHashMap<String,Field> fields,params;LinkedHashMap<String,Field> inputs;List<Computed> computed=Collections.emptyList();final LinkedHashMap<String,List<String>> schemas;
  Spec(JSONObject g,LinkedHashMap<String,Field> f,LinkedHashMap<String,Field> p,LinkedHashMap<String,List<String>> s){graph=g;fields=f;inputs=f;params=p;schemas=s;}
 }
 private static Spec compileBase(JSONObject input)throws Exception{
  need(input.toString().getBytes(StandardCharsets.UTF_8).length<=8192);JSONObject g=new JSONObject(input.toString());
  need(keys(g,"platform","network","title","fields","parameters","nodes","outputs")&&"android_records".equals(g.opt("platform"))&&"none".equals(g.opt("network")));label(g.get("title"));
  LinkedHashMap<String,Field> f=typed(g.getJSONArray("fields"),8,false),p=typed(g.getJSONArray("parameters"),6,true);JSONArray ns=g.getJSONArray("nodes"),os=g.getJSONArray("outputs");need(ns.length()>=1&&ns.length()<=12&&os.length()>=1&&os.length()<=6);
  LinkedHashMap<String,List<String>> s=new LinkedHashMap<>();s.put("records",new ArrayList<>(f.keySet()));Map<String,String> deps=new HashMap<>();Set<String> used=new HashSet<>();
  for(int j=0;j<ns.length();j++){
   JSONObject n=ns.getJSONObject(j);String i=n.getString("id"),op=n.getString("op"),src=n.getString("input");need(id(i)&&!s.containsKey(i)&&s.get(src)!=null);List<String> cols=new ArrayList<>(s.get(src));deps.put(i,src);
   switch(op){
    case "where":{need(keys(n,"id","op","input","field","parameter","relation"));String k=n.getString("field"),param=n.getString("parameter"),rel=n.getString("relation");need(cols.contains(k)&&p.containsKey(param)&&f.get(k).type.equals(p.get(param).type));need("tekst".equals(f.get(k).type)?one(rel,"eq","contains"):one(rel,"eq","gt","gte","lt","lte"));used.add(param);break;}
    case "sort":need(keys(n,"id","op","input","field","direction")&&cols.contains(n.getString("field"))&&one(n.getString("direction"),"asc","desc"));break;
    case "columns":{need(keys(n,"id","op","input","fields"));JSONArray a=n.getJSONArray("fields");need(a.length()>=1&&a.length()<=cols.size());List<String> next=new ArrayList<>();for(int k=0;k<a.length();k++){String c=a.getString(k);need(cols.contains(c)&&!next.contains(c));next.add(c);}cols=next;break;}
    case "take":Object lim=n.get("limit");need(keys(n,"id","op","input","limit")&&lim instanceof Integer&&(Integer)lim>=1&&(Integer)lim<=1000);break;
    case "sum":need(keys(n,"id","op","input","field")&&cols.contains(n.getString("field"))&&"liczba".equals(f.get(n.getString("field")).type));cols=null;break;
    case "count":need(keys(n,"id","op","input"));cols=null;break;
    default:throw new IOException("Nieobsługiwana operacja.");
   }s.put(i,cols);
  }
  Set<String> seen=new HashSet<>(),names=new HashSet<>(),reached=new HashSet<>();
  for(int j=0;j<os.length();j++){JSONObject o=os.getJSONObject(j);need(keys(o,"ref","label","export"));String k=o.getString("ref");need(s.containsKey(k)&&seen.add(k)&&names.add(label(o.get("label")).toLowerCase(Locale.ROOT))&&one(o.getString("export"),"none",s.get(k)==null?"txt":"csv"));while(reached.add(k)&&!"records".equals(k))k=deps.get(k);}
  need(reached.equals(s.keySet())&&used.equals(p.keySet()));return new Spec(g,f,p,s);
 }
 static final class Computed {
  final Field field;final List<String> names;final List<String[]> ops;
  Computed(JSONObject c, LinkedHashMap<String,Field> available)throws Exception{
   need(keys(c,"id","label","names","ops"));field=new Field(new JSONObject().put("id",c.get("id")).put("label",c.get("label")).put("type","liczba"));need(!available.containsKey(field.id));
   JSONArray ns=c.getJSONArray("names"),os=c.getJSONArray("ops");need(ns.length()>=1&&ns.length()<=6&&os.length()>=3&&os.length()<=31);names=new ArrayList<>();ops=new ArrayList<>();
   for(int j=0;j<ns.length();j++){need(ns.get(j) instanceof String);String n=ns.getString(j);need(available.containsKey(n)&&"liczba".equals(available.get(n).type)&&!names.contains(n));names.add(n);}
   for(int j=0;j<os.length();j++){JSONArray o=os.getJSONArray(j);need(o.length()==2&&o.get(0) instanceof String&&o.get(1) instanceof String);ops.add(new String[]{o.getString(0),o.getString(1)});}
   CalcRules.validate(names.size(),ops);
  }
 }
 public static Spec compile(JSONObject input)throws Exception{
  need(input.toString().getBytes(StandardCharsets.UTF_8).length<=8192);JSONObject original=new JSONObject(input.toString());
  need(keys(original,"platform","network","title","fields","computed","parameters","nodes","outputs"));
  LinkedHashMap<String,Field> raw=typed(original.getJSONArray("fields"),8,false),available=new LinkedHashMap<>(raw);
  JSONArray computations=original.getJSONArray("computed");need(computations.length()>=1&&computations.length()<=4&&raw.size()+computations.length()<=8);List<Computed> completed=new ArrayList<>();
  JSONObject normalized=new JSONObject(original.toString());normalized.remove("computed");JSONArray all=normalized.getJSONArray("fields");
  for(int j=0;j<computations.length();j++){Computed c=new Computed(computations.getJSONObject(j),available);completed.add(c);available.put(c.field.id,c.field);all.put(new JSONObject().put("id",c.field.id).put("label",c.field.label).put("type","liczba"));}
  Spec base=compileBase(normalized);Spec result=new Spec(original,base.fields,base.params,base.schemas);result.inputs=raw;result.computed=completed;return result;
 }
 static List<String> expanded(Spec s,List<String> data)throws Exception{
  List<String> out=new ArrayList<>(data);List<String> ids=new ArrayList<>(s.inputs.keySet());
  for(Computed c:s.computed){List<String> values=new ArrayList<>();for(String n:c.names){int ix=ids.indexOf(n);need(ix>=0);values.add(out.get(ix));}String v=FormRules.value(CalcRules.calculate(values,c.ops),"liczba");out.add(v);ids.add(c.field.id);}
  return out;
 }
 static List<String> row(Spec s,List<String> data)throws Exception{need(data.size()==s.inputs.size());List<String> out=new ArrayList<>();int j=0;for(Field f:s.inputs.values())out.add(FormRules.value(data.get(j++),f.type));expanded(s,out);return out;}
 static List<List<String>> decodeRows(Spec s,String saved,String sourceSha)throws Exception{
  need(saved.getBytes(StandardCharsets.UTF_8).length<=2000000);JSONObject j=new JSONObject(saved);need(keys(j,"schema","rows")&&sourceSha.equals(j.opt("schema")));JSONArray a=j.getJSONArray("rows");need(a.length()<=FormRules.LIMIT);List<List<String>> result=new ArrayList<>();
  for(int i=0;i<a.length();i++){JSONArray r=a.getJSONArray(i);List<String> vals=new ArrayList<>();for(int k=0;k<r.length();k++){need(r.get(k) instanceof String);vals.add(r.getString(k));}need(row(s,vals).equals(vals));result.add(vals);}return result;
 }
 static byte[] encodeRows(Spec s,List<List<String>> rows,String sourceSha)throws Exception{
  need(rows.size()<=FormRules.LIMIT);JSONArray a=new JSONArray();for(List<String> r:rows)a.put(new JSONArray(row(s,r)));String text=new JSONObject().put("schema",sourceSha).put("rows",a).toString();byte[] raw=text.getBytes(StandardCharsets.UTF_8);need(raw.length<=2000000);return raw;
 }
 static int cmp(String a,String b,String type){return "liczba".equals(type)?new BigDecimal(a).compareTo(new BigDecimal(b)):a.compareTo(b);}
 static boolean match(String a,String b,String type,String relation){
  if("contains".equals(relation))return a.toLowerCase(Locale.ROOT).contains(b.toLowerCase(Locale.ROOT));
  int c=cmp(a,b,type);switch(relation){case "eq":return c==0;case "lt":return c<0;case "lte":return c<=0;case "gt":return c>0;case "gte":return c>=0;default:return false;}
 }
 static String decimal(BigDecimal d){return d.signum()==0?"0":d.stripTrailingZeros().toPlainString();}
 static final class Table{final List<String> cols;final List<List<String>> rows;Table(List<String> c,List<List<String>> r){cols=c;rows=r;}int index(String i){return cols.indexOf(i);}}
 public static final class Result{public final String label,preview,format;public final byte[] export;Result(String l,String p,String f,byte[] e){label=l;preview=p;format=f;export=e;}}
 public static List<Result> run(Spec spec,List<List<String>> original,Map<String,String> values)throws Exception{
  Spec s=compile(spec.graph);need(original!=null&&original.size()<=FormRules.LIMIT&&values.keySet().equals(s.params.keySet()));
  Map<String,String> params=new HashMap<>();for(Field p:s.params.values())params.put(p.id,FormRules.value(values.get(p.id),p.type));
  List<List<String>> rows=new ArrayList<>();for(List<String> r:original)rows.add(expanded(s,row(s,r)));Map<String,Object> by=new HashMap<>();by.put("records",new Table(s.schemas.get("records"),rows));JSONArray ns=s.graph.getJSONArray("nodes"),os=s.graph.getJSONArray("outputs");
  for(int j=0;j<ns.length();j++){
   JSONObject n=ns.getJSONObject(j);String i=n.getString("id"),op=n.getString("op");Table t=(Table)by.get(n.getString("input"));List<List<String>> next=new ArrayList<>(t.rows);List<String> cols=s.schemas.get(i);Object value;
   switch(op){
    case "where":{String k=n.getString("field"),param=params.get(n.getString("parameter")),type=s.fields.get(k).type,rel=n.getString("relation");int ix=t.index(k);next.removeIf(r->!match(r.get(ix),param,type,rel));value=new Table(cols,next);break;}
    case "sort":{String k=n.getString("field"),type=s.fields.get(k).type;int ix=t.index(k),dir="asc".equals(n.getString("direction"))?1:-1;next.sort((a,b)->dir*Integer.signum(cmp(a.get(ix),b.get(ix),type)));value=new Table(cols,next);break;}
    case "columns":{List<List<String>> projected=new ArrayList<>();for(List<String> r:next){List<String> v=new ArrayList<>();for(String c:cols)v.add(r.get(t.index(c)));projected.add(v);}value=new Table(cols,projected);break;}
    case "take":value=new Table(cols,new ArrayList<>(next.subList(0,Math.min(next.size(),n.getInt("limit")))));break;
    case "count":value=Integer.toString(next.size());break;
    case "sum":{BigDecimal sum=BigDecimal.ZERO;int ix=t.index(n.getString("field"));for(List<String> r:next)sum=sum.add(new BigDecimal(r.get(ix)));value=decimal(sum);break;}
    default:throw new IOException();
   }by.put(i,value);
  }
  List<Result> out=new ArrayList<>();
  for(int j=0;j<os.length();j++){
   JSONObject o=os.getJSONObject(j);Object v=by.get(o.getString("ref"));String format=o.getString("export"),preview;byte[] exported=null;
   if(v instanceof Table){Table t=(Table)v;List<String> labels=new ArrayList<>(),types=new ArrayList<>();for(String k:t.cols){Field f=s.fields.get(k);labels.add(f.label);types.add(f.type);}
    StringBuilder b=new StringBuilder("Liczba pozycji: "+t.rows.size()+"\n"+String.join(" | ",labels));for(int k=0;k<Math.min(20,t.rows.size());k++)b.append('\n').append(String.join(" | ",t.rows.get(k)));if(t.rows.size()>20)b.append("\nPodgląd 20 pozycji; eksport zawiera cały widok.");preview=b.toString();if("csv".equals(format))exported=FormRules.csv(labels,types,t.rows).getBytes(StandardCharsets.UTF_8);
   }else{preview=(String)v;if("txt".equals(format))exported=preview.getBytes(StandardCharsets.UTF_8);}
   need(exported==null||exported.length<=4000000);out.add(new Result(o.getString("label"),preview,format,exported));
  }return out;
 }
}
