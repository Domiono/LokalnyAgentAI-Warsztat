package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
final class ZipCompareReference069 {
 static final String PATH="([A-Za-z0-9_./-]{1,160}\\.(?:apk|zip))";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)por(?:ó|o)wnaj\\s+(?:archiwa|pakiety|pliki ZIP|pliki APK)\\s+"+PATH+"\\s+(?:i|z)\\s+"+PATH+"[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static int u16(byte[] b,int at){return ZipMetadata056.u16(b,at);}static long u32(byte[] b,int at){return ZipMetadata056.u32(b,at);}static boolean sig(byte[] b,int at,int a,int z){return ZipMetadata056.sig(b,at,a,z);}
 static Map<String,String> index(FileChannel ch)throws Exception{
  long size=ch.size();if(size<22||size>2147483648L)throw new IOException("size");byte[] tail=ZipMetadata056.read(ch,Math.max(0,size-65557),(int)Math.min(size,65557));int idx=-1;for(int j=tail.length-22;j>=0;j--)if(sig(tail,j,5,6)&&j+22+u16(tail,j+20)==tail.length){idx=j;break;}if(idx<0)throw new IOException("EOCD");
  int disk=u16(tail,idx+4),cdDisk=u16(tail,idx+6),onDisk=u16(tail,idx+8),count=u16(tail,idx+10);long cdSize=u32(tail,idx+12),cdOffset=u32(tail,idx+16);if(disk!=0||cdDisk!=0||onDisk!=count||count>20000||cdSize>4*1024*1024||cdOffset+cdSize!=size-tail.length+idx)throw new IOException("unsupported");
  byte[] buf=ZipMetadata056.read(ch,cdOffset,(int)cdSize);int pos=0;Set<String> seen=new HashSet<>();Map<String,String> rows=new HashMap<>();
  for(int i=0;i<count;i++){if(pos+46>buf.length||!sig(buf,pos,1,2))throw new IOException("entry");int made=u16(buf,pos+4),flags=u16(buf,pos+8),method=u16(buf,pos+10),nl=u16(buf,pos+28),xl=u16(buf,pos+30),cl=u16(buf,pos+32),diskStart=u16(buf,pos+34);long crc=u32(buf,pos+16),c=u32(buf,pos+20),u=u32(buf,pos+24),external=u32(buf,pos+38),local=u32(buf,pos+42);int end=pos+46+nl+xl+cl;
   if(nl<1||nl>240||end>buf.length||diskStart!=0||c==0xffffffffL||u==0xffffffffL||local>=cdOffset||(flags&1)!=0||method!=0&&method!=8||(made>>8)==3&&((external>>16)&0xf000)==0xa000)throw new IOException("unsupported entry");
   String name=((flags&0x800)!=0?StandardCharsets.UTF_8:StandardCharsets.US_ASCII).newDecoder().decode(ByteBuffer.wrap(buf,pos+46,nl)).toString();pos=end;String bare=name.replaceFirst("/+$","");if(name.startsWith("/")||name.indexOf('\\')>=0||name.indexOf(':')>=0||!seen.add(bare.toLowerCase(Locale.ROOT)))throw new IOException("unsafe or duplicate");for(String p:bare.split("/",-1)){if(p.isEmpty()||p.equals(".")||p.equals(".."))throw new IOException("path");for(int k=0;k<p.length();k++)if(p.charAt(k)<32||p.charAt(k)==127)throw new IOException("path");}if(!name.endsWith("/"))rows.put(name,u+":"+crc);
  }if(pos!=buf.length)throw new IOException("directory size");return rows;
 }
 static String report(Map<String,String> a,Map<String,String> b){List<String> added=new ArrayList<>(),removed=new ArrayList<>(),changed=new ArrayList<>();int same=0;for(String k:b.keySet())if(!a.containsKey(k))added.add(k);else if(!a.get(k).equals(b.get(k)))changed.add(k);else same++;for(String k:a.keySet())if(!b.containsKey(k))removed.add(k);StringBuilder out=new StringBuilder("Porównanie metadanych archiwów: dodane "+added.size()+", usunięte "+removed.size()+", zmienione "+changed.size()+", zgodne rozmiarem i CRC-32 "+same+".");append(out,"Dodane",added);append(out,"Usunięte",removed);append(out,"Zmienione",changed);return out.append("\nTylko katalog centralny, bez rozpakowania; zgodny rozmiar i CRC-32 nie dowodzą identyczności bajtów, podpisu ani bezpieczeństwa.").toString();}
 static void append(StringBuilder s,String title,List<String> rows){if(rows.isEmpty())return;Collections.sort(rows);s.append("\n").append(title).append(": ");for(int i=0;i<Math.min(8,rows.size());i++){if(i>0)s.append(", ");String n=rows.get(i);s.append(n.substring(0,Math.min(100,n.length())));}if(rows.size()>8)s.append(" (lista skrócona)");}
}
