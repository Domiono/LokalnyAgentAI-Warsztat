package pl.localagent.ai;
import java.math.BigDecimal;
import java.util.*;
import java.util.regex.*;
final class AnimationInfo055 {
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+animacje\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.(?:tscn|tres))[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static class Row {String id,length,loop;int line;Row(String id,int line){this.id=id;this.line=line;}}
 static String report(String source){
  if(source.length()>80000||(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----"))||source.contains("\"\"\"")||source.contains("'''"))throw new IllegalArgumentException("limit");
  if(source.startsWith("\ufeff"))source=source.substring(1);
  String[] lines=source.split("\\r\\n|\\r|\\n",-1);
  if(lines.length>5000||!lines[0].matches("\\[gd_(?:scene|resource)\\b[^\\r\\n]*\\]"))throw new IllegalArgumentException("header");
  for(String raw:lines){boolean quoted=false,escaped=false;for(int i=0;i<raw.length();i++){char c=raw.charAt(i);if(escaped){escaped=false;continue;}if(quoted&&c=='\\'){escaped=true;continue;}if(!quoted&&c==';')break;if(c=='"')quoted=!quoted;}if(quoted)throw new IllegalArgumentException("multiline literal");}
  boolean root=Pattern.compile("^\\[gd_resource\\s+type=\"Animation\"(?:\\s|\\])").matcher(lines[0]).find();
  List<Row> rows=new ArrayList<>();Row current=null;
  Pattern section=Pattern.compile("^\\[[A-Za-z_]"),animation=Pattern.compile("\\[sub_resource type=\"Animation\" id=\"([A-Za-z0-9_.-]{1,80})\"\\]"),len=Pattern.compile("length\\s*=\\s*([0-9]{1,6}(?:\\.[0-9]{1,6})?)"),loop=Pattern.compile("loop_mode\\s*=\\s*([012])");
  for(int n=1;n<lines.length;n++){String line=lines[n];
   if(section.matcher(line).find()){current=null;Matcher m=animation.matcher(line);if(m.matches()){current=new Row(m.group(1),n+1);rows.add(current);}else if(root&&line.equals("[resource]")){current=new Row("resource",n+1);rows.add(current);}}
   else if(current!=null){
    Matcher m=len.matcher(line);if(m.matches()){if(current.length!=null)throw new IllegalArgumentException("duplicate");current.length=new BigDecimal(m.group(1)).stripTrailingZeros().toPlainString();}else if(line.matches("^length\\s*=.*"))throw new IllegalArgumentException("length");
    m=loop.matcher(line);if(m.matches()){if(current.loop!=null)throw new IllegalArgumentException("duplicate");current.loop=new String[]{"bez pętli","pętla","ping-pong"}[Integer.parseInt(m.group(1))];}else if(line.matches("^loop_mode\\s*=.*"))throw new IllegalArgumentException("loop");
   }
  }
  StringBuilder out=new StringBuilder("Jawne lokalne zasoby Animation: ").append(rows.size()).append(".");
  for(int i=0;i<Math.min(12,rows.size());i++){Row r=rows.get(i);String name=r.id;if(!ProjectReadPolicy.scrub(name).equals(name)||Pattern.compile("(?i)secret|token|password|credential|private_key").matcher(name).find())name="[ukryta nazwa]";
   out.append("\n• ").append(name).append(" (wiersz ").append(r.line).append("): długość ").append(r.length==null?"brak deklaracji":r.length+" s").append("; tryb ").append(r.loop==null?"brak deklaracji":r.loop).append(".");
  }
  if(rows.size()>12)out.append("\nLista skrócona do 12.");
  return out+"\nTylko jawne wartości w tym pliku; zasobów zewnętrznych, importu, domyślnych wartości ani odtwarzania nie sprawdzałem. Plik bez zmian.";
 }
}
