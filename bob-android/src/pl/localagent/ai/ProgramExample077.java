package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import org.json.*;
import pl.bob.collection.CollectionRules;
/** In-memory sample acceptance for the exact existing compiled graph; no files, model, install or write authority. */
final class ProgramExample077 {
 static final String LIMITATION="Próba logiki na wpisanych przykładowych danych, nie kompilacja ani test APK. Dla DOCX wklej przykładowy już odczytany tekst: nie testujemy parsera DOCX ani dostępu do plików. Dane próby nie są zapisywane.";
 static final int CAP=16000, ROWS=6;
 static void need(boolean b)throws IOException{if(!b)throw new IOException("Niepotwierdzona próba programu.");}
 static boolean keys(JSONObject o,String... names){return DocumentFlow.keys(o,names);}
 static int bytes(String s){return s.getBytes(StandardCharsets.UTF_8).length;}
 static String text(Object v,int cap)throws Exception{need(v instanceof String);String s=(String)v;need(bytes(s)<=cap&&s.indexOf(0)<0);for(int i=0;i<s.length();i++){char c=s.charAt(i);if(Character.isHighSurrogate(c)){need(i+1<s.length()&&Character.isLowSurrogate(s.charAt(++i)));}else need(!Character.isLowSurrogate(c));}return s;}
 static String sha(String s)throws Exception{return shaBytes(s.getBytes(StandardCharsets.UTF_8));}
 static String shaBytes(byte[] raw)throws Exception{if(raw==null)return null;byte[] h=MessageDigest.getInstance("SHA-256").digest(raw);StringBuilder out=new StringBuilder();for(byte b:h)out.append(String.format(Locale.ROOT,"%02x",b&255));return out.toString();}
 static boolean supported(JSONObject g){return g!=null&&("android".equals(g.opt("platform"))||"android_records".equals(g.opt("platform"))&&!g.has("computed"));}
 static final class Result{
  final String graphSha;final List<String> labels,actual,exportHashes;final boolean checked,allMatch;
  Result(String g,List<String> l,List<String> a,List<String> exports,boolean c,boolean m){graphSha=g;labels=Collections.unmodifiableList(new ArrayList<>(l));actual=Collections.unmodifiableList(new ArrayList<>(a));exportHashes=Collections.unmodifiableList(new ArrayList<>(exports));checked=c;allMatch=c&&m;}
  String display(){StringBuilder b=new StringBuilder(checked?(allMatch?"Wyniki zgodne z wpisanym oczekiwaniem.":"Wyniki różnią się od wpisanego oczekiwania."):"Wyniki próby (bez podanego oczekiwania).");for(int i=0;i<labels.size();i++)b.append("\n\n").append(labels.get(i)).append(":\n").append(actual.get(i));return b.append("\n\n").append(LIMITATION).toString();}
 }
 static final class Session {
  private final String owner,graph;private boolean finished;
  Session(String owner,String exactGraph)throws Exception{need(owner!=null&&!owner.isEmpty()&&owner.length()<=300&&exactGraph!=null&&bytes(exactGraph)<=8192);JSONObject g=new JSONObject(exactGraph);need(supported(g));if("android".equals(g.getString("platform"))){if(ProgramBackend071.merge(g))DocumentMergeFlow078.compile(g);else DocumentFlow.compile(g);}else CollectionRules.compile(g);this.owner=owner;graph=exactGraph;}
  void cancel(){finished=true;}
  Result run(String currentOwner,String currentGraph,JSONObject sample,boolean explicit)throws Exception{
   need(!finished&&explicit&&owner.equals(currentOwner)&&graph.equals(currentGraph));finished=true;
   need(sample!=null&&bytes(sample.toString())<=CAP&&sample.has("expected"));JSONObject g=new JSONObject(graph);boolean doc="android".equals(g.getString("platform"));
   JSONArray outputs=g.getJSONArray("outputs");List<String> labels=new ArrayList<>(),actual=new ArrayList<>(),exports=new ArrayList<>();
   if(doc&&ProgramBackend071.merge(g)){need(keys(sample,"files","expected"));JSONObject files=sample.getJSONObject("files");DocumentMergeFlow078.Spec spec=DocumentMergeFlow078.compile(g);Set<String> ids=new HashSet<>();Map<String,String> input=new HashMap<>();
    for(JSONObject f:spec.inputs){String id=f.getString("id");ids.add(id);input.put(id,text(files.get(id),4000));}need(keys(files,ids.toArray(new String[0])));
    for(DocumentMergeFlow078.Result r:DocumentMergeFlow078.run(spec,n->input.get(n.getString("id")))){labels.add(r.label);actual.add(r.preview);exports.add(shaBytes(r.output));}
   }else if(doc){need(keys(sample,"files","expected"));JSONObject files=sample.getJSONObject("files");DocumentFlow.Spec spec=DocumentFlow.compile(g);Set<String> ids=new HashSet<>();Map<String,String> input=new HashMap<>();
    for(JSONObject f:spec.inputs){String id=f.getString("id");ids.add(id);input.put(id,text(files.get(id),4000));}need(keys(files,ids.toArray(new String[0])));
    for(DocumentFlow.Result r:DocumentFlow.run(spec,n->input.get(n.getString("id")))){labels.add(r.label);actual.add(r.preview);exports.add(shaBytes(r.output));}
   }else{need(keys(sample,"rows","parameters","expected"));JSONArray rows=sample.getJSONArray("rows"),fields=g.getJSONArray("fields"),params=g.getJSONArray("parameters");JSONObject p=sample.getJSONObject("parameters");need(rows.length()>=1&&rows.length()<=ROWS);List<List<String>> values=new ArrayList<>();Map<String,String> pv=new HashMap<>();
    for(int i=0;i<rows.length();i++){JSONArray r=rows.getJSONArray(i);need(r.length()==fields.length());List<String> row=new ArrayList<>();for(int j=0;j<r.length();j++)row.add(text(r.get(j),200));values.add(row);}
    for(int i=0;i<params.length();i++){String k=params.getJSONObject(i).getString("id");pv.put(k,text(p.get(k),200));}need(keys(p,pv.keySet().toArray(new String[0])));
    for(CollectionRules.Result r:CollectionRules.run(CollectionRules.compile(g),values,pv)){labels.add(r.label);actual.add(r.preview);exports.add(shaBytes(r.export));}
   }
   need(actual.size()==outputs.length());int total=0;for(String s:actual){total+=bytes(s);need(total<=CAP);}
   Object expected=sample.get("expected");boolean check=expected!=JSONObject.NULL, matches=true;
   if(check){need(expected instanceof JSONArray&&((JSONArray)expected).length()==actual.size());JSONArray exp=(JSONArray)expected;for(int i=0;i<actual.size();i++)matches &= actual.get(i).equals(text(exp.get(i),CAP));}
   return new Result(sha(graph),labels,actual,exports,check,matches);
  }
 }
}
