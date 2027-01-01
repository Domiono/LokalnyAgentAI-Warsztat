package pl.bob.proofharnessqa071;
import android.app.Activity;
import android.content.pm.ApplicationInfo;
import android.os.Bundle;
import android.os.Build;
import android.os.Process;
import android.system.Os;
import android.system.OsConstants;
import android.system.StructStat;
import android.util.Log;
import android.widget.TextView;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.Arrays;

/** Disposable Java-only proof transport diagnostic. No native libraries, model, input or network. */
public final class ProofActivity extends Activity {
 static final String TAG="BobProofHarness071";
 static final String CASE="proof-harness071-java-v1";
 private volatile String stage="entry";
 private TextView status;
 static void need(boolean yes,String code){if(!yes)throw new IllegalStateException(code);}
 private void publish(File dir,byte[] content)throws Exception{
  need(dir.isDirectory()&&!Files.isSymbolicLink(dir.toPath()),"owned_directory");
  File temp=new File(dir,"proof.tmp"),out=new File(dir,"proof.txt");
  need(!out.exists()&&temp.createNewFile(),"fresh_proof");
  try{
   Os.chmod(temp.getPath(),0600);
   try(FileOutputStream file=new FileOutputStream(temp,false)){file.write(content);file.getFD().sync();}
   Files.move(temp.toPath(),out.toPath(),StandardCopyOption.ATOMIC_MOVE);
   StructStat stat=Os.stat(out.getPath());
   need(OsConstants.S_ISREG(stat.st_mode)&&stat.st_uid==Process.myUid()&&(stat.st_mode&0777)==0600&&stat.st_size==content.length,"proof_owner_mode_size");
   need(Arrays.equals(Files.readAllBytes(out.toPath()),content)&&!temp.exists(),"proof_exact");
  }finally{if(temp.exists())temp.delete();}
 }
 private void execute()throws Exception{
  stage="identity";
  int uid=Process.myUid(),pid=Process.myPid();ApplicationInfo ai=getApplicationInfo();
  need("pl.bob.proofharnessqa071".equals(getPackageName())&&(ai.flags&ApplicationInfo.FLAG_DEBUGGABLE)!=0&&ai.uid==uid&&uid>=10000&&pid>0,"identity");
  need(Build.VERSION.SDK_INT==35&&"x86_64".equals(Build.SUPPORTED_ABIS[0]),"scope");
  File data=getDataDir().getCanonicalFile(),noBackup=getNoBackupFilesDir().getCanonicalFile(),files=getFilesDir().getCanonicalFile();
  need(noBackup.getParentFile().equals(data)&&"no_backup".equals(noBackup.getName())&&files.getParentFile().equals(data)&&"files".equals(files.getName()),"owned_paths");
  byte[] proof=("case="+CASE+"\nuid="+uid+"\npid="+pid+"\napi=35\nabi=x86_64\ndebuggable=true\nowner_match=true\natomic_mode=0600\nPASS Java-only Activity proof transport; no native child or model\n").getBytes(StandardCharsets.UTF_8);
  stage="no_backup";publish(noBackup,proof);Log.i(TAG,"published_no_backup uid="+uid+" pid="+pid);
  stage="legacy_files";publish(files,proof);Log.i(TAG,"published_legacy_files uid="+uid+" pid="+pid);
  stage="complete";runOnUiThread(()->{status.setText("PASS Bob proof harness uid="+uid+" pid="+pid);Log.i(TAG,"visible_pass uid="+uid+" pid="+pid);});
 }
 @Override public void onCreate(Bundle b){
  super.onCreate(b);
  status=new TextView(this);status.setText("START Bob proof harness");status.setTextSize(20);setContentView(status);
  Log.i(TAG,"activity_enter uid="+Process.myUid()+" pid="+Process.myPid());
  new Thread(()->{
   try{execute();}catch(Throwable e){String why="HOLD Bob proof harness stage="+stage+" error="+e.getClass().getSimpleName();Log.e(TAG,why);runOnUiThread(()->status.setText(why));}
  },"proof-harness").start();
 }
}
