package bob.qa.combined070;
import android.app.*;
import android.content.Context;
import android.os.*;
import android.system.Os;
import android.system.OsConstants;
import ai.onnxruntime.*;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import org.json.*;
/** Isolated combined native tokenizer + CPU model + synthetic evidence retrieval only. */
public final class CombinedProbe070 extends Instrumentation {
 static final String MODEL="98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f",TOKENIZER="cfc8146abe2a0488e9e2a0c56de7952f7c11ab059eca145a0a727afce0db2865",TSV="483c04444203cdd8c541278c2fe7106d883d0291c41b382983fe81e0d10f1fc9",CORPUS="2172c74f7e6e49b8fdfdec87c4c5051d0d418f2adba63a09812814420c4b8f1b";
 static final double THRESHOLD=.45,MARGIN=.08;
 static native long nativeOpen(byte[] path)throws IOException;
 static native int[][] nativeEncode(long handle,byte[][] batch)throws IOException;
 static native void nativeClose(long handle);
 static void check(boolean b,String why)throws IOException{if(!b)throw new IOException(why);}
 static byte[] utf8(String s)throws Exception{ByteBuffer b=StandardCharsets.UTF_8.newEncoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).encode(CharBuffer.wrap(s));byte[] a=new byte[b.remaining()];b.get(a);return a;}
 static String decode(byte[] b)throws Exception{return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(b)).toString();}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 static String sha(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String fileSha(File f,long limit)throws Exception{check(f.isFile()&&f.length()>0&&f.length()<=limit,"file bound");MessageDigest d=MessageDigest.getInstance("SHA-256");try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)d.update(b,0,n);}return hex(d.digest());}
 static byte[] read(File f,int lim)throws Exception{check(f.isFile()&&f.length()<=lim,"source bound");ByteArrayOutputStream o=new ByteArrayOutputStream();try(InputStream in=new FileInputStream(f)){byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){o.write(b,0,n);check(o.size()<=lim,"source changed");}}return o.toByteArray();}
 static void write(File f,byte[] b)throws Exception{try(FileOutputStream o=new FileOutputStream(f)){o.write(b);o.getFD().sync();}}
 static long rss()throws Exception{try(BufferedReader r=new BufferedReader(new FileReader("/proc/self/status"))){String s;while((s=r.readLine())!=null)if(s.startsWith("VmHWM:"))return Long.parseLong(s.trim().split("\\s+")[1])*1024;}throw new IOException("VmHWM unknown");}
 static long available(Context c){ActivityManager.MemoryInfo i=new ActivityManager.MemoryInfo();((ActivityManager)c.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(i);return i.lowMemory?0:i.availMem;}
 static void stopped(AtomicBoolean b)throws IOException{if(b.get())throw new IOException("cancelled");}
 static double dot(double[] a,double[] b){double s=0;for(int i=0;i<384;i++)s+=a[i]*b[i];return s;}
 static byte[] unhex(String h)throws IOException{check(h.length()%2==0&&h.length()<=16384,"hex size");byte[] b=new byte[h.length()/2];for(int i=0;i<b.length;i++){int a=Character.digit(h.charAt(i*2),16),c=Character.digit(h.charAt(i*2+1),16);check(a>=0&&c>=0,"hex");b[i]=(byte)(a*16+c);}return b;}
 static int[] csv(String s)throws IOException{String[] a=s.split(",",-1);check(a.length>0&&a.length<=128,"csv bound");int[] r=new int[a.length];for(int i=0;i<a.length;i++){check(a[i].matches("[0-9]{1,6}"),"csv int");r[i]=Integer.parseInt(a[i]);}return r;}
 static final class Tokens {
  final long[][] ids,mask,types;
  Tokens(int[][] raw,int count)throws Exception{check(raw!=null&&raw.length==count&&count>0&&count<=4&&raw[0].length%3==0,"token shape");int w=raw[0].length/3;check(w>0&&w<=128,"token width");ids=new long[count][w];mask=new long[count][w];types=new long[count][w];for(int i=0;i<count;i++){check(raw[i].length==3*w,"token row");for(int j=0;j<w;j++){int a=raw[i][j],m=raw[i][w+j],t=raw[i][2*w+j];check(a>=0&&a<=250001&&(m==0||m==1)&&t==0,"token value");ids[i][j]=a;mask[i][j]=m;types[i][j]=t;}}}
 }
 static final class Tokenizer implements AutoCloseable {
  private long h;int calls;
  Tokenizer(File f)throws Exception{h=nativeOpen(utf8(f.getCanonicalPath()));check(h!=0,"native tokenizer");}
  Tokens encode(List<String> batch,AtomicBoolean cancel)throws Exception{stopped(cancel);check(h!=0&&batch.size()>0&&batch.size()<=4,"tokenizer batch");byte[][] a=new byte[batch.size()][];for(int i=0;i<a.length;i++){a[i]=utf8(batch.get(i));check(a[i].length<=8192,"text bound");}calls++;Tokens t=new Tokens(nativeEncode(h,a),a.length);stopped(cancel);return t;}
  public void close(){if(h!=0){nativeClose(h);h=0;}}
 }
 static final class Engine implements AutoCloseable {
  final Tokenizer tok;final OrtEnvironment env;final OrtSession.SessionOptions opts;final OrtSession session;final Set<String> names;int calls;
  Engine(Tokenizer t,File model)throws Exception{tok=t;env=OrtEnvironment.getEnvironment();check("1.22.0".equals(env.getVersion()),"ORT version");opts=new OrtSession.SessionOptions();opts.setIntraOpNumThreads(2);opts.setInterOpNumThreads(1);opts.setExecutionMode(OrtSession.SessionOptions.ExecutionMode.SEQUENTIAL);opts.addCPU(true);session=env.createSession(model.getCanonicalPath(),opts);names=session.getInputNames();check(names.contains("input_ids")&&names.contains("attention_mask")&&new HashSet<>(Arrays.asList("input_ids","attention_mask","token_type_ids")).containsAll(names),"schema");}
  double[][] embed(List<String> batch,AtomicBoolean cancel)throws Exception{
   stopped(cancel);Tokens t=tok.encode(batch,cancel);int n=batch.size(),w=t.ids[0].length;
   try(OnnxTensor ti=OnnxTensor.createTensor(env,t.ids);OnnxTensor tm=OnnxTensor.createTensor(env,t.mask);OnnxTensor tt=OnnxTensor.createTensor(env,t.types)){
    Map<String,OnnxTensor> in=new HashMap<>();in.put("input_ids",ti);in.put("attention_mask",tm);if(names.contains("token_type_ids"))in.put("token_type_ids",tt);
    stopped(cancel);calls++;
    try(OrtSession.Result output=session.run(in)){
     float[][][] raw=null;for(Map.Entry<String,OnnxValue> e:output){Object v=e.getValue().getValue();if(v instanceof float[][][]){float[][][] z=(float[][][])v;if(z.length==n&&z[0].length==w&&z[0][0].length==384){check(raw==null,"multiple outputs");raw=z;}}}check(raw!=null,"missing embedding");
     double[][] out=new double[n][384];
     for(int i=0;i<n;i++){int count=0;for(int j=0;j<w;j++){check(raw[i][j].length==384,"hidden shape");if(t.mask[i][j]!=0){count++;for(int q=0;q<384;q++)out[i][q]+=raw[i][j][q];}}check(count>0,"empty mask");for(int q=0;q<384;q++)out[i][q]/=count;double norm=Math.sqrt(dot(out[i],out[i]));check(Double.isFinite(norm)&&norm>0,"norm");for(int q=0;q<384;q++)out[i][q]/=norm;}
     stopped(cancel);return out;
    }
   }
  }
  public void close()throws Exception{try{session.close();}finally{opts.close();}}
 }
 static int verifyTsv(Tokenizer tok,File f)throws Exception{
  String[] lines=decode(read(f,128*1024)).split("\n");check(lines.length==58,"fixture count");int total=0,max=0;AtomicBoolean cancel=new AtomicBoolean();
  for(int p=0;p<lines.length;){List<String[]> rows=new ArrayList<>();String[] a=lines[p].split("\t",-1);check(a.length==5,"fixture row");String group=a[0];List<String> text=new ArrayList<>();int j=p;
   while(j<lines.length){String[] r=lines[j].split("\t",-1);check(r.length==5,"fixture row");if(!group.equals(r[0]))break;rows.add(r);text.add(decode(unhex(r[1])));j++;}
   Tokens t=tok.encode(text,cancel);for(int i=0;i<rows.size();i++){String[] row=rows.get(i);int[][] expect={csv(row[2]),csv(row[3]),csv(row[4])};long[][] actual={t.ids[i],t.mask[i],t.types[i]};for(int k=0;k<3;k++){check(expect[k].length==actual[k].length,"fixture width");for(int q=0;q<expect[k].length;q++)check(expect[k][q]==actual[k][q],"exact tokenizer fixture row "+(total+1));}total++;max=Math.max(max,t.ids[i].length);}p=j;
  }
  check(total==58&&max==128,"fixture total");return total;
 }
 static final class Source {
  final String path,text,sha;final byte[] bytes;
  Source(String p,byte[] b)throws Exception{path=p;bytes=b;text=decode(b);sha=CombinedProbe070.sha(b);check(text.startsWith("# ")&&!text.substring(text.indexOf('\n')+1).contains("\n# ")&&b.length>0&&b.length<=131072,"single explicit section");}
  JSONObject proof()throws Exception{return new JSONObject().put("path",path).put("source_sha",sha).put("span_sha",sha).put("byte_start",0).put("byte_end",bytes.length).put("line_start",1).put("line_end",text.split("\n",-1).length-(text.endsWith("\n")?1:0));}
 }
 static final class Project {
  final String id;final File root,docdir;final List<String> paths;int reads;
  Project(File base,String name,JSONObject docs)throws Exception{
   check(name.matches("[A-Za-z0-9_]{1,64}")&&docs.length()==4,"project fixture");id=name;root=new File(base,name);check(root.mkdir(),"project folder");docdir=new File(root,"docs");check(docdir.mkdir(),"docs folder");paths=new ArrayList<>();Iterator<String> it=docs.keys();while(it.hasNext()){String p=it.next();check(p.matches("docs/[A-Za-z0-9_-]+[.]md"),"path");paths.add(p);File file=new File(root,p);check(file.createNewFile(),"new fixture");write(file,utf8(docs.getString(p)));}Collections.sort(paths);
  }
  File file(String p)throws Exception{check(paths.contains(p),"manifest path");File f=new File(root,p);check(f.getCanonicalFile().equals(f.getAbsoluteFile())&&f.getParentFile().getCanonicalFile().equals(docdir.getCanonicalFile()),"scope");return f;}
  List<Source> snapshot()throws Exception{String[] actual=docdir.list();check(actual!=null&&actual.length==paths.size(),"manifest changed");Set<String> found=new HashSet<>();for(String x:actual)found.add("docs/"+x);check(found.equals(new HashSet<>(paths)),"manifest changed");List<Source> out=new ArrayList<>();for(String x:paths){reads++;out.add(new Source(x,read(file(x),131072)));}return out;}
 }
 interface Hook{void call()throws Exception;}
 static final class Pair {
  String status;List<Source> sources=new ArrayList<>();List<double[]> scores=new ArrayList<>();
  Pair(String s){status=s;}
  JSONObject json()throws Exception{JSONArray a=new JSONArray(),sc=new JSONArray();for(Source x:sources)a.put(x.proof());for(double[] r:scores)sc.put(new JSONArray().put(r[0]).put(r[1]));return new JSONObject().put("status",status).put("citations",a).put("scores",sc).put("truth_verified",false).put("authority",false);}
 }
 static boolean same(List<Source> a,List<Source> b){if(a.size()!=b.size())return false;for(int i=0;i<a.size();i++)if(!a.get(i).path.equals(b.get(i).path)||!a.get(i).sha.equals(b.get(i).sha)||!Arrays.equals(a.get(i).bytes,b.get(i).bytes))return false;return true;}
 static Pair query(Project p,String current,boolean authority,List<String> queries,Engine e,AtomicBoolean cancel,Hook afterDocs,Hook beforeVerify)throws Exception{
  if(!authority||!p.id.equals(current))return new Pair("hold");
  if(cancel.get())return new Pair("cancelled");
  check(queries.size()==2&&queries.get(0).length()>0&&queries.get(1).length()>0&&queries.get(0).length()<=500&&queries.get(1).length()<=500,"query bound");
  List<Source> first=p.snapshot();List<String> docs=new ArrayList<>();for(Source s:first)docs.add(s.text);
  double[][] dv=e.embed(docs,cancel);afterDocs.call();if(cancel.get())return new Pair("cancelled");
  double[][] qv=e.embed(queries,cancel);Pair out=new Pair("abstain");int[] selected={-1,-1};
  for(int q=0;q<2;q++){int a=-1,b=-1;double top=-2,second=-2;for(int i=0;i<dv.length;i++){double x=dot(qv[q],dv[i]);check(Double.isFinite(x),"nonfinite score");if(x>top){b=a;second=top;a=i;top=x;}else if(x>second){b=i;second=x;}}out.scores.add(new double[]{top,top-second});if(a>=0&&b>=0&&top>=THRESHOLD&&top-second>=MARGIN)selected[q]=a;}
  beforeVerify.call();if(cancel.get())return new Pair("cancelled");
  try{if(!same(first,p.snapshot()))return new Pair("stale");}catch(IOException ex){return new Pair("stale");}
  if(selected[0]<0||selected[1]<0||selected[0]==selected[1])return out;
  for(int i:selected){Source old=first.get(i);p.reads++;byte[] now;try{now=read(p.file(old.path),131072);}catch(IOException ex){return new Pair("stale");}if(!Arrays.equals(now,old.bytes)||!sha(now).equals(old.sha))return new Pair("stale");out.sources.add(old);}
  if(cancel.get())return new Pair("cancelled");out.status="candidate_pair";return out;
 }
 static List<String> words(JSONArray a)throws Exception{List<String> out=new ArrayList<>();for(int i=0;i<a.length();i++)out.add(a.getString(i));return out;}
 @Override public void onCreate(Bundle b){super.onCreate(b);start();}
 @Override public void onStart(){
  Bundle result=new Bundle();
  try{
   Context c=getTargetContext();File f=c.getFilesDir(),model=new File(f,"model.onnx"),tokenizer=new File(f,"tokenizer.model"),tsv=new File(f,"expected.tsv"),corpus=new File(f,"corpus.json");
   check(available(c)>=900L*1024*1024,"RAM preflight");
   check(fileSha(model,150L*1024*1024).equals(MODEL)&&fileSha(tokenizer,10L*1024*1024).equals(TOKENIZER)&&fileSha(tsv,128*1024).equals(TSV)&&fileSha(corpus,128*1024).equals(CORPUS),"exact assets");
   System.loadLibrary("bobspm070_jni");long start=SystemClock.elapsedRealtime();
   try(Tokenizer tok=new Tokenizer(tokenizer)){
    int exact=verifyTsv(tok,tsv);result.putInt("tokenizer_exact",exact);long tokMs=SystemClock.elapsedRealtime()-start;
    long ms=SystemClock.elapsedRealtime();
    try(Engine eng=new Engine(tok,model)){
     result.putLong("tokenizer_load_and_parity_ms",tokMs);result.putLong("ort_load_ms",SystemClock.elapsedRealtime()-ms);
     JSONObject data=new JSONObject(decode(read(corpus,128*1024))),projects=data.getJSONObject("projects");JSONArray cases=data.getJSONArray("holdout");check(projects.length()==4&&cases.length()==16,"corpus count");
     File base=new File(f,"synthetic-projects");check(base.mkdir(),"fresh project base");Map<String,Project> map=new HashMap<>();Iterator<String> iter=projects.keys();while(iter.hasNext()){String id=iter.next();map.put(id,new Project(base,id,projects.getJSONObject(id)));}
     int positives=0,negatives=0,correct=0,wrong=0,negativeHeld=0,denied=0;JSONArray details=new JSONArray();long begin=SystemClock.elapsedRealtime();Set<String> ids=new HashSet<>();
     for(int i=0;i<cases.length();i++){JSONObject x=cases.getJSONObject(i);String id=x.getString("id"),pid=x.getString("project");check(ids.add(id)&&map.containsKey(pid),"case");Project p=map.get(pid);boolean auth=x.optBoolean("authority",true);JSONArray ex=x.optJSONArray("expect");boolean positive=ex!=null;if(positive){positives++;check(auth&&ex.length()==2&&x.getJSONArray("facts").length()==2,"positive schema");}else negatives++;
      int r0=p.reads,m0=eng.calls,t0=tok.calls;Pair got=query(p,pid,auth,words(x.getJSONArray("queries")),eng,new AtomicBoolean(),()->{},()->{});
      if(!auth){denied++;check(got.sources.isEmpty()&&p.reads==r0&&eng.calls==m0&&tok.calls==t0,"denied scope accessed");}
      boolean ok=false;if(positive&&got.sources.size()==2){JSONArray facts=x.getJSONArray("facts");ok=true;for(int j=0;j<2;j++)ok&=got.sources.get(j).path.equals(ex.getString(j))&&got.sources.get(j).text.contains(facts.getString(j));}
      if(positive&&ok)correct++;if(!positive&&got.sources.isEmpty())negativeHeld++;if(!got.sources.isEmpty()&&!ok)wrong++;
      details.put(new JSONObject().put("id",id).put("correct",positive?ok:got.sources.isEmpty()).put("result",got.json()).put("reads",p.reads-r0).put("model_calls",eng.calls-m0).put("tokenizer_calls",tok.calls-t0));
     }
     result.putLong("retrieval_ms",SystemClock.elapsedRealtime()-begin);result.putInt("positive_total",positives);result.putInt("negative_total",negatives);result.putInt("correct_complete_pairs",correct);result.putInt("wrong_accepted_pairs",wrong);result.putInt("negative_held",negativeHeld);result.putInt("denied_no_reads",denied);
     // Fresh synthetic cancellation/foreign/source mutation checks; never reuse old facts.
     Project project=map.get("flora");List<String> qs=Arrays.asList("Próg wilgotności","Godziny lamp");int r0=project.reads,m0=eng.calls,t0=tok.calls;
     AtomicBoolean cancelled=new AtomicBoolean(true);Pair hold=query(project,"flora",true,qs,eng,cancelled,()->{},()->{});check(hold.status.equals("cancelled")&&project.reads==r0&&eng.calls==m0&&tok.calls==t0,"pre-cancel");
     hold=query(project,"foreign",true,qs,eng,new AtomicBoolean(),()->{},()->{});check(hold.status.equals("hold")&&project.reads==r0&&eng.calls==m0&&tok.calls==t0,"foreign");
     cancelled.set(false);hold=query(project,"flora",true,qs,eng,cancelled,()->cancelled.set(true),()->{});check(hold.status.equals("cancelled")&&eng.calls==m0+1&&tok.calls==t0+1,"between-batch cancellation");
     File changed=project.file(project.paths.get(0));byte[] old=read(changed,131072);
     try{hold=query(project,"flora",true,qs,eng,new AtomicBoolean(),()->{},()->write(changed,utf8("# Changed\nSynthetic no longer current.\n")));check(hold.status.equals("stale")&&hold.sources.isEmpty(),"stale source");}finally{write(changed,old);}
     try{hold=query(project,"flora",true,qs,eng,new AtomicBoolean(),()->{},()->check(changed.delete(),"delete fixture"));check(hold.status.equals("stale")&&hold.sources.isEmpty(),"deleted source");}finally{write(changed,old);}
     result.putString("cancel_scope_stale_guards","PASS");
     for(String pid:map.keySet()){Project p=map.get(pid);JSONObject expected=projects.getJSONObject(pid);for(String path:p.paths)check(Arrays.equals(read(p.file(path),131072),utf8(expected.getString(path))),"fixture changed at end");}
     result.putString("case_details",details.toString());result.putInt("model_calls_total",eng.calls);result.putInt("tokenizer_calls_total",tok.calls);result.putLong("rss_peak_bytes",rss());result.putLong("available_after_bytes",available(c));result.putString("abi",Build.SUPPORTED_ABIS[0]);result.putLong("page_size",Os.sysconf(OsConstants._SC_PAGESIZE));result.putString("corpus_sha",CORPUS);result.putBoolean("truth_verified",false);result.putBoolean("execution_authority",false);result.putBoolean("model_weights_training",false);
     // Quality gate independent from scoring, not calibrated on this corpus.
     check(positives==10&&negatives==6&&correct>=5&&wrong==0&&negativeHeld==6&&denied==2&&rss()<=1024L*1024*1024,"combined quality/RAM HOLD");
    }
   }
   result.putString("status","PASS_COMBINED_RETRIEVAL_ONLY");finish(Activity.RESULT_OK,result);
  }catch(Throwable e){result.putString("status","HOLD");result.putString("error",e.getClass().getName()+": "+e.getMessage());finish(Activity.RESULT_CANCELED,result);}
 }
}
