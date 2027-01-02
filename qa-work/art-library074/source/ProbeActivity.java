package pl.bob.artlibraryqa;
import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.widget.*;
import java.io.*;
public final class ProbeActivity extends Activity {
 TextView text;Button run;static final String EXPECTED="PASS: D8 ART + APK signature";
 static byte[] read(InputStream stream,int cap)throws IOException{
  try(InputStream in=stream;ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){if(out.size()+n>cap)throw new IOException("fixture limit");out.write(b,0,n);}return out.toByteArray();}
 }
 void stage(String s){runOnUiThread(()->text.setText(s));}
 @Override public void onCreate(Bundle b){super.onCreate(b);LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);text=new TextView(this);text.setText("READY: fixed offline ART probe");run=new Button(this);run.setText("RUN FIXED PROBE");l.addView(text);l.addView(run);setContentView(l);
  run.setOnClickListener(v->{run.setEnabled(false);new Thread(()->{
   String at="platform";try{
    if(Build.VERSION.SDK_INT!=35||Build.SUPPORTED_ABIS.length==0||!"x86_64".equals(Build.SUPPORTED_ABIS[0]))throw new IllegalStateException("requires x86 API35");
    at="inputs";stage("Checking fixed fixture bytes");
    byte[] cls=read(getAssets().open("payload.class"),4096),apk=read(getAssets().open("fixture.apk"),131072),bad=read(getAssets().open("tampered.apk"),131072);
    if(!ProbeCore.sha(cls).equals(Pins.INPUT)||!ProbeCore.sha(apk).equals(Pins.FIXTURE)||!ProbeCore.sha(bad).equals(Pins.TAMPERED))throw new IllegalStateException("asset hash");
    at="d8";stage("D8 ART");byte[] dex=ProbeCore.dex(cls);
    if(dex.length!=Pins.DEX_BYTES||!ProbeCore.sha(dex).equals(Pins.DEX))throw new IllegalStateException("dex parity");
    at="verify";stage("APK verifier ART");
    if(!ProbeCore.verify(apk).equals(Pins.CERT)||!"REJECT".equals(ProbeCore.verify(bad)))throw new IllegalStateException("signature parity");
    stage(EXPECTED+"\nDEX: "+Pins.DEX+"\nCERT: "+Pins.CERT+"\nTamper: REJECT");
   }catch(Throwable failure){String detail="";if(failure instanceof LinkageError){String m=failure.getMessage();if(m!=null){java.util.regex.Matcher q=java.util.regex.Pattern.compile("(?:L[A-Za-z0-9_/$]{1,140};|[A-Za-z0-9_]+(?:[./$][A-Za-z0-9_]+){1,20})").matcher(m);if(q.find())detail=" "+q.group();}}stage("HOLD "+at+" "+failure.getClass().getName()+detail);}
  },"fixed-art-probe").start();});
 }
}
