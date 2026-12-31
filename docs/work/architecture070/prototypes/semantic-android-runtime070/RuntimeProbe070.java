package bob.qa.semantic070;
import android.app.*;
import android.content.Context;
import android.os.*;
import android.system.Os;
import android.system.OsConstants;
import ai.onnxruntime.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import org.json.*;
/** Disposable instrumentation: fixed precomputed token IDs; no tokenizer, app, network or tool authority. */
public final class RuntimeProbe070 extends Instrumentation {
 static final String MODEL="98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f", VECTORS="38ca2353041c551f577f370fb02b410931204c69698823d98c38704ee65e2be2", REFERENCE="9acc3912b8b80280ec5c46b40f939deaadfb22d562cd1ba161dfdf554498850a";
 static void check(boolean b,String why)throws Exception{if(!b)throw new IOException(why);}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 static String sha(File f,long limit)throws Exception{
  check(f.isFile()&&f.length()>0&&f.length()<=limit,"file bound");
  MessageDigest d=MessageDigest.getInstance("SHA-256");try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)d.update(b,0,n);}return hex(d.digest());
 }
 static JSONObject read(File f,String hash)throws Exception{check(sha(f,1024*1024).equals(hash),"reference hash");ByteArrayOutputStream o=new ByteArrayOutputStream();try(InputStream i=new FileInputStream(f)){byte[] b=new byte[4096];int n;while((n=i.read(b))!=-1)o.write(b,0,n);}return new JSONObject(o.toString("UTF-8"));}
 static long rss()throws Exception{try(BufferedReader r=new BufferedReader(new FileReader("/proc/self/status"))){String s;while((s=r.readLine())!=null)if(s.startsWith("VmHWM:"))return Long.parseLong(s.trim().split("\\s+")[1])*1024;}throw new IOException("VmHWM unknown");}
 static long available(Context c){ActivityManager.MemoryInfo i=new ActivityManager.MemoryInfo();((ActivityManager)c.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(i);return i.lowMemory?0:i.availMem;}
 static double dot(double[] a,double[] b){double s=0;for(int i=0;i<384;i++)s+=a[i]*b[i];return s;}
 static int decision(double[][] v,int i){int a=-1,b=-1;for(int j=0;j<v.length;j++)if(j!=i){double x=dot(v[i],v[j]);if(a<0||x>dot(v[i],v[a])){b=a;a=j;}else if(b<0||x>dot(v[i],v[b]))b=j;}return a>=0&&b>=0&&dot(v[i],v[a])>=.45&&dot(v[i],v[a])-dot(v[i],v[b])>=.08?a:-1;}
 static long[][] input(JSONArray batch,String field,int len)throws Exception{long[][] a=new long[batch.length()][len];for(int i=0;i<a.length;i++){JSONArray row=batch.getJSONObject(i).getJSONArray(field);check(row.length()==len,"token shape");for(int j=0;j<len;j++){long x=row.getLong(j);check(x>=0&&x<=(field.equals("ids")?250001:1),"token bound");a[i][j]=x;}}return a;}
 @Override public void onCreate(Bundle b){super.onCreate(b);start();}
 @Override public void onStart(){
  Bundle result=new Bundle();
  try{
   Context c=getTargetContext();File f=c.getFilesDir(),model=new File(f,"model.onnx");
   check(available(c)>=900L*1024*1024,"RAM preflight");
   check(sha(model,150L*1024*1024).equals(MODEL),"model hash");
   JSONObject vectors=read(new File(f,"vectors.json"),VECTORS),ref=read(new File(f,"reference.json"),REFERENCE);
   check(ref.getString("model_sha").equals(MODEL)&&ref.getString("vectors_sha").equals(VECTORS),"reference identity");
   JSONArray batches=vectors.getJSONArray("batches");List<double[]> values=new ArrayList<>();
   long start=SystemClock.elapsedRealtime();
   OrtEnvironment env=OrtEnvironment.getEnvironment();check("1.22.0".equals(env.getVersion()),"runtime version");
   try(OrtSession.SessionOptions opts=new OrtSession.SessionOptions()){
    opts.setIntraOpNumThreads(2);opts.setInterOpNumThreads(1);opts.setExecutionMode(OrtSession.SessionOptions.ExecutionMode.SEQUENTIAL);opts.addCPU(true);
    try(OrtSession session=env.createSession(model.getAbsolutePath(),opts)){
     long load=SystemClock.elapsedRealtime()-start;
     Set<String> names=session.getInputNames();check(names.contains("input_ids")&&names.contains("attention_mask")&&new HashSet<>(Arrays.asList("input_ids","attention_mask","token_type_ids")).containsAll(names),"input schema");
     long begin=SystemClock.elapsedRealtime();
     for(int k=0;k<batches.length();k++){
      JSONArray batch=batches.getJSONArray(k);int n=batch.length(),len=batch.getJSONObject(0).getJSONArray("ids").length();check(n>=1&&n<=4&&len>=1&&len<=128,"batch bounds");
      long[][] ids=input(batch,"ids",len),mask=input(batch,"mask",len),types=input(batch,"types",len);
      try(OnnxTensor ti=OnnxTensor.createTensor(env,ids);OnnxTensor tm=OnnxTensor.createTensor(env,mask);OnnxTensor tt=OnnxTensor.createTensor(env,types)){
       Map<String,OnnxTensor> in=new HashMap<>();in.put("input_ids",ti);in.put("attention_mask",tm);if(names.contains("token_type_ids"))in.put("token_type_ids",tt);
       try(OrtSession.Result output=session.run(in)){
        float[][][] raw=null;
        for(Map.Entry<String,OnnxValue> e:output){Object v=e.getValue().getValue();if(v instanceof float[][][]){float[][][] z=(float[][][])v;if(z.length==n&&z[0].length==len&&z[0][0].length==384){check(raw==null,"multiple outputs");raw=z;}}}
        check(raw!=null,"missing embedding");
        for(int i=0;i<n;i++){double[] p=new double[384];long count=0;for(int j=0;j<len;j++){check(raw[i][j].length==384,"hidden shape");if(mask[i][j]!=0){count++;for(int q=0;q<384;q++)p[q]+=raw[i][j][q];}}check(count>0,"empty mask");for(int q=0;q<384;q++)p[q]/=count;double norm=Math.sqrt(dot(p,p));check(Double.isFinite(norm)&&norm>0,"invalid norm");for(int q=0;q<384;q++)p[q]/=norm;values.add(p);}
       }
      }
      check(SystemClock.elapsedRealtime()-start<120000,"deadline");
     }
     result.putLong("load_ms",load);result.putLong("infer_ms",SystemClock.elapsedRealtime()-begin);
    }
   }
   check(values.size()==10,"row count");double[][] actual=values.toArray(new double[0][]),expected=new double[10][384];JSONArray data=ref.getJSONArray("embeddings");check(data.length()==10,"reference count");
   double min=1,max=0,pair=0,normerr=0;boolean decisions=true;
   for(int i=0;i<10;i++){JSONArray row=data.getJSONArray(i);check(row.length()==384,"reference dim");for(int j=0;j<384;j++){expected[i][j]=row.getDouble(j);max=Math.max(max,Math.abs(actual[i][j]-expected[i][j]));}min=Math.min(min,dot(actual[i],expected[i])/Math.sqrt(dot(actual[i],actual[i])*dot(expected[i],expected[i])));normerr=Math.max(normerr,Math.abs(Math.sqrt(dot(actual[i],actual[i]))-1));}
   for(int i=0;i<10;i++){decisions&=decision(actual,i)==decision(expected,i);for(int j=0;j<10;j++)pair=Math.max(pair,Math.abs(dot(actual[i],actual[j])-dot(expected[i],expected[j])));}
   result.putDouble("vector_cosine_min",min);result.putDouble("coordinate_delta_max",max);result.putDouble("pair_cosine_delta_max",pair);result.putDouble("norm_error_max",normerr);result.putBoolean("fixed_decisions_match",decisions);result.putLong("rss_peak_bytes",rss());result.putLong("page_size",Os.sysconf(OsConstants._SC_PAGESIZE));result.putString("abi",Build.SUPPORTED_ABIS[0]);result.putString("runtime","1.22.0");result.putString("model_sha",MODEL);result.putString("vectors_sha",VECTORS);result.putString("reference_sha",REFERENCE);
   check(min>=.995&&max<=.02&&pair<=.02&&normerr<=.0001&&decisions&&rss()<5L*1024*1024*1024,"preregistered parity failed");
   result.putString("status","PASS_RUNTIME_ONLY_NO_TOKENIZER");finish(Activity.RESULT_OK,result);
  }catch(Throwable e){result.putString("status","HOLD");result.putString("error",e.getClass().getName()+": "+e.getMessage());finish(Activity.RESULT_CANCELED,result);}
 }
}
