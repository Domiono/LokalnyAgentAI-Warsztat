package pl.localagent.ai;
import java.time.*;
import java.time.temporal.ChronoUnit;
import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.*;
final class Calendar058 {
 static final String D="(?:\\d{4}-\\d{2}-\\d{2}|\\d{1,2}\\.\\d{1,2}\\.\\d{4})";
 static final String[] DAYS={"poniedziałek","wtorek","środa","czwartek","piątek","sobota","niedziela"};
 static LocalDate parse(String s){LocalDate d;if(s.contains(".")){String[] p=s.split("\\.");d=LocalDate.of(Integer.parseInt(p[2]),Integer.parseInt(p[1]),Integer.parseInt(p[0]));}else d=LocalDate.parse(s);if(d.getYear()<1||d.getYear()>9999)throw new DateTimeException("range");return d;}
 static String run(String text){
  if(text==null||text.length()>200)return null;
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceAll("\\s+"," ").replaceAll("(?<![ ?!])[ ?!]+$","");
  Matcher m=Pattern.compile("(?:ile dni (?:od|miedzy)|oblicz liczbe dni od) ("+D+") (?:do|a|i) ("+D+")").matcher(t);
  if(m.matches())try{LocalDate a=parse(m.group(1)),b=parse(m.group(2));long n=ChronoUnit.DAYS.between(a,b);return "Od "+a+" do "+b+": "+n+" dni. Różnica dat (bez doliczania dnia początkowego)."+(n<0?" Data końcowa jest wcześniejsza.":"");}catch(DateTimeException e){return "Nieprawidłowa data kalendarzowa.";}
  m=Pattern.compile("(?:jaki dzien tygodnia(?: przypada)?|w jaki dzien tygodnia przypada) ("+D+")").matcher(t);
  if(m.matches())try{LocalDate a=parse(m.group(1));return a+" to "+DAYS[a.getDayOfWeek().getValue()-1]+".";}catch(DateTimeException e){return "Nieprawidłowa data kalendarzowa.";}
  m=Pattern.compile("(?:jaka data|jaka bedzie data) (\\d{1,6}) (?:dni|dzien) (po|przed) ("+D+")").matcher(t);
  if(m.matches())try{long n=Long.parseLong(m.group(1));LocalDate a=parse(m.group(3)),b=a.plusDays(m.group(2).equals("po")?n:-n);if(b.getYear()<1||b.getYear()>9999)throw new DateTimeException("range");return n+" dni "+m.group(2)+" "+a+": "+b+" ("+DAYS[b.getDayOfWeek().getValue()-1]+").";}catch(DateTimeException e){return "Nieprawidłowa data lub wynik poza zakresem kalendarza.";}
  return null;
 }
}
