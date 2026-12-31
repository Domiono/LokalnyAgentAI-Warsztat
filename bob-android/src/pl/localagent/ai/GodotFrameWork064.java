package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
final class GodotFrameWork064{
 static final String HOLD="Nie potwierdziłem projektu Godot. Wybierz folder z project.godot.";
 static final Pattern HEADER=Pattern.compile("func\\s+(_process|_physics_process)\\s*\\([^()]*\\)\\s*(?:->\\s*(?:void|Variant))?\\s*:\\s*$");
 static final Pattern CALL=Pattern.compile("(?<![\\w.])(?:ResourceLoader\\s*\\.\\s*load|FileAccess\\s*\\.\\s*open|DirAccess\\s*\\.\\s*open|Image\\s*\\.\\s*load_from_file|load)\\s*\\(");
 static boolean request(String t){return Arrays.asList("gra sie zacina","moja gra sie zacina","dlaczego gra sie zacina","dlaczego moja gra sie zacina","sprawdz co obciaza gre w kazdej klatce","sprawdz operacje w kazdej klatce godot","sprawdz kosztowne operacje w klatkach godot").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 static String mask(String row)throws IOException{
  StringBuilder out=new StringBuilder();char q=0;boolean escape=false;for(char c:row.toCharArray()){
   if(q!=0){out.append(' ');if(escape)escape=false;else if(c=='\\')escape=true;else if(c==q)q=0;}
   else if(c=='"'||c=='\''){q=c;out.append(' ');}else if(c=='#')break;else out.append(c);
  }if(q!=0)throw new IOException("unclosed");return out.toString();
 }
 static final class Scan{List<String> rows=new ArrayList<>();boolean partial;}
 static Scan scan(String text)throws Exception{
  String[] lines=text.split("\\r\\n|\\r|\\n",-1);
  if(lines.length>5000||text.contains("\"\"\"")||text.contains("'''")||text.indexOf(0)>=0)throw new IOException("unsupported");
  List<String> masked=new ArrayList<>();boolean shadow=false;for(String line:lines){if(line.length()>2048)throw new IOException("limit");String row=mask(line);masked.add(row);if(Pattern.compile("^func\\s+load\\s*\\(").matcher(row).find())shadow=true;}
  String callback=null;Scan scan=new Scan();
  for(int i=0;i<masked.size();i++){String row=masked.get(i);if(row.trim().isEmpty())continue;
   if(!Character.isWhitespace(row.charAt(0))){Matcher m=HEADER.matcher(row);callback=m.matches()?m.group(1):null;if(callback==null&&Pattern.compile("^func\\s+_(?:physics_)?process\\b").matcher(row).find())scan.partial=true;continue;}
   if(callback==null)continue;if(Pattern.compile("\\bfunc\\s*\\(").matcher(row).find()){callback=null;scan.partial=true;continue;}
   Matcher m=CALL.matcher(row);while(m.find()){String name=m.group().substring(0,m.group().length()-1).replaceAll("\\s","");if(name.equals("load")&&shadow){scan.partial=true;continue;}scan.rows.add(":"+(i+1)+" — "+callback+": "+name);if(scan.rows.size()>100)throw new IOException("limit");}
  }return scan;
 }
 static String run(List<String> paths,GodotClasses060.Reader read,boolean limited){
  List<String> sorted=new ArrayList<>(new TreeSet<>(paths));List<String> rows=new ArrayList<>();int checked=0,failed=0,total=0;
  if(sorted.size()>100)limited=true;for(String p:sorted.subList(0,Math.min(100,sorted.size()))){try{byte[] raw=read.read(p);if(raw.length>80000)throw new IOException("limit");if(total+raw.length>4*1024*1024){limited=true;break;}total+=raw.length;String s=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();if(s.startsWith("\uFEFF"))s=s.substring(1);Scan found=scan(s);checked++;limited|=found.partial;for(String r:found.rows)rows.add("• "+ProjectReadPolicy.scrub(p)+r);}catch(Exception e){failed++;}}
  StringBuilder out=new StringBuilder("Sprawdziłem "+checked+" skryptów Godot. Bezpośrednie wywołania w funkcjach klatkowych: "+rows.size()+"; pominięte skrypty: "+failed+".");
  for(String row:rows.subList(0,Math.min(rows.size(),20)))out.append("\n"+row);
  if(limited||failed>0||rows.size()>20)out.append("\nZakres niepełny.");
  if(!rows.isEmpty())out.append("\nNajpierw rozważ wczytanie zasobów raz poza funkcją klatkową lub operacje plikowe poza częstą pętlą. Sprawdź zmianę pomiarem czasu klatki.");
  return out.append("\nTo kandydaci z kodu, nie zmierzona przyczyna spadku FPS. Warunki, domyślna pamięć podręczna, wywołania pośrednie i dynamiczne nie są oceniane. Nie uruchamiam ani nie zmieniam projektu.").toString();
 }
}
