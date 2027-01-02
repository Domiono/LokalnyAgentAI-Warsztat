package pl.bob.ecjqa;
import android.app.Activity;import android.os.Bundle;import android.os.Build;import android.widget.*;
import java.io.*;import java.nio.file.*;import java.util.*;
public final class ProbeActivity extends Activity {
 TextView text;Button run;
 void stage(String s){runOnUiThread(()->text.setText(s));}
 private void asset(Path root,String n,String h)throws Exception{
   Path target=root.resolve(n);Files.createDirectories(target.getParent());
   try(InputStream in=getAssets().open(n);ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[1024];int k;while((k=in.read(b))!=-1){if(out.size()+k>8192)throw new IOException("asset bound");out.write(b,0,k);}byte[] a=out.toByteArray();if(!EcjCore.sha(a).equals(h))throw new IOException("asset hash");Files.write(target,a,StandardOpenOption.CREATE_NEW);}
 }
 private static void remove(Path root)throws Exception{try(java.util.stream.Stream<Path> files=Files.walk(root)){Iterator<Path> i=files.sorted(Comparator.reverseOrder()).iterator();while(i.hasNext()){Path f=i.next();if(!f.startsWith(root)||Files.isSymbolicLink(f))throw new IOException("scope");Files.delete(f);}}}
 @Override public void onCreate(Bundle b){super.onCreate(b);LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);text=new TextView(this);text.setText("READY: fixed offline ECJ probe");run=new Button(this);run.setText("RUN FIXED PROBE");l.addView(text);l.addView(run);setContentView(l);
 run.setOnClickListener(v->{run.setEnabled(false);new Thread(()->{String at="platform",result=null;Path root=null;try{
  if(Build.VERSION.SDK_INT!=35||Build.SUPPORTED_ABIS.length==0||!"x86_64".equals(Build.SUPPORTED_ABIS[0]))throw new IllegalStateException("requires x86 API35");
  at="inputs";root=Files.createTempDirectory(getCacheDir().toPath(),"fixed-ecj-");Files.createDirectory(root.resolve("empty"));
  asset(root,"bootstrap/java/lang/Object.class", "54eceb1116e6275f9aa060e7c7aca4c16b8a3ea7484d77dcf7e6b832311bf35f");
  asset(root,"good/Rate.java","e6eab609e8ee969ba54ef39e122e599e73bc243ca2b635a3b78100352d428776");
  asset(root,"bad/Rate.java","e6eab609e8ee969ba54ef39e122e599e73bc243ca2b635a3b78100352d428776");
  asset(root,"good/Invoice.java","89d390657cc1c015676ce3f06c2b7a8c6464c8d439251513ecf3c0b896508035");
  asset(root,"bad/Invoice.java","6a0add0feac31eca609ea0b1a3e8d524cf4fcb967eae21c668e6b4d596272cd8");
  at="bad-source";stage("ECJ wrong-arity rejection");EcjCore.Result bad=EcjCore.check(root,true);if(bad.compiled||bad.dex!=null||Files.exists(root.resolve("bad-out")))throw new IllegalStateException("bad output");
  at="good-source";stage("ECJ compile and D8 ART");EcjCore.Result good=EcjCore.check(root,false);
  if(!good.classHashes.get("pl/bob/ecjfixture/Invoice.class").equals("d7268abb080bfedaf6ba8d54dee6c0134b0c9f6e3d55b05e56545eff224d0529")||!good.classHashes.get("pl/bob/ecjfixture/Rate.class").equals("14f8cbb45ab6c40ef779190c5901cdff89a7837faf29dca03dca496d6c6b54ac")||good.dex.length!=904||!EcjCore.sha(good.dex).equals("e5cece6d6641b4c8719bda0d4f9cd5d31182532316fbaf480ef9fd8d24ba560f"))throw new IllegalStateException("class/DEX parity");
  result="PASS: ECJ + D8 ART\nDEX: "+EcjCore.sha(good.dex)+"\nBad source: REJECT / CLEAN";
 }catch(Throwable failure){String detail="";if(failure instanceof LinkageError&&failure.getMessage()!=null){java.util.regex.Matcher m=java.util.regex.Pattern.compile("(?:L[A-Za-z0-9_/$]{1,140};|[A-Za-z0-9_]+(?:[./$][A-Za-z0-9_]+){1,20})").matcher(failure.getMessage());if(m.find())detail=" "+m.group();}result="HOLD "+at+" "+failure.getClass().getName()+detail;}
 finally{if(root!=null){try{remove(root);if(Files.exists(root))throw new IOException("not absent");}catch(Throwable e){result="HOLD scratch cleanup "+e.getClass().getName();}}stage(result);}},"fixed-ecj-probe").start();});}
}
