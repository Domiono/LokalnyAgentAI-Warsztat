package pl.localagent.ai;
import java.io.*;
import java.util.Random;
import java.security.MessageDigest;
import java.util.Arrays;
public final class TestArchiveStream066{
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 static byte[] hash(File file)throws Exception{
    MessageDigest h=MessageDigest.getInstance("SHA-256");byte[] b=new byte[8192];
    try(InputStream in=new FileInputStream(file)){int n;while((n=in.read(b))!=-1)h.update(b,0,n);}return h.digest();
 }
 public static void main(String[] args)throws Exception{
    long n=7L*1024*1024,cap=8L*1024*1024;
    File root=new File("/data/local/tmp");if(!root.isDirectory())root=new File(System.getProperty("java.io.tmpdir"));
    File source=File.createTempFile("bob-archive-src066",".zip",root),target=File.createTempFile("bob-archive-out066",".zip",root);
    try{
       byte[] b=new byte[8192];Random rng=new Random(66);try(OutputStream out=new FileOutputStream(source)){long left=n;while(left>0){rng.nextBytes(b);int count=(int)Math.min(left,b.length);out.write(b,0,count);left-=count;}}
       final int[] inMax={0},outMax={0};
       try(InputStream in=new FilterInputStream(new FileInputStream(source)){
           public int read(byte[] b,int off,int len)throws IOException{inMax[0]=Math.max(inMax[0],b.length);return super.read(b,off,len);}
       };OutputStream out=new FilterOutputStream(new FileOutputStream(target)){
           public void write(byte[] b,int off,int len)throws IOException{outMax[0]=Math.max(outMax[0],b.length);this.out.write(b,off,len);}
       }){ArchiveStream066.copy(in,out,ArchiveStream066.length(source,cap),cap);}
       need(inMax[0]==8192&&outMax[0]==8192,"stream buffer not bounded");
       need(target.length()==n&&Arrays.equals(hash(source),hash(target)),"bytes changed");
       try{ArchiveStream066.copy(new ByteArrayInputStream(new byte[2]),new ByteArrayOutputStream(),3,cap);throw new AssertionError("short accepted");}catch(IOException expected){}
       try{ArchiveStream066.copy(new ByteArrayInputStream(new byte[3]),new ByteArrayOutputStream(),2,cap);throw new AssertionError("long accepted");}catch(IOException expected){}
       try{ArchiveStream066.length(source,1);throw new AssertionError("oversized accepted");}catch(IOException expected){}
       System.out.println("PASS: actual 7340032-byte copy hash-identical; largest observed input/output byte[] 8192; short/long/over-cap rejected");
    }finally{source.delete();target.delete();}
 }
}
