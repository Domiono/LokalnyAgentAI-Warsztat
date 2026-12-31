package pl.localagent.ai;
import java.io.*;
import java.nio.file.Files;
import java.security.*;
import java.util.*;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.os.Debug;

/** Actual ART native source decode + old/new exact maps, synthetic only. */
public final class TestPhotoImportSnapshot069 {
    static void yes(boolean value,String what){if(!value)throw new AssertionError(what);}
    static String sha(byte[] b)throws Exception{StringBuilder out=new StringBuilder();for(byte v:MessageDigest.getInstance("SHA-256").digest(b))out.append(String.format(Locale.ROOT,"%02x",v&255));return out.toString();}
    static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
    static Bitmap bitmap(String path,byte[] old)throws Exception{
        BitmapFactory.Options opts=new BitmapFactory.Options();opts.inPreferredConfig=Bitmap.Config.ARGB_8888;
        Bitmap result=old==null?BitmapFactory.decodeFile(path,opts):BitmapFactory.decodeByteArray(old,0,old.length,opts);yes(result!=null,"decode");return result;
    }
    static byte[] read(InputStream in)throws Exception{try(ByteArrayOutputStream o=new ByteArrayOutputStream()){byte[] b=new byte[8192];int count;while((count=in.read(b))!=-1)o.write(b,0,count);return o.toByteArray();}}
    public static void main(String[] args)throws Exception{
        File root=new File(args[0]);yes(root.mkdir(),"temp");File cache=new File(root,"cache");yes(cache.mkdir(),"cache");
        File source=new File(root,"source.png");int n=2048;byte[] rgba=new byte[n*n*3];new Random(69).nextBytes(rgba);
        // Use existing deterministic PNG writer, real opaque RGB, no source changes.
        Files.write(source.toPath(),MaterialEngine.png(n,rgba,3));
        rgba=null;
        String original=sha(Files.readAllBytes(source.toPath()));
        long before=allocated();byte[] raw;try(InputStream in=new FileInputStream(source)){raw=read(in);}long oldAllocation=allocated()-before;
        Bitmap a=bitmap(null,raw);byte[] oldRgb;try{oldRgb=BitmapRgb065.opaque(a);}finally{a.recycle();}
        String oldSha=sha(raw);raw=null;
        before=allocated();long newAllocation;byte[] newRgb;String newSha;
        try(InputStream in=new FileInputStream(source);PhotoImportSnapshot069 shot=PhotoImportSnapshot069.capture(cache,in)){
            newAllocation=allocated()-before;yes(shot.bytes==source.length(),"byte count");yes(shot.sha256.equals(original),"exact source");newSha=shot.sha256;
            Bitmap b=bitmap(shot.file.getAbsolutePath(),null);try{newRgb=BitmapRgb065.opaque(b);}finally{b.recycle();}
        }
        yes(Arrays.equals(newRgb,oldRgb)&&newSha.equals(oldSha),"pixel/hash equality");yes(cache.list().length==0,"success cleanup");
        File oldOutput=new File(root,"old"),newOutput=new File(root,"new");
        PhotoMaterialEngine.write(oldOutput,n,n,oldRgb,256,.7,.5,oldSha);
        PhotoMaterialEngine.write(newOutput,n,n,newRgb,256,.7,.5,newSha);
        for(String name:new String[]{"basecolor.png","normal.png","roughness.png","height.png","report.json"})yes(Arrays.equals(Files.readAllBytes(new File(oldOutput,name).toPath()),Files.readAllBytes(new File(newOutput,name).toPath())),"output " + name);
        try(InputStream in=new FileInputStream(source)){Thread.currentThread().interrupt();try{PhotoImportSnapshot069.capture(cache,in);throw new AssertionError("interruption not held");}catch(InterruptedIOException expected){}finally{Thread.interrupted();}}
        yes(cache.list().length==0,"cancel cleanup");
        try{PhotoImportSnapshot069.capture(cache,new ByteArrayInputStream(new byte[64]));throw new AssertionError("invalid signature");}catch(IOException expected){}
        yes(cache.list().length==0,"invalid cleanup");
        InputStream broken=new InputStream(){int i;public int read(){throw new AssertionError();}public int read(byte[] b,int off,int len)throws IOException{if(i++==0){Arrays.fill(b,off,off+len,(byte)1);return len;}throw new IOException("synthetic read failure");}};
        try{PhotoImportSnapshot069.capture(cache,broken);throw new AssertionError("read failure");}catch(IOException expected){}
        yes(cache.list().length==0,"read failure cleanup");
        InputStream tooLong=new InputStream(){int rem=PhotoImportSnapshot069.LIMIT+1;public int read(){throw new AssertionError();}public int read(byte[] b,int off,int len){if(rem==0)return -1;int n=Math.min(rem,len);Arrays.fill(b,off,off+n,(byte)1);rem-=n;return n;}};
        try{PhotoImportSnapshot069.capture(cache,tooLong);throw new AssertionError("oversize allowed");}catch(IOException expected){}
        yes(cache.list().length==0,"oversize cleanup");
        yes(sha(Files.readAllBytes(source.toPath())).equals(original),"source unchanged");yes(oldAllocation>newAllocation*4,"material allocation reduction");
        System.out.println("PHOTOIMPORT069 source="+source.length()+" sha="+original+" ART bytes old="+oldAllocation+" streaming="+newAllocation+" exact RGB + 4 maps + report + cancel/failure cleanup PASS");
    }
}
