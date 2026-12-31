package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class LocalAppRevision064{
 static final String HOLD="Nie potwierdziłem poprzedniego programu lub konkretnej zmiany. Najpierw utwórz kalkulator albo formularz w rozmowie. Nie nadpisuję plików.";
 static final String NAME="[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.html";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:dodaj (?:do formularza )?pole\\s+|zmień wzór na\\s+|zmien wzor na\\s+)(.{2,220}?)(?:[.;]\\s*zapisz\\s+(?:go\\s+)?jako\\s+("+NAME+"))?[?!]?").matcher(t.trim());
  return m.matches()?new String[]{t.toLowerCase(Locale.ROOT).startsWith("dodaj")?"form":"calculator",m.group(1).trim(),m.group(2)}:null;
 }
 static class Result{String name,body;byte[] raw;List<String> labels;Result(String n,String b,byte[] r,List<String> l){name=n;body=b;raw=r;labels=l;}}
 static Result build(JSONObject a,String[] cmd,byte[] verified)throws Exception{
  String mode=cmd[0],change=cmd[1],name=cmd[2],old=a.getString("name");if(!mode.equals(a.getString("app")))throw new IOException(HOLD);
  if(name==null){String stem=old.substring(0,old.length()-5);Matcher m=Pattern.compile("(.+)-v([1-9][0-9]{0,2})").matcher(stem);name=(m.matches()?m.group(1)+"-v"+(Integer.parseInt(m.group(2))+1):stem+"-v2")+".html";}
  if(!name.matches("(?i)"+NAME)||name.equalsIgnoreCase(old))throw new java.nio.file.FileAlreadyExistsException(name);
  String body;byte[] raw;List<String> labels;
  if(mode.equals("form")){if(FormApp064.build(change).names.size()!=1)throw new IOException(HOLD);body=a.getString("body")+", "+change;FormApp064.Result r=FormApp064.build(body);raw=r.raw;labels=r.names;}
  else if(mode.equals("calculator")){body=change;CalculatorApp064.Result r=CalculatorApp064.build(body);raw=r.raw;labels=r.names;}else throw new IOException(HOLD);
  if(body.length()>220||Arrays.equals(raw,verified))throw new IOException(HOLD);return new Result(name,body,raw,labels);
 }
}
