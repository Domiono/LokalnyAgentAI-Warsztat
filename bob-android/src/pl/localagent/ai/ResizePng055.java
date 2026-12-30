package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
import android.graphics.Bitmap;
/** Read-only source; deterministic bounded box resampling to a distinct PNG. */
final class ResizePng055 {
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:zmniejsz|przeskaluj)\\s+(?:obraz|teksturę|teksture|png)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+do\\s+([0-9]{1,4})\\s*(?:px|pikseli)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static final class Result{final byte[] data;final int w,h,tw,th;Result(byte[] a,int b,int c,int d,int e){data=a;w=b;h=c;tw=d;th=e;}}
 static Result resize(byte[] raw,int size)throws IOException{
  if(size<16||size>1024)throw new IOException("Rozmiar 16–1024 px.");
  Bitmap source=ImagePalette055.decodeOpaque(raw),output=null,verify=null;
  try{
   int w=source.getWidth(),h=source.getHeight(),longest=Math.max(w,h);
   if(longest<=size)throw new IOException("Obraz już ma nie większy wymiar.");
   int tw=Math.max(1,(w*size+longest/2)/longest),th=Math.max(1,(h*size+longest/2)/longest);
   if(Math.min(tw,th)<16)throw new IOException("Krótszy bok spadłby poniżej 16 px.");
   int[] row=new int[w],pixels=new int[tw*th];
   for(int y=0;y<th;y++){
    int y0=y*h/th,y1=(y+1)*h/th;int[] r=new int[tw],g=new int[tw],b=new int[tw];
    for(int yy=y0;yy<y1;yy++){source.getPixels(row,0,w,0,yy,w,1);
     for(int x=0;x<tw;x++){int x0=x*w/tw,x1=(x+1)*w/tw;for(int xx=x0;xx<x1;xx++){int c=row[xx];r[x]+=(c>>>16)&255;g[x]+=(c>>>8)&255;b[x]+=c&255;}}
    }
    for(int x=0;x<tw;x++){int n=((x+1)*w/tw-x*w/tw)*(y1-y0);pixels[y*tw+x]=0xff000000|((r[x]+n/2)/n<<16)|((g[x]+n/2)/n<<8)|((b[x]+n/2)/n);}
   }
   output=Bitmap.createBitmap(pixels,tw,th,Bitmap.Config.ARGB_8888);output.setHasAlpha(false);ByteArrayOutputStream data=new ByteArrayOutputStream();if(!output.compress(Bitmap.CompressFormat.PNG,100,data))throw new IOException("Nie zapisano PNG.");
   byte[] result=data.toByteArray();verify=ImagePalette055.decodeOpaque(result);
   if(verify.getWidth()!=tw||verify.getHeight()!=th)throw new IOException("Niezgodny rozmiar.");
   int[] checked=new int[tw];for(int y=0;y<th;y++){verify.getPixels(checked,0,tw,0,y,tw,1);for(int x=0;x<tw;x++)if(checked[x]!=pixels[y*tw+x])throw new IOException("Niezgodne piksele.");}
   return new Result(result,w,h,tw,th);
  }finally{source.recycle();if(output!=null)output.recycle();if(verify!=null)verify.recycle();}
 }
}
