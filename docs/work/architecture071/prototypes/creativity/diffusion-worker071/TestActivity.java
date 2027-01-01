package pl.bob.diffusionqa071;
import android.app.Activity;
import android.os.Bundle;
import android.system.Os;
import android.util.Log;
import android.widget.TextView;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

/** Disposable permissionless API35 x86_64 QA APK, no real model or arbitrary arguments. */
public final class TestActivity extends Activity {
    private static final String TAG="BobDiffusionQA071";
    private static final byte[] EMPTY={71,71,85,70,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0};
    private TextView view;
    private static void need(boolean b,String code){if(!b)throw new IllegalStateException(code);}
    private static String hash(File f)throws Exception{
        MessageDigest d=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)d.update(b,0,n);}
        StringBuilder s=new StringBuilder();for(byte b:d.digest())s.append(String.format(java.util.Locale.US,"%02x",b&255));return s.toString();
    }
    private static void write(File f,byte[] b)throws Exception{Files.write(f.toPath(),b);Os.chmod(f.getPath(),0600);}
    private File directory(String name)throws Exception{
        File root=new File(getFilesDir(),"worker-qa");
        if(!root.exists())need(root.mkdir(),"root_mkdir");
        Os.chmod(root.getPath(),0700);
        File d=new File(root,name);
        need(d.mkdir(),"fresh_case_directory");Os.chmod(d.getPath(),0700);
        return d;
    }
    private String execute(File bin,File d,String mode,int expected,String marker)throws Exception{
        ProcessBuilder pb=new ProcessBuilder(bin.getCanonicalPath(),mode);
        pb.directory(d);pb.redirectErrorStream(true);pb.environment().clear();
        Process p=pb.start();
        ByteArrayOutputStream data=new ByteArrayOutputStream();
        AtomicBoolean overflow=new AtomicBoolean(false);
        Thread drain=new Thread(()->{
            try(InputStream in=p.getInputStream()){
                byte[] b=new byte[1024];int n;
                while((n=in.read(b))!=-1){
                    if(data.size()+n>4096){overflow.set(true);p.destroyForcibly();break;}
                    data.write(b,0,n);
                }
            }catch(IOException e){overflow.set(true);}
        });
        drain.start();
        try{
            if(!p.waitFor(20,TimeUnit.SECONDS)){p.destroyForcibly();throw new IllegalStateException("worker_deadline");}
            drain.join(2000);
            need(!drain.isAlive()&&!overflow.get(),"worker_output_bound");
            String out=data.toString("UTF-8").trim();
            need(p.exitValue()==expected && out.contains(marker),"worker_exit_marker");
            need(!out.contains("/data/")&&!out.contains(".gguf"),"unexpected_worker_path_log");
            need(!new File(d,"result.rgb.tmp").exists(),"temporary_output_present");
            return out;
        }finally{if(p.isAlive())p.destroyForcibly();drain.join(2000);}
    }
    private void run()throws Exception{
        File bin=new File(getApplicationInfo().nativeLibraryDir,"libbob-sd-worker.so");
        need(bin.isFile()&&bin.canExecute(),"native_executable_missing");
        StringBuilder out=new StringBuilder("worker_sha256=").append(hash(bin)).append("\nworker_bytes=").append(bin.length())
            .append("\nabi=").append(android.os.Build.SUPPORTED_ABIS[0])
            .append("\npage_size=").append(Os.sysconf(android.system.OsConstants._SC_PAGESIZE)).append('\n');
        need("x86_64".equals(android.os.Build.SUPPORTED_ABIS[0])&&android.os.Build.VERSION.SDK_INT==35,"emulator_scope");
        File missing=directory("missing");
        out.append(execute(bin,missing,"--qa-missing",0,"PASS actual no-weight worker missing new_sd_ctx=null generate_image=false images=null count=0")).append('\n');
        need(missing.list().length==0,"missing_case_wrote_file");
        File empty=directory("empty");File model=new File(empty,"model.gguf");write(model,EMPTY);
        out.append(execute(bin,empty,"--qa-empty-gguf",0,"PASS actual no-weight worker empty_gguf new_sd_ctx=null generate_image=false images=null count=0")).append('\n');
        need(Arrays.equals(Files.readAllBytes(model.toPath()),EMPTY)&&empty.list().length==1,"empty_case_changed");
        File corrupt=directory("corrupt");File bad=new File(corrupt,"model.gguf");write(bad,new byte[]{1,2,3,4});
        out.append(execute(bin,corrupt,"--qa-empty-gguf",20,"HOLD private_fixture_scope")).append('\n');
        need(Arrays.equals(Files.readAllBytes(bad.toPath()),new byte[]{1,2,3,4})&&corrupt.list().length==1,"corrupt_case_changed");
        File symlink=directory("symlink");
        Os.symlink(model.getPath(),new File(symlink,"model.gguf").getPath());
        out.append(execute(bin,symlink,"--qa-empty-gguf",20,"HOLD private_fixture_scope")).append('\n');
        need(Arrays.equals(Files.readAllBytes(model.toPath()),EMPTY)&&symlink.list().length==1,"symlink_case_changed");
        File existing=directory("existing");File sentinel=new File(existing,"result.rgb");write(sentinel,new byte[]{19,20,21});
        out.append(execute(bin,existing,"--qa-missing",20,"HOLD private_fixture_scope")).append('\n');
        need(Arrays.equals(Files.readAllBytes(sentinel.toPath()),new byte[]{19,20,21})&&existing.list().length==1,"existing_output_changed");
        File unsupported=directory("unsupported");
        out.append(execute(bin,unsupported,"--generate",20,"HOLD unsupported_mode")).append('\n');
        need(unsupported.list().length==0,"unsupported_case_wrote_file");
        out.append("PASS permissionless native QA: actual missing/empty model load held, null generation held, corrupt/symlink/existing/unsupported held, no result written\n");
        write(new File(getFilesDir(),"proof.txt"),out.toString().getBytes(StandardCharsets.UTF_8));
        Log.i(TAG,out.toString());
    }
    @Override public void onCreate(Bundle b){
        super.onCreate(b);view=new TextView(this);view.setText("Bob diffusion worker QA");setContentView(view);
        new Thread(()->{
            try{run();runOnUiThread(()->view.setText("PASS"));}
            catch(Exception e){Log.e(TAG,"HOLD native QA "+e.getClass().getSimpleName());runOnUiThread(()->view.setText("HOLD"));}
        }).start();
    }
}
