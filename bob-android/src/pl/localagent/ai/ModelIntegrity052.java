package pl.localagent.ai;
import java.io.*;
import java.security.MessageDigest;
import java.text.Normalizer;
import java.util.Locale;
final class ModelIntegrity052{
 static boolean requested(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceFirst("(?<![ ?!.])[ ?!.]+$","");
  return t.matches("sprawdz plik modelu|sprawdz integralnosc modelu|czy plik modelu jest poprawny|zweryfikuj pobrany model");
 }
 static String check(File file,long size,String sha)throws Exception{
  if(!file.isFile()||!new File(file.getParentFile().getCanonicalFile(),file.getName()).equals(file.getCanonicalFile()))return "Nie znalazłem zwykłego pliku modelu.";
  long modified=file.lastModified();if(file.length()!=size)return "Rozmiar pliku nie zgadza się z oczekiwanym. Nie sprawdzałem sumy.";
  MessageDigest h=MessageDigest.getInstance("SHA-256");long n=0;byte[] buf=new byte[65536];
  try(InputStream in=new FileInputStream(file)){for(int k;(k=in.read(buf))!=-1;){n+=k;if(n>size)return "Plik zmienił się w czasie odczytu.";h.update(buf,0,k);}}
  if(n!=size||file.length()!=size||file.lastModified()!=modified)return "Plik zmienił się w czasie odczytu.";
  StringBuilder actual=new StringBuilder();for(byte b:h.digest())actual.append(String.format(Locale.ROOT,"%02x",b&255));
  return actual.toString().equals(sha)?"Suma SHA-256 zgodna z przypiętym modelem.":"Suma SHA-256 nie zgadza się z oczekiwaną. Nie uruchamiaj tego pliku jako sprawdzonego modelu.";
 }
}
