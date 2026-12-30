package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.security.*;
final class FileHash055 {
 static final int LIMIT=64*1024*1024;
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|oblicz|podaj)\\s+(?:sumę\\s+|sume\\s+)?SHA-?256\\s+(?:w\\s+)?pliku\\s+([A-Za-z0-9_./-]{1,160})(?:\\s+(?:z|oczekiwana)\\s+([a-f0-9]{64}))?[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)==null?null:m.group(2).toLowerCase(Locale.ROOT)}:null;}
 static String report(InputStream in,String expected)throws Exception {
  MessageDigest h=MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];int n=0,k;
  while((k=in.read(b))!=-1){if(k==0)throw new IOException("zero read");n+=k;if(n>LIMIT)throw new IOException("limit");h.update(b,0,k);}
  StringBuilder hex=new StringBuilder();for(byte v:h.digest())hex.append(String.format(Locale.ROOT,"%02x",v&255));String digest=hex.toString();
  return "SHA-256 ("+n+" B): "+digest+(expected==null?"":digest.equals(expected)?"\nZgodna z podaną sumą.":"\nNIEZGODNA z podaną sumą.")+"\nOdczyt lokalny; nie wysłałem ani nie zmieniłem pliku. Zgodność sumy nie potwierdza bezpieczeństwa pliku.";
 }
}
