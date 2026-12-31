package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class TextureLight068{
 static final String BAD="Nie przygotowałem kopii. Wybierz jedno nieprzezroczyste zdjęcie tekstury PNG, 64–1024 px na bok. Potrzebuję materiału o podobnym kolorze na całym zdjęciu. Nie odtwarzam utraconych szczegółów ani prawdziwego albedo.";
 static final Pattern P=Pattern.compile("(?iu)\\s*(?:wyrównaj|wyrownaj|usuń|usun|zmniejsz|popraw)\\s+(?:(?:nierówne|nierowne|wypalone|nierównomierne|nierownomierne)\\s+)?(?:oświetlenie|oswietlenie|światło|swiatlo|cienie)\\s+(?:z|na|w)\\s+(?:(?:zdjęciu|zdjeciu|zdjęcia|zdjecia)\\s+)?(?:tekstury\\s+)?(?:pliku\\s+)?([A-Za-z0-9_./-]{1,160}\\.png)[.!?]?\\s*");
 static String request(String text){Matcher m=P.matcher(text);return m.matches()?m.group(1):null;}
 static final int G=8;static final double[] LUT=new double[256];static{for(int i=0;i<256;i++){double v=i/255.;LUT[i]=v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);}}
 static double linear(byte b){return LUT[b&255];}
 static byte encode(double v){v=Math.max(0,Math.min(1,v));return (byte)Math.max(0,Math.min(255,(int)Math.floor(255*(v<=.0031308?12.92*v:1.055*Math.pow(v,1/2.4)-.055)+.5)));}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double[] grid(int w,int h,int c,byte[] p)throws IOException{
  double[] s=new double[G*G];int[] n=new int[G*G];int dark=0;
  for(int y=0;y<h;y++){int gy=y*G/h;for(int x=0;x<w;x++){
   int i=(y*w+x)*c,j=gy*G+x*G/w;double lum=c==1?linear(p[i]):.2126*linear(p[i])+.7152*linear(p[i+1])+.0722*linear(p[i+2]);if(lum<.004)dark++;s[j]+=Math.log(Math.max(.004,lum));n[j]++;
  }}
  need(dark<=w*h*.1);for(int i=0;i<s.length;i++)s[i]/=n[i];return s;
 }
 static double spread(double[] a){double lo=Double.POSITIVE_INFINITY,hi=Double.NEGATIVE_INFINITY;for(double v:a){lo=Math.min(lo,v);hi=Math.max(hi,v);}return hi-lo;}
 static double center(int g,int n){int lo=(g*n+G-1)/G,hi=((g+1)*n+G-1)/G;return (lo+hi-1)/2.;}
 static double[][] axis(int n){double[] center=new double[G];for(int i=0;i<G;i++)center[i]=center(i,n);double[][] out=new double[n][2];int i=0;for(int v=0;v<n;v++){while(i<G-2&&v>center[i+1])i++;out[v][0]=i;out[v][1]=(v-center[i])/(center[i+1]-center[i]);}return out;}
 static class Result{byte[] data;int w,h;double before,after;}
 static Result convert(byte[] raw)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);int w=d.w,h=d.h,c=d.ch;need((c==1||c==3||c==4)&&d.zero==0&&d.partial==0&&w>=64&&w<=1024&&h>=64&&h<=1024);
  double[] initial=grid(w,h,c,d.pixels),ordered=initial.clone();Arrays.sort(ordered);double ref=(ordered[31]+ordered[32])/2,b=spread(initial);need(b>=.12&&b<=1.65);
  for(int y=0;y<G;y++)for(int x=0;x<G;x++){int i=y*G+x;if(x<G-1)need(Math.abs(initial[i]-initial[i+1])<=.55);if(y<G-1)need(Math.abs(initial[i]-initial[i+G])<=.55);}
  double[][] xs=axis(w),ys=axis(h);byte[] out=d.pixels.clone();int clipped=0,channels=c==1?1:3;
  for(int y=0;y<h;y++){int a=(int)ys[y][0];double v=ys[y][1];for(int x=0;x<w;x++){int z=(int)xs[x][0];double u=xs[x][1],field=(initial[a*G+z]*(1-u)+initial[a*G+z+1]*u)*(1-v)+(initial[(a+1)*G+z]*(1-u)+initial[(a+1)*G+z+1]*u)*v;
   double gain=Math.max(.5,Math.min(2.,Math.exp(ref-field)));int i=(y*w+x)*c;double mx=0;for(int k=0;k<channels;k++)mx=Math.max(mx,linear(d.pixels[i+k]));if(gain*mx>1){clipped++;gain=Math.min(gain,1/mx);}for(int k=0;k<channels;k++)out[i+k]=encode(linear(d.pixels[i+k])*gain);
  }}
  need(clipped<=w*h*.02);double after=spread(grid(w,h,c,out));need(after<=b*.8);
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream t=new DataOutputStream(header)){t.writeInt(w);t.writeInt(h);t.write(new byte[]{8,(byte)(c==1?0:c==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(out,y*w*c,w*c);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(bytes)){o.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(o,"IHDR",header.toByteArray());TrimPng056.chunk(o,"IDAT",compressed.toByteArray());TrimPng056.chunk(o,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);need(check.w==w&&check.h==h&&check.ch==c&&Arrays.equals(check.pixels,out));
  Result r=new Result();r.data=result;r.w=w;r.h=h;r.before=b;r.after=after;return r;
 }
 static String answer(Result r){return String.format(Locale.ROOT,"Wyrównałem nierówne oświetlenie w kopii PNG %d × %d. Różnica jasności dużych obszarów (logarytmiczna) spadła o %.0f%%. Zachowałem rozmiar i w przybliżeniu proporcje barw; oryginał bez zmian. To szacunkowa korekta cieni na podobnym materiale, nie odzysk prawdziwego albedo ani nowych szczegółów; duże rzeczywiste różnice barwy mogą osłabnąć. Nie stosuj do map normalnych.",r.w,r.h,100*(1-r.after/r.before));}
}
