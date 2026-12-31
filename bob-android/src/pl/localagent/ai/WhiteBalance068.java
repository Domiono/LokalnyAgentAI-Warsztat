package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class WhiteBalance068{
 static final String BAD="Nie przygotowałem kopii. Wskaż matowy neutralny (szary lub biały) fragment bez prześwietleń, np. Popraw balans bieli w zdjęciu foto.png według neutralnego obszaru x 20 y 30 szerokość 40 wysokość 40. Współrzędne od zera, lewy górny róg. Obsługuję kolorowy, nieprzezroczysty PNG do 1024 px na bok.";
 static final Pattern P=Pattern.compile("(?iu)\\s*(?:popraw|ustaw|skoryguj|wyrównaj|wyrownaj)\\s+balans bieli\\s+(?:w|na)\\s+(?:(?:zdjęciu|zdjeciu|teksturze|pliku)\\s+)?([A-Za-z0-9_./-]{1,160}\\.png)\\s+(?:według|wedlug|na podstawie)\\s+(?:neutralnego|szarego|białego|bialego)\\s+obszaru\\s+x\\s*(\\d{1,4})\\s+y\\s*(\\d{1,4})\\s+(?:szerokość|szerokosc)\\s*(\\d{1,4})\\s+(?:wysokość|wysokosc)\\s*(\\d{1,4})[.!?]?\\s*");
 static final Pattern ASK=Pattern.compile("(?iu)\\s*(?:popraw|ustaw|skoryguj|wyrównaj|wyrownaj)\\s+balans bieli\\s+(?:w|na)\\s+(?:(?:zdjęciu|zdjeciu|teksturze|pliku)\\s+)?([A-Za-z0-9_./-]{1,160}\\.png)[.!?]?\\s*");
 static class Cmd{String path;int[] box;}
 static Cmd request(String text){Matcher m=P.matcher(text);if(!m.matches()){m=ASK.matcher(text);if(!m.matches())return null;Cmd pending=new Cmd();pending.path=m.group(1);pending.box=new int[4];return pending;}Cmd c=new Cmd();c.path=m.group(1);c.box=new int[4];for(int i=0;i<4;i++)c.box[i]=Integer.parseInt(m.group(i+2));return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double lum(double[] a){return .2126*a[0]+.7152*a[1]+.0722*a[2];}
 static double spread(double[] a){return (Math.max(a[0],Math.max(a[1],a[2]))-Math.min(a[0],Math.min(a[1],a[2])))/lum(a);}
 static double[] sample(int w,int h,int c,byte[] p,int[] box)throws IOException{
  int x=box[0],y=box[1],b=box[2],d=box[3];need(x>=0&&y>=0&&b>=8&&d>=8&&b<=w-x&&d<=h-y);
  double[] sums=new double[3],lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={0,0,0},s=new double[3];
  for(int yy=y;yy<y+d;yy++)for(int xx=x;xx<x+b;xx++){int i=(yy*w+xx)*c;for(int k=0;k<3;k++){s[k]=TextureLight068.linear(p[i+k]);need(s[k]>=.025&&s[k]<=.90);}double l=lum(s);
  for(int k=0;k<3;k++){sums[k]+=s[k];double ratio=s[k]/l;lo[k]=Math.min(lo[k],ratio);hi[k]=Math.max(hi[k],ratio);}}
  for(int k=0;k<3;k++){need(hi[k]-lo[k]<=.12);sums[k]/=b*d;}return sums;
 }
 static class Result{byte[] data;int w,h;double before,after;}
 static Result convert(byte[] raw,int[] box)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);int w=d.w,h=d.h,c=d.ch;need((c==3||c==4)&&d.zero==0&&d.partial==0&&w>=32&&w<=1024&&h>=32&&h<=1024);
  double[] a=sample(w,h,c,d.pixels,box),gain=new double[3],s=new double[3];double level=lum(a),b=spread(a);need(b>=.08);
  for(int k=0;k<3;k++){gain[k]=level/a[k];need(gain[k]>=.55&&gain[k]<=1.8);}
  byte[] out=d.pixels.clone();int clipped=0;
  for(int i=0;i<out.length;i+=c){for(int k=0;k<3;k++)s[k]=TextureLight068.linear(d.pixels[i+k])*gain[k];double mx=Math.max(s[0],Math.max(s[1],s[2]));if(mx>1){clipped++;for(int k=0;k<3;k++)s[k]/=mx;}for(int k=0;k<3;k++)out[i+k]=TextureLight068.encode(s[k]);}
  need(clipped<=w*h*.02);double after=spread(sample(w,h,c,out,box));need(after<=Math.min(.03,b*.15));
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream t=new DataOutputStream(header)){t.writeInt(w);t.writeInt(h);t.write(new byte[]{8,(byte)(c==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(out,y*w*c,w*c);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(bytes)){o.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(o,"IHDR",header.toByteArray());TrimPng056.chunk(o,"IDAT",compressed.toByteArray());TrimPng056.chunk(o,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);need(check.w==w&&check.h==h&&check.ch==c&&Arrays.equals(check.pixels,out));
  Result r=new Result();r.data=result;r.w=w;r.h=h;r.before=b;r.after=after;return r;
 }
 static String answer(Result r){return String.format(Locale.ROOT,"Skorygowałem balans bieli w kopii PNG %d × %d. Odchylenie barwy wskazanego neutralnego obszaru spadło o %.0f%%. Oryginał bez zmian. Zakładam neutralność wskazanego fragmentu i jednolitą barwę oświetlenia (sRGB); to korekta szacunkowa, nie odzysk utraconych kolorów ani kolorów w prześwietleniach.",r.w,r.h,100*(1-r.after/r.before));}
}
