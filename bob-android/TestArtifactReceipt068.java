package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import android.util.AtomicFile;
import org.json.*;
/** Native synthetic PNG receipt, actual process death and byte verification. No SAF claims. */
public final class TestArtifactReceipt068{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static class Store implements ArtifactReceipt068.Store{
  final AtomicFile f;Store(File path){f=new AtomicFile(path);}
  public String load()throws Exception{return f.getBaseFile().isFile()?new String(f.readFully(),StandardCharsets.UTF_8):null;}
  public void save(String value)throws Exception{FileOutputStream stream=f.startWrite();try{stream.write(value.getBytes(StandardCharsets.UTF_8));f.finishWrite(stream);}catch(Exception failed){f.failWrite(stream);throw failed;}}
  public void clear(){f.delete();}
  public synchronized boolean cas(String expected,String raw)throws Exception{if(!Objects.equals(expected,load()))return false;if(raw==null)clear();else save(raw);return true;}
 }
 static byte[] read(File f)throws Exception{try(InputStream in=new FileInputStream(f)){return ArtifactPhoto.readBounded(in,8*1024*1024);}}
 static void write(File f,byte[] raw)throws Exception{try(FileOutputStream s=new FileOutputStream(f)){s.write(raw);s.getFD().sync();}}
 static String id(String c){return String.join("",Collections.nCopies(64,c));}
 // The receipt runtime test is deliberately independent of Android graphics
 // JNI/Bitmap initialization in app_process. The actual Activity UI separately
 // verifies production ResizePng055. Here use existing real encoder and full
 // independent PNG decoder over bounded synthetic pixels.
 static byte[] fixture()throws Exception{byte[] rgb=new byte[64*64*3];for(int y=0;y<64;y++)for(int x=0;x<64;x++){int i=(y*64+x)*3;rgb[i]=(byte)(x*3);rgb[i+1]=(byte)(y*3);rgb[i+2]=(byte)(x+y);}return MaterialEngine.png(64,rgb,3);}
 static byte[] derived(byte[] raw)throws Exception{PngAlpha056.Decoded source=PngAlpha056.decode(raw);check(source.w==64&&source.h==64&&source.ch==3,"source full decode");byte[] rgb=new byte[32*32*3];for(int y=0;y<32;y++)for(int x=0;x<32;x++)for(int c=0;c<3;c++){int sum=0;for(int dy=0;dy<2;dy++)for(int dx=0;dx<2;dx++)sum+=source.pixels[((2*y+dy)*64+2*x+dx)*3+c]&255;rgb[(y*32+x)*3+c]=(byte)((sum+2)/4);}return MaterialEngine.png(32,rgb,3);}
 static JSONObject inspect(File root,JSONObject s)throws Exception{byte[] a=read(new File(root,s.getString("source"))),b=read(new File(root,s.getString("output")));PngAlpha056.Decoded decoded=PngAlpha056.decode(b);check(decoded.opaque==decoded.w*decoded.h,"opaque exact decoded output");return new JSONObject().put("project",s.getString("project")).put("source",s.getString("source")).put("source_sha",ArtifactPhoto.sha(a)).put("output",s.getString("output")).put("output_sha",ArtifactPhoto.sha(b)).put("size",b.length).put("width",decoded.w).put("height",decoded.h);}
 static void stage(String s){System.out.println(s);System.out.flush();}
 public static void main(String[] args)throws Exception{
  stage("NATIVE RECEIPT BEGIN");check(args.length==2,"mode+fixture root");File root=new File(args[1]);check(root.getAbsolutePath().startsWith("/data/local/tmp/bob-receipt068-"),"synthetic disposable root only");root.mkdirs();Store st=new Store(new File(root,"receipt.json"));File source=new File(root,"Input.png"),output=new File(root,"Output.png");String mode=args[0];
  if(mode.startsWith("crash")){
   byte[] raw=fixture();write(source,raw);byte[] out=derived(raw);PngAlpha056.Decoded verified=PngAlpha056.decode(out);check(verified.w==32&&verified.h==32&&verified.opaque==1024,"independent full decode");stage("NATIVE RECEIPT FIXTURE VERIFIED");JSONObject s=ArtifactReceipt068.spec(id("a"),id("b"),id("c"),"Input.png",ArtifactPhoto.sha(raw),"Output.png",ArtifactPhoto.sha(out),out.length,verified.w,verified.h);
   ArtifactReceipt068.prepare(st,s);ArtifactReceipt068.beginWrite(st,s);stage("NATIVE RECEIPT WRITING DURABLE");
   if(mode.equals("crash-after")){
    // Android shell_data_file forbids hard links. Exercise distinct native
    // exclusive creation instead; no existing path can be overwritten.
    try(java.nio.channels.FileChannel ch=java.nio.channels.FileChannel.open(output.toPath(),java.nio.file.StandardOpenOption.CREATE_NEW,java.nio.file.StandardOpenOption.WRITE)){
     java.nio.ByteBuffer bytes=java.nio.ByteBuffer.wrap(out);while(bytes.hasRemaining())ch.write(bytes);ch.force(true);
    }
    check(Arrays.equals(read(output),out),"exclusive publication bytes");
    PngAlpha056.Decoded published=PngAlpha056.decode(read(output));check(published.w==32&&published.h==32&&published.opaque==1024,"independently decoded published bytes");
    long publishedMtime=output.lastModified();
    try(java.nio.channels.FileChannel ignored=java.nio.channels.FileChannel.open(output.toPath(),java.nio.file.StandardOpenOption.CREATE_NEW,java.nio.file.StandardOpenOption.WRITE)){throw new AssertionError("existing output reopened for write");}
    catch(java.nio.file.FileAlreadyExistsException expected){}
    check(Arrays.equals(read(output),out)&&output.lastModified()==publishedMtime,"exclusive repeat rejected; output unchanged");
    write(new File(root,"published-mtime.txt"),Long.toString(publishedMtime).getBytes(StandardCharsets.UTF_8));
   }
   stage("NATIVE RECEIPT MARKED WRITING; ABRUPT EXIT "+mode);System.exit(73);
  }
  JSONObject row=ArtifactReceipt068.load(st),s=row.getJSONObject("spec");check("writing".equals(row.optString("phase")),"durable writing claim");if(mode.equals("recover-source-changed"))write(source,"changed original".getBytes(StandardCharsets.UTF_8));byte[] original=read(source);long before=output.exists()?output.lastModified():-1;if(output.exists()&&new File(root,"published-mtime.txt").isFile())check(before==Long.parseLong(new String(read(new File(root,"published-mtime.txt")),StandardCharsets.UTF_8)),"published mtime unchanged across process exit");
  if(mode.equals("recover-mismatch"))write(output,"other existing bytes".getBytes(StandardCharsets.UTF_8));byte[] outBefore=output.exists()?read(output):null;long observedMtime=output.exists()?output.lastModified():-1;
  JSONObject result=ArtifactReceipt068.verify(st,s,()->inspect(root,s),true);
  if(mode.equals("recover-after")){check("verified".equals(result.optString("phase"))&&result.optBoolean("recovered"),"verified recovery");check(output.lastModified()==before&&Arrays.equals(read(output),outBefore),"no rewrite");}
  else{check("blocked".equals(result.optString("phase")),"unconfirmed output blocked");if(mode.equals("recover-mismatch")||mode.equals("recover-source-changed"))check(Arrays.equals(read(output),outBefore)&&output.lastModified()==observedMtime,"mismatched scope/output bytes and mtime preserved");else check(!output.exists(),"never recreated");}
  check(Arrays.equals(read(source),original),"source unchanged");try{ArtifactReceipt068.beginWrite(st,s);throw new AssertionError("duplicate write claim");}catch(IOException expected){}
  System.out.println("PASS native "+mode+": exact existing byte+decoded dimension verification or hold, no duplicate write or source change, receipt bytes "+st.load().getBytes(StandardCharsets.UTF_8).length);
 }
}
