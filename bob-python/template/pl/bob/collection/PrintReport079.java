package pl.bob.collection;
import java.util.*;import java.io.*;import org.json.*;
/** Host-only deterministic report plan. Pure data, no PDF, printing, network or file effects. */
public final class PrintReport079 {
 static final int WIDTH=76, BODY=44, MAX_PAGES=40;
 static void need(boolean b)throws IOException{if(!b)throw new IOException("HOLD report plan");}
 static String text(Object v,int cap)throws Exception{
  need(v instanceof String);String s=(String)v;need(s.length()>0&&s.length()<=cap);
  // Explicit restricted Latin glyph contract; no invisible/control/bidi/combining or unsupported glyphs.
  for(int i=0;i<s.length();i++){char c=s.charAt(i);need(c>=32&&c<=126||"ĄĆĘŁŃÓŚŹŻąćęłńóśźż".indexOf(c)>=0);}
  return s;
 }
 static List<String> wrap(String s)throws Exception{need(s.length()<=256);List<String> r=new ArrayList<>();for(int i=0;i<s.length();i+=WIDTH)r.add(s.substring(i,Math.min(i+WIDTH,s.length())));return r;}
 static final class Table{final String label;final List<String> cols;final List<List<String>> rows;Table(String l,List<String> c,List<List<String>> r){label=l;cols=c;rows=r;}}
 static final class Output{final Table table;final String label,scalar;Output(String l,List<String> c,List<List<String>> r,String v){label=l;table=c==null?null:new Table(l,c,r);scalar=v;}}
 public static void validate(JSONObject graph,JSONObject spec)throws Exception{
  need(CollectionRules.keys(spec,"version","title","table_ref","summary_refs")&&spec.get("version") instanceof Integer&&spec.getInt("version")==1);
  String title=text(spec.get("title"),64),tableRef=text(spec.get("table_ref"),21);JSONArray summaries=spec.getJSONArray("summary_refs");need(summaries.length()<=4);
  Set<String> requested=new LinkedHashSet<>();requested.add(tableRef);for(int i=0;i<summaries.length();i++)need(requested.add(text(summaries.get(i),21)));
  CollectionRules.Spec compiled=CollectionRules.compile(graph);need(compiled.schemas.get(tableRef)!=null);
  for(String ref:requested)need(compiled.schemas.containsKey(ref)&& (ref.equals(tableRef)||compiled.schemas.get(ref)==null));
  Set<String> declared=new HashSet<>();JSONArray os=compiled.graph.getJSONArray("outputs");for(int i=0;i<os.length();i++)declared.add(os.getJSONObject(i).getString("ref"));need(declared.containsAll(requested));
 }
 public static JSONObject report(JSONObject graph,JSONObject spec,List<List<String>> rows,Map<String,String> parameters)throws Exception{
  validate(graph,spec);String title=text(spec.get("title"),64),tableRef=text(spec.get("table_ref"),21);JSONArray summaries=spec.getJSONArray("summary_refs");
  Set<String> requested=new LinkedHashSet<>();requested.add(tableRef);for(int i=0;i<summaries.length();i++)requested.add(summaries.getString(i));
  CollectionRules.Spec compiled=CollectionRules.compile(graph);
  Map<String,Output> captured=new HashMap<>();
  CollectionRules.run(compiled,rows,parameters,(ref,label,c,r,s)->{if(requested.contains(ref)){need(!captured.containsKey(ref));captured.put(ref,new Output(label,c,r,s));}});
  need(captured.keySet().equals(requested));Table t=captured.get(tableRef).table;need(t!=null&&t.cols.size()>=1&&t.cols.size()<=8&&t.rows.size()<=200);
  List<List<String>> blocks=new ArrayList<>();String tableHeader=text(t.label,36);
  if(t.rows.isEmpty())blocks.add(Arrays.asList("Brak pozycji"));
  int i=0;for(List<String> row:t.rows){
   need(row.size()==t.cols.size());List<String> block=new ArrayList<>();block.add("Pozycja "+(++i));
   for(int k=0;k<row.size();k++){String label=text(t.cols.get(k),36),value=text(row.get(k),200);block.addAll(wrap(label+": "+value));}
   blocks.add(block);
  }
  if(summaries.length()>0){
   List<String> b=new ArrayList<>();b.add("Podsumowanie");for(int k=0;k<summaries.length();k++){Output o=captured.get(summaries.getString(k));need(o.table==null);b.addAll(wrap(text(o.label,36)+": "+text(o.scalar,200)));}blocks.add(b);
  }
  List<List<String>> paginated=new ArrayList<>();List<String> page=new ArrayList<>();
  for(List<String> b:blocks){need(b.size()<=BODY);int extra=page.isEmpty()?0:1;if(page.size()+extra+b.size()>BODY){paginated.add(page);page=new ArrayList<>();}if(!page.isEmpty())page.add("");page.addAll(b);}
  if(!page.isEmpty())paginated.add(page);need(!paginated.isEmpty()&&paginated.size()<=MAX_PAGES);
  JSONArray pages=new JSONArray();for(int j=0;j<paginated.size();j++)pages.put(new JSONObject().put("number",j+1).put("body",new JSONArray(paginated.get(j))));
  return new JSONObject().put("schema","bob.print_report.layout.1").put("title",title).put("view",tableHeader).put("records",t.rows.size()).put("page_count",pages.length()).put("paper","A4-595x842pt").put("pages",pages);
 }
}
