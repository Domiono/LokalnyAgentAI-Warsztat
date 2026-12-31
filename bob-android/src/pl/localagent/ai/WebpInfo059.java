package pl.localagent.ai;
import java.nio.*;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class WebpInfo059{
 static final int LIMIT=8*1024*1024;
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:metadane|wymiary|rozmiar)\\s+WebP\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.webp)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static boolean tag(byte[] b,int at,String t){return WavCheck055.tag(b,at,t);}
 static int u24(byte[] b,int p){return (b[p]&255)|(b[p+1]&255)<<8|(b[p+2]&255)<<16;}
 static String report(byte[] b){
  try{return report(new ByteArrayInputStream(b));}catch(IOException e){throw new IllegalArgumentException("RIFF",e);}
 }
 static String report(InputStream stream)throws IOException{
  byte[] head=new byte[12],chunk=new byte[8],prefix=new byte[10];WavCheck055.exact(stream,head,12);
  long size=WavCheck055.u32(head,4)+8;
  if(size<20||size>LIMIT||!tag(head,0,"RIFF")||!tag(head,8,"WEBP"))throw new IllegalArgumentException("RIFF");
  byte[] discard=new byte[(int)Math.min(65536,size-12)];
  long pos=12;int cw=0,ch=0,w=0,h=0,frames=0,anim=0,chunks=0;boolean alpha=false,animated=false,hasImage=false;String mode="";
  while(pos<size){
   if(pos+8>size||chunks>=256)throw new IllegalArgumentException("chunk");
   WavCheck055.exact(stream,chunk,8);long n=WavCheck055.u32(chunk,4);pos+=8+n+(n&1);chunks++;
   if(pos>size)throw new IllegalArgumentException("length");
   int used=0;
   if(tag(chunk,0,"VP8X")){
    if(chunks!=1||n!=10)throw new IllegalArgumentException("VP8X");WavCheck055.exact(stream,prefix,10);used=10;
    if((prefix[0]&0xc1)!=0||prefix[1]!=0||prefix[2]!=0||prefix[3]!=0)throw new IllegalArgumentException("VP8X");
    int flag=prefix[0]&255;alpha=(flag&16)!=0;animated=(flag&2)!=0;cw=u24(prefix,4)+1;ch=u24(prefix,7)+1;
   }else if(tag(chunk,0,"VP8 ")||tag(chunk,0,"VP8L")){
    if(hasImage||animated)throw new IllegalArgumentException("image");
    if(tag(chunk,0,"VP8 ")){
     if(n<10)throw new IllegalArgumentException("VP8");WavCheck055.exact(stream,prefix,10);used=10;
     if((prefix[0]&1)!=0||(prefix[3]&255)!=0x9d||prefix[4]!=1||prefix[5]!=0x2a)throw new IllegalArgumentException("VP8");
     w=WavCheck055.u16(prefix,6)&0x3fff;h=WavCheck055.u16(prefix,8)&0x3fff;mode="stratny";
    }else{
     if(n<5)throw new IllegalArgumentException("VP8L");WavCheck055.exact(stream,prefix,5);used=5;
     if((prefix[0]&255)!=0x2f)throw new IllegalArgumentException("VP8L");long v=WavCheck055.u32(prefix,1);
     if(v>>29!=0)throw new IllegalArgumentException("VP8L version");w=(int)(v&0x3fff)+1;h=(int)((v>>14)&0x3fff)+1;if(cw==0)alpha=(v&(1L<<28))!=0;mode="bezstratny";
    }
    if(w==0||h==0)throw new IllegalArgumentException("size");hasImage=true;
   }else if(tag(chunk,0,"ANIM")){if(!animated||n!=6||anim!=0)throw new IllegalArgumentException("ANIM");anim=1;}
   else if(tag(chunk,0,"ANMF")){if(!animated||anim==0||n<16)throw new IllegalArgumentException("ANMF");frames++;}
   // Real byte consumption, not size metadata/seek. Bounded reusable buffer.
   for(long remaining=n-used;remaining>0;){int count=(int)Math.min(remaining,discard.length);WavCheck055.exact(stream,discard,count);remaining-=count;}
   if((n&1)==1&&stream.read()!=0)throw new IllegalArgumentException("length");
  }
  if(stream.read()!=-1)throw new IllegalArgumentException("trailing");
  if(animated){if(cw==0||anim==0||frames==0)throw new IllegalArgumentException("animation");w=cw;h=ch;mode="animowany";}
  else if(!hasImage||cw!=0&&(cw!=w||ch!=h))throw new IllegalArgumentException("canvas");
  if((long)w*h>0xffffffffL)throw new IllegalArgumentException("canvas");
  return "WebP: "+w+" × "+h+" pikseli; tryb "+mode+"; flaga alfa: "+(alpha?"tak":"nie")+"; deklarowane klatki ANMF: "+frames+". Szacunek jednego płótna RGBA8: "+String.format(Locale.ROOT,"%.2f",(long)w*h*4/1048576.0)+" MiB.\nTylko nagłówki RIFF/WebP; bez dekodowania pikseli, sprawdzania przezroczystości, poprawności strumienia i wydajności GPU. Plik bez zmian.";
 }
}
