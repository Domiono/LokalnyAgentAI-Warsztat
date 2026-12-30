package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.CRC32;
import java.nio.*;
/** PNG IHDR only: no image decoding, no runtime GPU-memory claim. */
final class PngInfo052{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:rozmiar|wymiary|pamięć|pamiec)\\s+(?:tekstury|obrazu|png)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static byte[] read(InputStream in)throws IOException{if(in==null)throw new IOException("Nie otwarto pliku.");byte[] b=new byte[33];DataInputStream d=new DataInputStream(in);d.readFully(b);return b;}
 static long[] dimensions(byte[] raw)throws IOException{
  byte[] sig={(byte)137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82};
  if(raw.length!=33||!Arrays.equals(sig,Arrays.copyOf(raw,16)))throw new IOException("Niepoprawny nagłówek PNG.");
  ByteBuffer b=ByteBuffer.wrap(raw).order(ByteOrder.BIG_ENDIAN);CRC32 crc=new CRC32();crc.update(raw,12,17);if(crc.getValue()!=Integer.toUnsignedLong(b.getInt(29)))throw new IOException("Niepoprawne CRC PNG.");
  long w=Integer.toUnsignedLong(b.getInt(16)),h=Integer.toUnsignedLong(b.getInt(20));int depth=Byte.toUnsignedInt(raw[24]),color=Byte.toUnsignedInt(raw[25]);
  boolean valid=color==0&&Arrays.asList(1,2,4,8,16).contains(depth)||(color==2||color==4||color==6)&&Arrays.asList(8,16).contains(depth)||color==3&&Arrays.asList(1,2,4,8).contains(depth);
  if(w<1||w>32768||h<1||h>32768||!valid||raw[26]!=0||raw[27]!=0||raw[28]!=0&&raw[28]!=1)throw new IOException("Nieobsługiwane parametry PNG.");
  return new long[]{w,h,depth,color};
 }
 static String report(byte[] raw,long size)throws IOException{
  long[] dims=dimensions(raw);long w=dims[0],h=dims[1],depth=dims[2];long estimate=w*h*4;
  return "PNG: "+w+" × "+h+" pikseli; głębia "+depth+" bit; plik "+(size<0?"rozmiar niepotwierdzony":size+" B")+". Szacunek RGBA8: "+estimate+" B ("+String.format(Locale.ROOT,"%.2f",estimate/1048576.0)+" MiB) przed kompresją GPU.\nOdczytałem tylko nagłówek IHDR z kontrolą CRC; nie dekodowałem obrazu, nie sprawdzałem całego PNG ani rzeczywistej pamięci GPU.";
 }
}
