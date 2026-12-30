package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
final class JpegInfo056{
 static final int LIMIT=1024*1024;
 static final Set<Integer> SOFS=new HashSet<>(Arrays.asList(0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf));
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:rozmiar|wymiary|metadane|orientację|orientacje)\\s+(?:zdjęcia|zdjecia|jpeg|jpg)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.(?:jpg|jpeg))[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static boolean exif(byte[] b){return b.length>=6&&b[0]==69&&b[1]==120&&b[2]==105&&b[3]==102&&b[4]==0&&b[5]==0;}
 static Integer orientation(byte[] data){
  if(!exif(data)||data.length<14)return null;
  ByteBuffer t=ByteBuffer.wrap(data,6,data.length-6).slice();
  if(t.get(0)==73&&t.get(1)==73)t.order(ByteOrder.LITTLE_ENDIAN);
  else if(t.get(0)==77&&t.get(1)==77)t.order(ByteOrder.BIG_ENDIAN);else return null;
  try{
   if(Short.toUnsignedInt(t.getShort(2))!=42)return null;
   long posLong=Integer.toUnsignedLong(t.getInt(4));if(posLong<8||posLong+2>t.capacity())return null;int pos=(int)posLong,n=Short.toUnsignedInt(t.getShort(pos));pos+=2;
   if(n>256||pos+12*n>t.capacity())return null;
   Integer found=null;
   for(int i=0;i<n;i++){int j=pos+i*12;if(Short.toUnsignedInt(t.getShort(j))!=274)continue;
    if(found!=null||Short.toUnsignedInt(t.getShort(j+2))!=3||t.getInt(j+4)!=1)return null;found=Short.toUnsignedInt(t.getShort(j+8));}
   return found!=null&&found>=1&&found<=8?found:null;
  }catch(RuntimeException e){return null;}
 }
 static final class Reader{
  final DataInputStream d;int total=0;Reader(InputStream in){d=new DataInputStream(in);}
  byte[] read(int n)throws IOException{if(total+n>LIMIT)throw new IOException("limit");byte[] b=new byte[n];d.readFully(b);total+=n;return b;}
  int one()throws IOException{return read(1)[0]&255;}
  int two()throws IOException{byte[] b=read(2);return (b[0]&255)*256+(b[1]&255);}
 }
 static final class Geometry{final int w,h,p,c,sof;final Integer ori;Geometry(int w,int h,int p,int c,int sof,Integer ori){this.w=w;this.h=h;this.p=p;this.c=c;this.sof=sof;this.ori=ori;}}
 static Geometry inspect(InputStream in)throws Exception{
  Reader r=new Reader(in);if(r.two()!=0xffd8)throw new IOException("signature");
  int w=0,h=0,p=0,c=0,sof=0,orientCount=0;Integer ori=null;
  for(int i=0;i<128;i++){
   if(r.one()!=255)throw new IOException("marker");int m=r.one();while(m==255)m=r.one();
   if(m==0||m==0xd8||m==0xd9||m==1||m>=0xd0&&m<=0xd7)throw new IOException("unexpected marker");
   int length=r.two();if(length<2)throw new IOException("length");byte[] seg=r.read(length-2);
   if(m==0xda){
    if(w==0||seg.length<6)throw new IOException("missing SOF/SOS");
    if(orientCount!=1)ori=null;return new Geometry(w,h,p,c,sof,ori);
   }
   if(SOFS.contains(m)){
    if(w!=0||seg.length<6)throw new IOException("SOF");p=seg[0]&255;h=(seg[1]&255)*256+(seg[2]&255);w=(seg[3]&255)*256+(seg[4]&255);c=seg[5]&255;sof=m;
    if(w==0||h==0||c<1||c>4||seg.length!=6+3*c||p<8||p>16)throw new IOException("dimensions");
   }
   if(m==0xe1&&exif(seg)){orientCount++;ori=orientation(seg);}
  }
  throw new IOException("segment limit");
 }
 static String report(InputStream in)throws Exception{Geometry g=inspect(in);int w=g.w,h=g.h,p=g.p,c=g.c,sof=g.sof;Integer ori=g.ori;String mode=sof==0xc0?"bazowy":sof==0xc2?"progresywny":"inny SOF";
    return "JPEG: "+w+" × "+h+" pikseli; "+p+" bit; kanały/składowe "+c+"; tryb "+mode+".\nOrientacja EXIF: "+(ori==null?"niepotwierdzona":ori)+(ori!=null&&ori>=5?" (po zastosowaniu orientacji "+h+" × "+w+")":"")+". Szacunek RGBA8: "+String.format(Locale.ROOT,"%.2f",(long)w*h*4/1048576.0)+" MiB.\nTylko nagłówki przed danymi obrazu; bez dekodowania, weryfikacji całego JPEG i bez odczytu innych danych EXIF.";
 }

}
