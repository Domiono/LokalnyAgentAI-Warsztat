package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.CRC32;
import java.nio.*;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
/** Bounded, opaque PNG palette sampling, no model. */
final class ImagePalette055 {
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:pokaż|pokaz|podaj|sprawdź|sprawdz)\\s+(?:dominujące|dominujace)\\s+kolory\\s+(?:obrazu|tekstury|png)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;
 }
 static Bitmap decodeOpaque(byte[] raw)throws IOException{
  if(raw.length<33||raw.length>8*1024*1024)throw new IOException("PNG za duży.");
  long[] dims=PngInfo052.dimensions(Arrays.copyOf(raw,33));int w=(int)dims[0],h=(int)dims[1];
  if(w<16||h<16||w>2048||h>2048||dims[2]!=8||!Arrays.asList(0,2,4,6).contains((int)dims[3])||raw[28]!=0)throw new IOException("Nieobsługiwany format PNG.");
  int pos=8;boolean ended=false,hasIdat=false;
  while(pos+12<=raw.length){
   long n=Integer.toUnsignedLong(ByteBuffer.wrap(raw,pos,4).getInt());long end=(long)pos+12+n;if(end>raw.length)throw new IOException("Niepoprawny PNG.");
   String kind=new String(raw,pos+4,4,java.nio.charset.StandardCharsets.US_ASCII);CRC32 crc=new CRC32();crc.update(raw,pos+4,4+(int)n);if(crc.getValue()!=Integer.toUnsignedLong(ByteBuffer.wrap(raw,(int)end-4,4).getInt()))throw new IOException("CRC PNG.");
   if(kind.equals("tRNS"))throw new IOException("Przezroczystość.");
   if(kind.equals("IDAT"))hasIdat=true;
   pos=(int)end;if(kind.equals("IEND")){ended=n==0;break;}
  }
  if(!ended||!hasIdat||pos!=raw.length)throw new IOException("Niepełny PNG.");
  BitmapFactory.Options opts=new BitmapFactory.Options();opts.inPreferredConfig=Bitmap.Config.ARGB_8888;opts.inScaled=false;
  Bitmap bitmap=BitmapFactory.decodeByteArray(raw,0,raw.length,opts);if(bitmap==null)throw new IOException("Brak obrazu.");
  try{
   if(bitmap.getWidth()!=w||bitmap.getHeight()!=h)throw new IOException("Niezgodny rozmiar.");
   int[] row=new int[w];for(int y=0;y<h;y++){bitmap.getPixels(row,0,w,0,y,w,1);for(int c:row)if((c>>>24)!=255)throw new IOException("Przezroczystość.");}
   return bitmap;
  }catch(Exception e){bitmap.recycle();throw new IOException("Nie potwierdzono nieprzezroczystego PNG.",e);}
 }
 static String palette(byte[] raw)throws IOException{
  Bitmap bitmap=decodeOpaque(raw);int w=bitmap.getWidth(),h=bitmap.getHeight();
  try{
   int nx=Math.min(w,64),ny=Math.min(h,64),total=nx*ny;int[][] bins=new int[4096][4];int[] row=new int[w];
   int j=0;
   for(int y=0;y<h;y++){
    bitmap.getPixels(row,0,w,0,y,w,1);
    if(j>=ny||y!=(2*j+1)*h/(2*ny))continue;
    for(int i=0;i<nx;i++){int c=row[(2*i+1)*w/(2*nx)],r=(c>>>16)&255,g=(c>>>8)&255,b=c&255;int[] v=bins[((r>>4)<<8)|((g>>4)<<4)|(b>>4)];v[0]++;v[1]+=r;v[2]+=g;v[3]+=b;}j++;
   }
   List<Integer> ids=new ArrayList<>();for(int i=0;i<bins.length;i++)if(bins[i][0]>0)ids.add(i);
   ids.sort((a,b)->{int cmp=Integer.compare(bins[b][0],bins[a][0]);return cmp==0?Integer.compare(a,b):cmp;});
   StringBuilder out=new StringBuilder("Dominujące kolory PNG ("+w+" × "+h+", próbki "+total+"):");
   for(int id:ids.subList(0,Math.min(ids.size(),5))){int[] v=bins[id];int n=v[0],tenths=(n*1000+total/2)/total;out.append("\n• ").append(String.format(Locale.ROOT,"#%02X%02X%02X",(v[1]+n/2)/n,(v[2]+n/2)/n,(v[3]+n/2)/n)).append(" — ").append(tenths/10).append(",").append(tenths%10).append("% próbek");}
   return out.append("\nTo przybliżona paleta próbkowanych kolorów z grupowaniem po 16 odcieni na kanał, nie pełna analiza obrazu. Plik bez zmian.").toString();
  }finally{bitmap.recycle();}
 }
}
