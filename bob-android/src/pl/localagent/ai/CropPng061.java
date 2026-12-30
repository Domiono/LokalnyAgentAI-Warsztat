package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class CropPng061{
 static final String BAD="Nie przygotowałem kopii. Prostokąt musi mieścić się w obrazie PNG 8-bit RGB/RGBA bez przeplotu, maks. 1 megapiksel.";
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:wytnij|przytnij)\\s+(?:fragment|obszar)\\s+(?:obrazu\\s+)?(?:w\\s+)?(?:z\\s+)?pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+x\\s*(\\d{1,5})\\s+y\\s*(\\d{1,5})\\s+szeroko(?:ść|sc)\\s*(\\d{1,5})\\s+wysoko(?:ść|sc)\\s*(\\d{1,5})(?:\\s*px)?[?!]?").matcher(text.trim());
  return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4),m.group(5)}:null;
 }
 static final class Result{
  final byte[] data;final int w,h,tw,th,x,y,ch;
  Result(byte[] data,int w,int h,int tw,int th,int x,int y,int ch){this.data=data;this.w=w;this.h=h;this.tw=tw;this.th=th;this.x=x;this.y=y;this.ch=ch;}
  String answer(){return "Wyciąłem osobny fragment PNG "+w+" × "+h+" → "+tw+" × "+th+"; x "+x+", y "+y+" od lewego górnego rogu (od zera). Zachowałem dokładne próbki "+(ch==3?"RGB":"RGBA")+"; bez skalowania, metadane PNG pominięte. Oryginał bez zmian. Zapisz kopię poniżej.";}
 }
 static Result crop(byte[] raw,int x,int y,int tw,int th)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);
  if((d.ch!=3&&d.ch!=4)||x<0||y<0||tw<1||th<1||(long)x+tw>d.w||(long)y+th>d.h)throw new IOException(BAD);
  byte[] expected=new byte[tw*th*d.ch];for(int j=0;j<th;j++)System.arraycopy(d.pixels,((y+j)*d.w+x)*d.ch,expected,j*tw*d.ch,tw*d.ch);
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(tw);b.writeInt(th);b.write(new byte[]{8,(byte)(d.ch==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int j=0;j<th;j++){z.write(0);z.write(expected,j*tw*d.ch,tw*d.ch);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(out,"IHDR",header.toByteArray());TrimPng056.chunk(out,"IDAT",compressed.toByteArray());TrimPng056.chunk(out,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);
  if(check.w!=tw||check.h!=th||check.ch!=d.ch||!Arrays.equals(check.pixels,expected))throw new IOException(BAD);
  return new Result(result,d.w,d.h,tw,th,x,y,d.ch);
 }
}
