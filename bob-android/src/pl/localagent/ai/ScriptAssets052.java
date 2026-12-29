package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Narrow, literal resource references from GDScript; no code evaluation. */
final class ScriptAssets052 {
 interface Exists{boolean file(String path)throws Exception;}
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:zasoby|zależności|zaleznosci|odwołania|odwolania)\\s+(?:skryptu|w\\s+pliku)\\s+([^\\r\\n]{1,160}\\.gd)[?!]?").matcher(text.trim());
  return m.matches()?m.group(1).trim():null;
 }
 static final String REF="([\"'])(res://[^\"'\\\\\\r\\n]{1,220}|uid://[^\"'\\\\\\r\\n]{1,220})\\1";
 static final Pattern CALL=Pattern.compile("^\\s*(?:(?:const|var)\\s+[A-Za-z_]\\w*(?:\\s*:\\s*[A-Za-z_]\\w*)?\\s*(?::=|=)\\s*|return\\s+)(?:preload|load)\\(\\s*"+REF+"\\s*\\)\\s*(?:#.*)?$");
 static final Pattern EXTENDS=Pattern.compile("^\\s*extends\\s+"+REF+"\\s*(?:#.*)?$");
 static String report(String source,Exists exists){
  List<String> rows=new ArrayList<>();int ok=0,bad=0,total=0;boolean limited=source.contains("\"\"\"")||source.contains("'''");
  if(!limited){String[] lines=source.split("\\r?\\n",-1);for(int i=0;i<lines.length;i++){
   if(i>=3000||total>=50){limited=true;break;}
   Matcher m=CALL.matcher(lines[i]);if(!m.matches()){m=EXTENDS.matcher(lines[i]);if(!m.matches())continue;}
   String ref=m.group(2),label;total++;
   if(ref.startsWith("uid://"))label="UID wymaga Godot";
   else try{if(exists.file(ref.substring(6))){ok++;label="istnieje";}else{bad++;label="brak pliku";}}catch(Exception e){ref="[odwołanie wyłączone]";label="poza zakresem lub niedozwolone";}
   if(rows.size()<12)rows.add("• wiersz "+(i+1)+": "+ref+" — "+label);
  }}
  String out="Jawne zależności skryptu Godot: "+total+"; istnieje "+ok+"; brak "+bad+"; niepotwierdzone "+(total-ok-bad)+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);
  if(limited||total>12)out+="\nKontrola ograniczona.";
  return out+"\nSprawdziłem tylko proste dosłowne odwołania, nie dynamiczne ścieżki. Nie uruchomiłem Godot ani nie zapisałem zmian.";
 }
}
