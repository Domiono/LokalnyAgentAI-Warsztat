package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class PhotoDenoise068{
 static final String BAD="Nie przygotowałem kopii. Wybierz jedno nieprzezroczyste zdjęcie PNG RGB/RGBA lub szarości, 64–1024 px na bok. Potrzebuję zauważalnego drobnego szumu; nie zamieniam dużych różnic obrazu na domniemany szum.";
 static final Pattern P=Pattern.compile("(?iu)(?:odszum|odszumij|usuń szum z|usun szum z|zmniejsz szum (?:na|w)|zredukuj szum (?:na|w))\\s+(?:(?:zdjęcie|zdjecie|zdjęcia|zdjecia|zdjęciu|zdjeciu|obraz|obrazu|obrazie|tekstury|teksturę|teksture|teksturze)\\s+)?(?:w\\s+pliku\\s+|z\\s+pliku\\s+|pliku\\s+)?([A-Za-z0-9_./-]{1,160}\\.png)[.!?]?");
 static String request(String text){Matcher m=P.matcher(text.trim());return m.matches()?m.group(1):null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int u(byte b){return b&255;}
 static double estimate(int w,int h,int ch,byte[] p)throws IOException{
  int C=ch==1?1:3;List<Integer> medians=new ArrayList<>();int[] vals=new int[768];
  for(int y0=0;y0<h;y0+=32)for(int x0=0;x0<w;x0+=32){
   int n=0;
   for(int y=Math.max(y0,1);y<Math.min(y0+32,h-1);y+=3)for(int x=Math.max(x0,1);x<Math.min(x0+32,w-1);x+=3){int i=(y*w+x)*ch;
    for(int c=0;c<C;c++){vals[n++]=Math.abs(u(p[i-ch+c])-2*u(p[i+c])+u(p[i+ch+c]));vals[n++]=Math.abs(u(p[i-w*ch+c])-2*u(p[i+c])+u(p[i+w*ch+c]));}
   }
   if(n>=12){Arrays.sort(vals,0,n);medians.add(vals[n/2]);}
  }
  need(medians.size()>=4);Collections.sort(medians);return medians.get(medians.size()/4)/1.652;
 }
 static byte[] pass(int w,int h,int ch,byte[] orig,byte[] src,int[] rw,boolean vertical){
  byte[] out=src.clone();int C=ch==1?1:3;int[] spatial={1,2,1};
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int i=(y*w+x)*ch,acc0=0,acc1=0,acc2=0,total=0;
   for(int k=-1;k<=1;k++){int q=vertical?(Math.max(0,Math.min(h-1,y+k))*w+x)*ch:(y*w+Math.max(0,Math.min(w-1,x+k)))*ch;
    int diff=C==1?Math.abs(u(orig[i])-u(orig[q])):(Math.abs(u(orig[i])-u(orig[q]))+Math.abs(u(orig[i+1])-u(orig[q+1]))+Math.abs(u(orig[i+2])-u(orig[q+2]))+1)/3;
    int weight=spatial[k+1]*rw[diff];total+=weight;acc0+=u(src[q])*weight;if(C==3){acc1+=u(src[q+1])*weight;acc2+=u(src[q+2])*weight;}
   }
   out[i]=(byte)((acc0+total/2)/total);if(C==3){out[i+1]=(byte)((acc1+total/2)/total);out[i+2]=(byte)((acc2+total/2)/total);}
  }return out;
 }
 static class Result{byte[] data;int w,h;double before,after;}
 static Result denoise(byte[] raw)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);int w=d.w,h=d.h,ch=d.ch;need((ch==1||ch==3||ch==4)&&d.zero==0&&d.partial==0&&w>=64&&w<=1024&&h>=64&&h<=1024);
  double sigma=estimate(w,h,ch,d.pixels);need(sigma>=2&&sigma<=35);
  int[] rw=new int[256];for(int i=0;i<256;i++){double f=i/(2.2*sigma);rw[i]=(int)Math.floor(256*Math.exp(-.5*f*f)+.5);}
  byte[] out=pass(w,h,ch,d.pixels,pass(w,h,ch,d.pixels,d.pixels,rw,false),rw,true);
  double after=estimate(w,h,ch,out);long diff=0;for(int i=0;i<out.length;i++)diff+=u(out[i])-u(d.pixels[i]);need(after<=sigma*.85&&Math.abs(diff)/(double)out.length<=1.5);
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream t=new DataOutputStream(header)){t.writeInt(w);t.writeInt(h);t.write(new byte[]{8,(byte)(ch==1?0:ch==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(out,y*w*ch,w*ch);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(bytes)){o.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(o,"IHDR",header.toByteArray());TrimPng056.chunk(o,"IDAT",compressed.toByteArray());TrimPng056.chunk(o,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);need(check.w==w&&check.h==h&&check.ch==ch&&Arrays.equals(check.pixels,out));
  Result r=new Result();r.data=result;r.w=w;r.h=h;r.before=sigma;r.after=after;return r;
 }
 static String answer(Result r){return String.format(Locale.ROOT,"Odszumiłem kopię zdjęcia PNG %d × %d, korzystając z lokalnego filtra zachowującego mocniejsze krawędzie. Szacunkowy drobny szum spadł o %.0f%%. Zachowano rozmiar i oryginał. To ograniczona korekta szumu, nie odtwarzanie utraconych szczegółów; drobna faktura też może osłabnąć.",r.w,r.h,100*(1-r.after/r.before));}
}
