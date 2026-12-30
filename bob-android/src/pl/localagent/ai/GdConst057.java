package pl.localagent.ai;
import java.io.IOException;
import java.util.regex.*;
final class GdConst057{
 static final String NUM="-?(?:0|[1-9][0-9]{0,8})(?:\\.[0-9]{1,6})?";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:zmień|zmien|ustaw)\\s+(?:stałą|stala)\\s+([A-Za-z_][A-Za-z0-9_]{0,63})\\s+z\\s+("+NUM+")\\s+na\\s+("+NUM+")\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.gd)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4)}:null;}
 static String repair(String source,String name,String old,String next)throws Exception{
  if(!name.matches("[A-Za-z_][A-Za-z0-9_]{0,63}")||Pattern.compile("(?i)secret|token|password|credential|private|api[_-]?key|haslo|pin|pesel").matcher(name).find())throw new IOException("name");
  if(!old.matches(NUM)||!next.matches(NUM)||old.contains(".")!=next.contains(".")||old.equals(next)||source.contains("\"\"\"")||source.contains("'''")||source.contains("\\\n")||source.contains("\\\r\n"))throw new IOException("literal");
  Matcher d=Pattern.compile("(?m)^[ \\t]*const[ \\t]+"+Pattern.quote(name)+"\\b").matcher(source);int count=0;while(d.find())count++;if(count!=1)throw new IOException("unique");
  Matcher m=Pattern.compile("(?m)^const[ \\t]+"+Pattern.quote(name)+"(?:[ \\t]*:[ \\t]*(int|float))?[ \\t]*(=|:=)[ \\t]*("+NUM+")[ \\t]*(?:#[^\\r\\n]*)?(?=\\r?$)").matcher(source);
  if(!m.find()||!m.group(3).equals(old)||m.group(1)!=null&&(!m.group(2).equals("=")||m.group(1).equals("float")!=old.contains(".")))throw new IOException("exact");
  int a=m.start(3),b=m.end(3);if(m.find())throw new IOException("unique");
  String out=source.substring(0,a)+next+source.substring(b);if(GdscriptGuard049.issue(out)!=null)throw new IOException("static guard");return out;
 }
}
