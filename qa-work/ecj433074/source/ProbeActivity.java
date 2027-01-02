package pl.bob.ecjcoreqa;
import android.app.Activity;import android.os.Bundle;import android.os.Build;import android.widget.*;
import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;
public final class ProbeActivity extends Activity {
 TextView text;Button run;
 void stage(String s){runOnUiThread(()->text.setText(s));}
 private byte[] asset(String n,String h)throws Exception{try(InputStream in=getAssets().open(n);ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[1024];int k;while((k=in.read(b))!=-1){if(out.size()+k>8192)throw new IOException("asset bound");out.write(b,0,k);}byte[] a=out.toByteArray();if(!CoreCompile.sha(a).equals(h))throw new IOException("asset hash");return a;}}
 @Override public void onCreate(Bundle b){super.onCreate(b);LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);text=new TextView(this);text.setText("READY: fixed offline core ECJ probe");run=new Button(this);run.setText("RUN FIXED PROBE");l.addView(text);l.addView(run);setContentView(l);
 run.setOnClickListener(v->{run.setEnabled(false);new Thread(()->{String at="platform",result=null;try{
  if(Build.VERSION.SDK_INT!=35||Build.SUPPORTED_ABIS.length==0||!"x86_64".equals(Build.SUPPORTED_ABIS[0]))throw new IllegalStateException("requires x86 API35");
  try{Class.forName("javax.lang.model.SourceVersion");throw new AssertionError("unexpected desktop API");}catch(ClassNotFoundException expected){}
  at="inputs";byte[] bootstrap=asset("bootstrap/java/lang/Object.class", "54eceb1116e6275f9aa060e7c7aca4c16b8a3ea7484d77dcf7e6b832311bf35f");
  int passed=0,rejected=0;String dex1=null,dex2=null;
  for(String mode:Arrays.asList("bad","good","missing","valid","ambiguous")){
    at=mode;stage("Core ECJ: "+mode);SortedMap<String,String> sources=new TreeMap<>();for(String[] p:Pins.SOURCES){if(p[0].equals(mode)){sources.put(p[1],new String(asset(p[2],p[3]),StandardCharsets.UTF_8));}}if(sources.size()!=2)throw new IllegalStateException("exact source set");CoreCompile.Result r=CoreCompile.check(sources,bootstrap);boolean ok=mode.equals("good")||mode.equals("valid");if(r.ok!=ok||r.seen!=2)throw new IllegalStateException("compiler outcome");
    if(ok){if(r.discarded!=0||r.classes.size()!=2||!r.diagnostics.isEmpty())throw new IllegalStateException("good compile");for(String[] p:Pins.CLASSES)if(p[0].equals(mode)){byte[] c=r.classes.get(p[1]);if(c==null||!CoreCompile.sha(c).equals(p[2]))throw new IllegalStateException("class parity");}String hash=CoreCompile.sha(CoreDex.convert(r.classes));if(mode.equals("good")){if(!hash.equals(Pins.DEX1))throw new IllegalStateException("dex parity");dex1=hash;}else {if(!hash.equals(Pins.DEX2))throw new IllegalStateException("fresh dex parity");dex2=hash;}r.classes.clear();passed++;}
    else{if(!r.classes.isEmpty()||r.discarded!=2||r.diagnostics.size()!=1)throw new IllegalStateException("partial reject");String actual=r.diagnostics.get(0);String expected=mode.equals("bad")?"pl/bob/ecjfixture/Invoice.java:3:67108979:The method total(int, int, int) in the type Rate is not applicable for the arguments (int, int)":mode.equals("missing")?"pl/bob/app/Result.java:3:67108964:The method unknown(int, int) is undefined for the type Measure":"pl/bob/app/Result.java:3:67108966:The method blend(int, long) is ambiguous for the type Measure";if(!actual.equals(expected))throw new IllegalStateException("wrong diagnostic");rejected++;}
  }
  if(passed!=2||rejected!=3||dex1==null||dex2==null)throw new IllegalStateException("coverage");result="PASS: core ECJ + D8 ART\nCorrect: 2 / Rejected and cleaned: 3\nDEX1: "+dex1+"\nDEX2: "+dex2;
 }catch(Throwable failure){String detail="";if(failure instanceof LinkageError&&failure.getMessage()!=null){java.util.regex.Matcher m=java.util.regex.Pattern.compile("(?:L[A-Za-z0-9_/$]{1,140};|[A-Za-z0-9_]+(?:[./$][A-Za-z0-9_]+){1,20})").matcher(failure.getMessage());if(m.find())detail=" "+m.group();}result="HOLD "+at+" "+failure.getClass().getName()+detail;}stage(result);},"fixed-ecj-core-probe").start();});}
}
