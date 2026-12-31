package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.*;
import android.graphics.Bitmap;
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
 static byte[] fixture()throws Exception{Bitmap b=Bitmap.createBitmap(64,64,Bitmap.Config.ARGB_8888);try{b.setHasAlpha(false);b.eraseColor(0xff285a78);ByteArrayOutputStream out=new ByteArrayOutputStream();check(b.compress(Bitmap.CompressFormat.PNG,100,out),"PNG encode");return out.toByteArray();}finally{b.recycle();}}
 static JSONObject inspect(File root,JSONObject s)throws Exception{byte[] a=read(new File(root,s.getString("source"))),b=read(new File(root,s.getString("output")));Bitmap decoded=ImagePalette055.decodeOpaque(b);try{return new JSONObject().put("project",s.getString("project")).put("source",s.getString("source")).put("source_sha",ArtifactPhoto.sha(a)).put("output",s.getString("output")).put("output_sha",ArtifactPhoto.sha(b)).put("size",b.length).put("width",decoded.getWidth()).put("height",decoded.getHeight());}finally{decoded.recycle();}}
 public static void main(String[] args)throws Exception{
  check(args.length==2,"mode+fixture root");File root=new File(args[1]);check(root.getAbsolutePath().startsWith("/data/local/tmp/bob-receipt068-"),"synthetic disposable root only");root.mkdirs();Store st=new Store(new File(root,"receipt.json"));File source=new File(root,"Input.png"),output=new File(root,"Output.png");String mode=args[0];
  if(mode.startsWith("crash")){
   byte[] raw=fixture();write(source,raw);ResizePng055.Result derived=ResizePng055.resize(raw,32);JSONObject s=ArtifactReceipt068.spec(id("a"),id("b"),id("c"),"Input.png",ArtifactPhoto.sha(raw),"Output.png",ArtifactPhoto.sha(derived.data),derived.data.length,derived.tw,derived.th);
   ArtifactReceipt068.prepare(st,s);ArtifactReceipt068.beginWrite(st,s);
   if(mode.equals("crash-after")){File stage=new File(root,".temp-output");write(stage,derived.data);Files.createLink(output.toPath(),stage.toPath());check(stage.delete(),"stage removed");}
   System.out.println("NATIVE RECEIPT MARKED WRITING; ABRUPT EXIT "+mode);System.out.flush();System.exit(73);
  }
  JSONObject row=ArtifactReceipt068.load(st),s=row.getJSONObject("spec");check("writing".equals(row.optString("phase")),"durable writing claim");if(mode.equals("recover-source-changed"))write(source,"changed original".getBytes(StandardCharsets.UTF_8));byte[] original=read(source);long before=output.exists()?output.lastModified():-1;
  if(mode.equals("recover-mismatch"))write(output,"other existing bytes".getBytes(StandardCharsets.UTF_8));byte[] outBefore=output.exists()?read(output):null;
  JSONObject result=ArtifactReceipt068.verify(st,s,()->inspect(root,s),true);
  if(mode.equals("recover-after")){check("verified".equals(result.optString("phase"))&&result.optBoolean("recovered"),"verified recovery");check(output.lastModified()==before&&Arrays.equals(read(output),outBefore),"no rewrite");}
  else{check("blocked".equals(result.optString("phase")),"unconfirmed output blocked");if(mode.equals("recover-mismatch")||mode.equals("recover-source-changed"))check(Arrays.equals(read(output),outBefore),"mismatched scope/output bytes preserved");else check(!output.exists(),"never recreated");}
  check(Arrays.equals(read(source),original),"source unchanged");try{ArtifactReceipt068.beginWrite(st,s);throw new AssertionError("duplicate write claim");}catch(IOException expected){}
  System.out.println("PASS native "+mode+": exact existing byte+decoded dimension verification or hold, no duplicate write or source change, receipt bytes "+st.load().getBytes(StandardCharsets.UTF_8).length);
 }
}
