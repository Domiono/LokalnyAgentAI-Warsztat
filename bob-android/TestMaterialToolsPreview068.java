package pl.localagent.ai;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
public final class TestMaterialToolsPreview068{
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  check(args.length==1&&args[0].startsWith("/data/local/tmp/bob-materialpreview068-"),"disposable test root");
  File dir=new File(args[0]);dir.mkdirs();File map=new File(dir,"basecolor.png");
  byte[] pixels=new byte[1024*1024*3];for(int i=0;i<pixels.length;i++)pixels[i]=(byte)(i%239);
  byte[] original=MaterialEngine.png(1024,pixels,3);try(FileOutputStream out=new FileOutputStream(map)){out.write(original);out.getFD().sync();}
  Bitmap before=BitmapFactory.decodeByteArray(original,0,original.length);
  check(before!=null&&before.getWidth()==1024&&before.getHeight()==1024,"old actual full decode");
  int oldBytes=before.getAllocationByteCount();before.recycle();
  Bitmap after=MaterialToolsPreview068.decode(original);
  int newBytes=after.getAllocationByteCount();check(after.getWidth()==512&&after.getHeight()==512&&oldBytes>=4*newBytes,"actual sampled bitmap bytes");
  after.recycle();Bitmap reopened=MaterialToolsPreview068.decode(map);
  check(reopened.getAllocationByteCount()==newBytes&&reopened.getWidth()==512,"reopen exact same sampled bitmap allocation");reopened.recycle();
  check(Arrays.equals(original,Files.readAllBytes(map.toPath())),"original PNG byte identical");
  System.out.println("Actual bitmap allocation full="+oldBytes+" sampled="+newBytes+" original SHA="+ArtifactPhoto.sha(original));
  System.out.println("PASS native material tools preview allocation and original bytes.");
 }
}
