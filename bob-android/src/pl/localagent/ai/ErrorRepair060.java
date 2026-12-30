package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class ErrorRepair060{
 static final String BAD="Nie przygotowałem zmiany. Najpierw wybierz znalezione miejsce komunikatu. Obsługuję jeden prosty napis w print(), push_error(), push_warning() lub .text w pliku Python/GDScript, bez interpolacji i ucieczek.";
 static final String CHANGED="Plik zmienił się od odczytu. Znajdź komunikat ponownie.";
 static final String Q="[\"„]([^\"„”\\r\\n]{1,120})[\"”]";
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:zmień|zmien|zamień|zamien)\\s+(?:ten\\s+komunikat|ten\\s+napis)\\s+na\\s+"+Q+"[?!]?").matcher(text.trim());if(m.matches())return new String[]{null,m.group(1)};
  m=Pattern.compile("(?iu)(?:zmień|zmien|zamień|zamien)\\s+(?:komunikat|napis)\\s+"+Q+"\\s+na\\s+"+Q+"[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static final class Result{final String path,original,candidate,old;final int line;Result(String p,String a,String b,String c,int n){path=p;original=a;candidate=b;old=c;line=n;}}
 static String[] repair(String source,int line,String old,String next,String path)throws IOException{
  if(!UiLabel055.valid(next)||!ProjectReadPolicy.scrub(next).equals(next)||next.equals(old)||source.contains("\"\"\"")||source.contains("'''")||source.contains("\\\n")||source.contains("\\\r\n"))throw new IOException(BAD);
  String ext=path.substring(path.lastIndexOf('.')+1).toLowerCase(Locale.ROOT);if(!ext.equals("py")&&!ext.equals("gd"))throw new IOException(BAD);
  String[] rows=source.split("(?<=\\n)|(?<=\\r)(?!\\n)",-1);if(line<1||line>rows.length)throw new IOException(BAD);
  for(String row:rows)if(!ProjectReadPolicy.scrub(row).equals(row))throw new IOException(BAD);
  String orig=rows[line-1],body=orig.replaceFirst("[\\r\\n]+$","");
  String calls=ext.equals("py")?"(?:print)":"(?:print|push_error|push_warning)";
  List<Pattern> shapes=new ArrayList<>();shapes.add(Pattern.compile("^[ \\t]*"+calls+"[ \\t]*\\([ \\t]*([\"'])([^\"'\\\\\\r\\n]*)\\1[ \\t]*\\)[ \\t]*(?:#.*)?$"));
  if(ext.equals("gd"))shapes.add(Pattern.compile("^[ \\t]*[A-Za-z_$%][A-Za-z0-9_/$%.]*\\.text[ \\t]*=[ \\t]*([\"'])([^\"'\\\\\\r\\n]*)\\1[ \\t]*(?:#.*)?$"));
  Matcher hit=null;for(Pattern shape:shapes){Matcher m=shape.matcher(body);if(m.matches()){hit=m;break;}}
  if(hit==null||!UiLabel055.valid(hit.group(2))||(old!=null&&!old.equals(hit.group(2)))||next.equals(hit.group(2)))throw new IOException(BAD);
  String prior=hit.group(2);rows[line-1]=orig.substring(0,hit.start(2))+next+orig.substring(hit.end(2));String candidate=String.join("",rows);
  if(ext.equals("gd")&&GdscriptGuard049.issue(candidate)!=null)throw new IOException(BAD);
  return new String[]{candidate,prior};
 }
 static Result prepare(ProjectContext059.Read read,String project,JSONObject a,String[] cmd)throws Exception{
  if(a==null||!"project_read".equals(a.optString("kind"))||!"local_text059".equals(a.optString("scope"))||!project.equals(a.optString("project"))||!a.has("error_line060")||!a.optString("error_sha060").matches("[a-f0-9]{64}"))throw new IOException(BAD);
  String path=a.getString("path");int line=a.getInt("error_line060");byte[] raw=read.file(path);
  if(!ArtifactPhoto.sha(raw).equals(a.getString("error_sha060")))throw new IOException(CHANGED);
  String source=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();String[] r=repair(source,line,cmd[0],cmd[1],path);
  if(!Arrays.equals(raw,read.file(path)))throw new IOException(CHANGED);
  return new Result(path,source,r[0],r[1],line);
 }
}
