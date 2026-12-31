package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import android.graphics.Bitmap;
/** Exact opaque same-size pixel comparison and red-channel difference mask. */
final class ImageDiff055 {
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+obrazy\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+(?:i|oraz)\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static final class Result{final byte[] data;final String text;Result(byte[] a,String t){data=a;text=t;}}
 // Optional local measurement hook; no retained bitmap references or UI use.
 interface Allocation{void sample(String phase,long bitmapBytes,long arrayBytes);}
 static void sample(Allocation out,String phase,long arrayBytes,Bitmap... bitmaps){
  if(out==null)return;long total=0;for(Bitmap b:bitmaps)if(b!=null&&!b.isRecycled())total+=b.getAllocationByteCount();out.sample(phase,total,arrayBytes);
 }
 static Result compare(byte[] raw1,byte[] raw2)throws IOException{return compare(raw1,raw2,null);}
 static Result compare(byte[] raw1,byte[] raw2,Allocation measurement)throws IOException{
  Bitmap a=null,b=null,mask=null,verify=null;
  try{
   // Only reject impossible dimensions before allocating the full decoded inputs.
   if(raw1.length<33||raw2.length<33||raw1.length>8*1024*1024||raw2.length>8*1024*1024)throw new IOException("PNG za duży.");
   long[] first=PngInfo052.dimensions(Arrays.copyOf(raw1,33)),second=PngInfo052.dimensions(Arrays.copyOf(raw2,33));
   if(first[0]!=second[0]||first[1]!=second[1]||first[0]*first[1]>1024L*1024)throw new IOException("Różne wymiary lub limit 1 megapiksela.");
   a=ImagePalette055.decodeOpaque(raw1);b=ImagePalette055.decodeOpaque(raw2);
   int w=a.getWidth(),h=a.getHeight(),n=w*h;
   if(w!=b.getWidth()||h!=b.getHeight()||n>1024*1024)throw new IOException("Różne wymiary lub limit 1 megapiksela.");
   int[] ra=new int[w],rb=new int[w],pixels=new int[w];
   mask=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888);mask.setHasAlpha(false);
   sample(measurement,"compare",4L*(ra.length+rb.length+pixels.length),a,b,mask);
   int changed=0,peak=0;long sum=0;
   for(int y=0;y<h;y++){a.getPixels(ra,0,w,0,y,w,1);b.getPixels(rb,0,w,0,y,w,1);
    for(int x=0;x<w;x++){int ca=ra[x],cb=rb[x];int r=Math.abs(((ca>>>16)&255)-((cb>>>16)&255)),g=Math.abs(((ca>>>8)&255)-((cb>>>8)&255)),bl=Math.abs((ca&255)-(cb&255));int d=Math.max(r,Math.max(g,bl));pixels[x]=0xff000000|(d<<16);if(d>0)changed++;peak=Math.max(peak,d);sum+=(long)r+g+bl;}
    mask.setPixels(pixels,0,w,0,y,w,1);
    mask.getPixels(ra,0,w,0,y,w,1);if(!Arrays.equals(ra,pixels))throw new IOException("Niepotwierdzone piksele.");
   }
   a.recycle();a=null;b.recycle();b=null;
   sample(measurement,"encode",4L*(ra.length+rb.length+pixels.length),mask);
   ByteArrayOutputStream data=new ByteArrayOutputStream();if(!mask.compress(Bitmap.CompressFormat.PNG,100,data))throw new IOException("Nie zapisano maski.");
   byte[] result=data.toByteArray();verify=ImagePalette055.decodeOpaque(result);
   sample(measurement,"verify",4L*(ra.length+rb.length+pixels.length),mask,verify);
   if(verify.getWidth()!=w||verify.getHeight()!=h)throw new IOException("Niepotwierdzona mapa.");
   for(int y=0;y<h;y++){verify.getPixels(ra,0,w,0,y,w,1);mask.getPixels(pixels,0,w,0,y,w,1);for(int x=0;x<w;x++)if(ra[x]!=pixels[x])throw new IOException("Niepotwierdzone piksele.");}
   long tenths=(changed*1000L+n/2)/n,hundredths=(sum*100+(n*3L)/2)/(n*3L);
   String answer="Porównanie PNG "+w+" × "+h+": zmienione piksele "+changed+"/"+n+" ("+tenths/10+","+tenths%10+"%). Średnia różnica kanału RGB: "+hundredths/100+","+String.format(Locale.ROOT,"%02d",hundredths%100)+"/255; maksimum: "+peak+"/255.";
   return new Result(result,answer+"\nMapa różnic: czarny oznacza identyczny piksel, czerwony — wielkość największej różnicy kanału RGB. To porównanie pikseli, nie ocena jakości obrazu. Oryginały bez zmian.");
  }finally{if(a!=null)a.recycle();if(b!=null)b.recycle();if(mask!=null)mask.recycle();if(verify!=null)verify.recycle();}
 }
}
