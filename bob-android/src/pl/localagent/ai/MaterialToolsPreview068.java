package pl.localagent.ai;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import java.io.*;
import java.util.Arrays;
/** A screen-sized display only; original map is never rewritten or exported from preview. */
final class MaterialToolsPreview068{
 static BitmapFactory.Options options(int w,int h)throws IOException{
  int sample=PreviewBudget059.sampleSize(w,h);
  if(sample==0)throw new IOException("Nieprawidłowy wymiar podglądu mapy.");
  BitmapFactory.Options o=new BitmapFactory.Options();o.inSampleSize=sample;o.inScaled=false;o.inPreferredConfig=Bitmap.Config.ARGB_8888;return o;
 }
 static Bitmap checked(Bitmap bitmap)throws IOException{
  if(bitmap==null)throw new IOException("Nie odczytano podglądu mapy.");
  if(bitmap.getAllocationByteCount()>PreviewBudget059.EDGE*PreviewBudget059.EDGE*4){bitmap.recycle();throw new IOException("Podgląd mapy zbyt duży.");}
  return bitmap;
 }
 static Bitmap decode(File file)throws IOException{
  if(file==null||!Arrays.asList(PbrVerify054.NAMES).contains(file.getName()))throw new IOException("Mapa niedostępna.");
  // Android's private directory legitimately has a system path alias.
  // Match existing PbrVerify054 policy: canonical parent, never a linked map.
  File path=new File(file.getParentFile().getCanonicalFile(),file.getName());
  if(!path.isFile()||path.length()<24||path.length()>PbrVerify054.CAP||!path.getCanonicalFile().equals(path))throw new IOException("Mapa niedostępna.");
  BitmapFactory.Options bounds=new BitmapFactory.Options();bounds.inJustDecodeBounds=true;BitmapFactory.decodeFile(path.getAbsolutePath(),bounds);
  return checked(BitmapFactory.decodeFile(path.getAbsolutePath(),options(bounds.outWidth,bounds.outHeight)));
 }
 static Bitmap decode(byte[] raw)throws IOException{
  if(raw==null||raw.length<24||raw.length>PbrVerify054.CAP)throw new IOException("Nieprawidłowy podgląd mapy.");
  BitmapFactory.Options bounds=new BitmapFactory.Options();bounds.inJustDecodeBounds=true;BitmapFactory.decodeByteArray(raw,0,raw.length,bounds);
  return checked(BitmapFactory.decodeByteArray(raw,0,raw.length,options(bounds.outWidth,bounds.outHeight)));
 }
}
