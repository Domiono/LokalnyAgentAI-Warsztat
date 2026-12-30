package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.*;
final class ZipMetadata056{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:zawartość|zawartosc|metadane|bezpieczeństwo|bezpieczenstwo)\\s+(?:archiwum|zip)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.zip)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static byte[] read(FileChannel ch,long offset,int n)throws IOException{ByteBuffer b=ByteBuffer.allocate(n);ch.position(offset);while(b.hasRemaining()){int k=ch.read(b);if(k<=0)throw new IOException("read");}return b.array();}
 static int u16(byte[] b,int at){return (b[at]&255)|((b[at+1]&255)<<8);}
 static long u32(byte[] b,int at){return (long)u16(b,at)|((long)u16(b,at+2)<<16);}
 static boolean sig(byte[] b,int at,int a,int z){return at+4<=b.length&&b[at]==80&&b[at+1]==75&&b[at+2]==a&&b[at+3]==z;}
 static String report(FileChannel ch)throws Exception{
  long size=ch.size();if(size<22||size>2147483648L)throw new IOException("size");
  byte[] tail=read(ch,Math.max(0,size-65557),(int)Math.min(size,65557));int idx=-1;
  for(int j=tail.length-22;j>=0;j--)if(sig(tail,j,5,6)&&j+22+u16(tail,j+20)==tail.length){idx=j;break;}
  if(idx<0)throw new IOException("EOCD");
  int disk=u16(tail,idx+4),cdDisk=u16(tail,idx+6),onDisk=u16(tail,idx+8),count=u16(tail,idx+10);long cdSize=u32(tail,idx+12),cdOffset=u32(tail,idx+16),eocd=size-tail.length+idx;
  if(disk!=0||cdDisk!=0||onDisk!=count||count>1000||cdSize>2*1024*1024||cdOffset+cdSize!=eocd)throw new IOException("unsupported");
  byte[] buf=read(ch,cdOffset,(int)cdSize);int pos=0,unsafe=0,dupes=0,encrypted=0,symlinks=0,unusual=0,high=0,dirs=0;long compressed=0,plain=0;Set<String> names=new HashSet<>();
  for(int i=0;i<count;i++){
   if(pos+46>buf.length||!sig(buf,pos,1,2))throw new IOException("central entry");
   int made=u16(buf,pos+4),flags=u16(buf,pos+8),method=u16(buf,pos+10),nl=u16(buf,pos+28),xl=u16(buf,pos+30),cl=u16(buf,pos+32),diskStart=u16(buf,pos+34);
   long c=u32(buf,pos+20),u=u32(buf,pos+24),external=u32(buf,pos+38),local=u32(buf,pos+42);int end=pos+46+nl+xl+cl;
   if(nl==0||end>buf.length||diskStart!=0||c==0xffffffffL||u==0xffffffffL||local>=cdOffset)throw new IOException("entry");
   String name=null;
   try{name=((flags&0x800)!=0?StandardCharsets.UTF_8:StandardCharsets.US_ASCII).newDecoder().decode(ByteBuffer.wrap(buf,pos+46,nl)).toString();}catch(CharacterCodingException ignored){}
   pos=end;
   if(name==null)unusual++;
   else{
    String n=name.replace((char)92,'/'),trim=n.replaceFirst("/+$","");boolean bad=n.startsWith("/")||n.contains(":");
    for(String p:trim.split("/",-1)){if(p.isEmpty()||p.equals(".")||p.equals(".."))bad=true;for(int j=0;j<p.length();j++)if(p.charAt(j)<32)bad=true;}
    if(bad)unsafe++;if(!names.add(trim.toLowerCase(Locale.ROOT)))dupes++;if(n.endsWith("/"))dirs++;
   }
   if((flags&1)!=0)encrypted++;if((made>>8)==3&&((external>>16)&0xf000)==0xa000)symlinks++;if(method!=0&&method!=8)unusual++;
   if(u>10*1024*1024&&u>100*Math.max(1,c))high++;compressed+=c;plain+=u;
  }
  if(pos!=buf.length)throw new IOException("directory size");
  return "ZIP: "+count+" wpisów, katalogi "+dirs+". Zadeklarowane rozmiary: skompresowane "+compressed+" B, po rozpakowaniu "+plain+" B.\nOstrzeżenia: ścieżki ryzykowne "+unsafe+", powtórzone nazwy bez rozróżnienia wielkości liter "+dupes+", szyfrowane "+encrypted+", dowiązania "+symlinks+", nieobsługiwane kodowania/metody "+unusual+", bardzo duży deklarowany współczynnik kompresji "+high+".\nTo tylko metadane katalogu centralnego; nie rozpakowywałem ani nie weryfikowałem danych plików. Brak ostrzeżeń nie gwarantuje bezpieczeństwa.";
 }
}
