package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
final class SourceEvidence050{
 static boolean requested(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceAll("(?<![ .!?])[ .!?]+$","");
  return t.matches("(?:prosze )?(?:pokaz|wyswietl|podaj) (?:mi )?(?:ostatnia poprawke|ostatnia zmiane|ostatnie zmiany|roznice w kodzie|roznice ostatniej poprawki)");
 }
 static String[] lines(String text){if(text.isEmpty())return new String[0];return text.replace("\r\n","\n").replace('\r','\n').replaceFirst("\\n$","").split("\\n",-1);}
 static String summary(String path,String before,String after,boolean verified){
  if((before.contains("-----BEGIN ")&&before.contains("PRIVATE KEY-----"))||(after.contains("-----BEGIN ")&&after.contains("PRIVATE KEY-----")))return "Plik może zawierać prywatny klucz; nie pokazuję treści.";
  String[] a=lines(before),b=lines(after);int start=0,tail=0;
  while(start<Math.min(a.length,b.length)&&a[start].equals(b[start]))start++;
  while(tail<Math.min(a.length-start,b.length-start)&&a[a.length-1-tail].equals(b[b.length-1-tail]))tail++;
  int oldEnd=a.length-tail,newEnd=b.length-tail;
  StringBuilder out=new StringBuilder("Ostatnia poprawka: ").append(path).append(". ").append(verified?"Zapis potwierdzony ponownym odczytem.":"Propozycja czeka na zatwierdzenie.");
  if(start==oldEnd&&start==newEnd)out.append("\nTreść wierszy jest identyczna; różnią się zakończenia lub format pliku.");
  else{
   out.append("\nZakres różnicy od wiersza ").append(start+1).append(":");
   add(out,"Przed",a,start,oldEnd,"−");add(out,"Po",b,start,newEnd,"+");
  }
  return out.append("\nNie uruchamiałem projektu ani nie zmieniałem pliku.").toString();
 }
 private static void add(StringBuilder out,String name,String[] rows,int start,int end,String mark){
  out.append("\n").append(name).append(":");if(start==end)out.append("\n(brak)");
  for(int i=start;i<Math.min(end,start+5);i++){String safe=ProjectReadPolicy.scrub(rows[i]);out.append("\n").append(mark).append(" ").append(i+1).append(": ").append(safe.substring(0,Math.min(180,safe.length())));if(safe.length()>180)out.append("…");}
  if(end-start>5)out.append("\n… dalsze ").append(end-start-5).append(" wierszy zakresu");
 }
}
