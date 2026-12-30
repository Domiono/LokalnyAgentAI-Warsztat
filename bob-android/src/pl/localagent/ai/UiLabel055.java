package pl.localagent.ai;
import java.io.IOException;
import java.util.regex.*;
/** Exact one-line GDScript .text assignment replacement, no inference. */
final class UiLabel055 {
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:zamień|zamien|zmień|zmien)\\s+napis\\s+\"([^\"\\r\\n]{1,120})\"\\s+na\\s+\"([^\"\\r\\n]{1,120})\"\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.gd)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3)}:null;
 }
 static boolean valid(String s){return !s.isEmpty()&&s.length()<=120&&s.codePoints().allMatch(c->Character.isLetter(c)||"0123456789 .,!?-:;()/%+".indexOf(c)>=0);}
 static String repair(String source,String old,String next)throws IOException{
  if(!valid(old)||!valid(next)||old.equals(next)||source.contains("\"\"\"")||source.contains("'''")||source.contains("\\\n")||source.contains("\\\r\n"))throw new IOException("Nieobsługiwany napis lub kontekst.");
  Pattern p=Pattern.compile("(?m)^[ \\t]*(?:[A-Za-z_$%][A-Za-z0-9_/$%.]*\\.text)[ \\t]*=[ \\t]*([\"'])([^\"'\\\\\\r\\n]*)\\1[ \\t]*(?:#[^\\r\\n]*)?(?=\\r?$)");
  Matcher m=p.matcher(source);int a=-1,b=-1,count=0;
  while(m.find())if(m.group(2).equals(old)){a=m.start(2);b=m.end(2);count++;}
  if(count!=1)throw new IOException("Nie ma dokładnie jednego dopasowania .text.");
  String candidate=source.substring(0,a)+next+source.substring(b);
  if(GdscriptGuard049.issue(candidate)!=null)throw new IOException("Statyczna kontrola GDScript odrzuca poprawkę.");return candidate;
 }
}
