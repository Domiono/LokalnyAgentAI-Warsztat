package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import android.graphics.Bitmap;
/** Exact opaque same-size pixel comparison and red-channel difference mask. */
final class ImageDiffReference069 {
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+obrazy\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+(?:i|oraz)\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static final class Result{final byte[] data;final String text;Result(byte[] a,String t){data=a;text=t;}}
 static Result compare(byte[] raw1,byte[] raw2,ImageDiff055.Allocation measurement)throws IOException{
  Bitmap a=null,b=null,mask=null,verify=null;
  try{
   a=ImagePalette055.decodeOpaque(raw1);b=ImagePalette055.decodeOpaque(raw2);
   int w=a.getWidth(),h=a.getHeight(),n=w*h;
   if(w!=b.getWidth()||h!=b.getHeight()||n>1024*1024)throw new IOException("Różne wymiary lub limit 1 megapiksela.");
   int[] ra=new int[w],rb=new int[w],pixels=new int[n];int changed=0,peak=0;long sum=0;
   for(int y=0;y<h;y++){a.getPixels(ra,0,w,0,y,w,1);b.getPixels(rb,0,w,0,y,w,1);
    for(int x=0;x<w;x++){int ca=ra[x],cb=rb[x];int r=Math.abs(((ca>>>16)&255)-((cb>>>16)&255)),g=Math.abs(((ca>>>8)&255)-((cb>>>8)&255)),bl=Math.abs((ca&255)-(cb&255));int d=Math.max(r,Math.max(g,bl));pixels[y*w+x]=0xff000000|(d<<16);if(d>0)changed++;peak=Math.max(peak,d);sum+=(long)r+g+bl;}
   }
   mask=Bitmap.createBitmap(pixels,w,h,Bitmap.Config.ARGB_8888);mask.setHasAlpha(false);ByteArrayOutputStream data=new ByteArrayOutputStream();if(!mask.compress(Bitmap.CompressFormat.PNG,100,data))throw new IOException("Nie zapisano maski.");
   byte[] result=data.toByteArray();verify=ImagePalette055.decodeOpaque(result);
   ImageDiff055.sample(measurement,"verify",4L*(ra.length+rb.length+pixels.length),a,b,mask,verify);
   if(verify.getWidth()!=w||verify.getHeight()!=h)throw new IOException("Niepotwierdzona mapa.");
   for(int y=0;y<h;y++){verify.getPixels(ra,0,w,0,y,w,1);for(int x=0;x<w;x++)if(ra[x]!=pixels[y*w+x])throw new IOException("Niepotwierdzone piksele.");}
   long tenths=(changed*1000L+n/2)/n,hundredths=(sum*100+(n*3L)/2)/(n*3L);
   String answer="Porównanie PNG "+w+" × "+h+": zmienione piksele "+changed+"/"+n+" ("+tenths/10+","+tenths%10+"%). Średnia różnica kanału RGB: "+hundredths/100+","+String.format(Locale.ROOT,"%02d",hundredths%100)+"/255; maksimum: "+peak+"/255.";
   return new Result(result,answer+"\nMapa różnic: czarny oznacza identyczny piksel, czerwony — wielkość największej różnicy kanału RGB. To porównanie pikseli, nie ocena jakości obrazu. Oryginały bez zmian.");
  }finally{if(a!=null)a.recycle();if(b!=null)b.recycle();if(mask!=null)mask.recycle();if(verify!=null)verify.recycle();}
 }
}
