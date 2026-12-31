package pl.localagent.ai;
import java.nio.*;
import java.util.*;
import java.util.regex.*;
final class WebpStreamReference069{
 static final int LIMIT=8*1024*1024;
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:metadane|wymiary|rozmiar)\\s+WebP\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.webp)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static boolean tag(byte[] b,int at,String t){return WavCheck055.tag(b,at,t);}
 static int u24(byte[] b,int p){return (b[p]&255)|(b[p+1]&255)<<8|(b[p+2]&255)<<16;}
 static String report(byte[] b){
  if(b.length<20||b.length>LIMIT||!tag(b,0,"RIFF")||!tag(b,8,"WEBP")||WavCheck055.u32(b,4)+8!=b.length)throw new IllegalArgumentException("RIFF");
  int pos=12,cw=0,ch=0,w=0,h=0,frames=0,anim=0,chunks=0;boolean alpha=false,animated=false,hasImage=false;String mode="";
  while(pos<b.length){if(pos+8>b.length||chunks>=256)throw new IllegalArgumentException("chunk");int at=pos;long n=WavCheck055.u32(b,pos+4);int start=pos+8;long end=start+n,next=end+(n&1);if(next>b.length||(n&1)==1&&b[(int)end]!=0)throw new IllegalArgumentException("length");pos=(int)next;chunks++;
   if(tag(b,at,"VP8X")){if(chunks!=1||n!=10||(b[start]&0xc1)!=0||b[start+1]!=0||b[start+2]!=0||b[start+3]!=0)throw new IllegalArgumentException("VP8X");int flag=b[start]&255;alpha=(flag&16)!=0;animated=(flag&2)!=0;cw=u24(b,start+4)+1;ch=u24(b,start+7)+1;}
   else if(tag(b,at,"VP8 ")||tag(b,at,"VP8L")){if(hasImage||animated)throw new IllegalArgumentException("image");
    if(tag(b,at,"VP8 ")){if(n<10||(b[start]&1)!=0||(b[start+3]&255)!=0x9d||b[start+4]!=1||b[start+5]!=0x2a)throw new IllegalArgumentException("VP8");w=WavCheck055.u16(b,start+6)&0x3fff;h=WavCheck055.u16(b,start+8)&0x3fff;mode="stratny";}
    else{if(n<5||(b[start]&255)!=0x2f)throw new IllegalArgumentException("VP8L");long v=WavCheck055.u32(b,start+1);if(v>>29!=0)throw new IllegalArgumentException("VP8L version");w=(int)(v&0x3fff)+1;h=(int)((v>>14)&0x3fff)+1;if(cw==0)alpha=(v&(1L<<28))!=0;mode="bezstratny";}
    if(w==0||h==0)throw new IllegalArgumentException("size");hasImage=true;
   }else if(tag(b,at,"ANIM")){if(!animated||n!=6||anim!=0)throw new IllegalArgumentException("ANIM");anim=1;}
   else if(tag(b,at,"ANMF")){if(!animated||anim==0||n<16)throw new IllegalArgumentException("ANMF");frames++;}
  }
  if(animated){if(cw==0||anim==0||frames==0)throw new IllegalArgumentException("animation");w=cw;h=ch;mode="animowany";}
  else if(!hasImage||cw!=0&&(cw!=w||ch!=h))throw new IllegalArgumentException("canvas");
  if((long)w*h>0xffffffffL)throw new IllegalArgumentException("canvas");
  return "WebP: "+w+" × "+h+" pikseli; tryb "+mode+"; flaga alfa: "+(alpha?"tak":"nie")+"; deklarowane klatki ANMF: "+frames+". Szacunek jednego płótna RGBA8: "+String.format(Locale.ROOT,"%.2f",(long)w*h*4/1048576.0)+" MiB.\nTylko nagłówki RIFF/WebP; bez dekodowania pikseli, sprawdzania przezroczystości, poprawności strumienia i wydajności GPU. Plik bez zmian.";
 }
}
