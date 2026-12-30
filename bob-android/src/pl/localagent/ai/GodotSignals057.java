package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotSignals057 {
 static final String NAME="[A-Za-z_][A-Za-z0-9_]*";
 static final Pattern DECL=Pattern.compile("^signal\\s+("+NAME+")(?:\\([^()]*\\))?\\s*(?:#.*)?$"),
 EMIT=Pattern.compile("^\\s*emit_signal\\(\\s*&?\"("+NAME+")\"\\s*(?:,\\s*[^()#]+)?\\)\\s*(?:#.*)?$"),
 DIRECT=Pattern.compile("^\\s*("+NAME+")\\.emit\\([^()#]*\\)\\s*(?:#.*)?$");
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|zweryfikuj)\\s+(?:sygnały|sygnaly)\\s+(?:w\\s+)?(?:skryptu\\s+|skrypcie\\s+)?([A-Za-z0-9_./-]{1,160}\\.gd)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String report(String text)throws Exception{
  String[] lines=text.split("\\r\\n|\\n|\\r");
  if(lines.length>5000||text.contains("\"\"\"")||text.contains("'''"))throw new IOException("unsupported");
  Set<String> declared=new HashSet<>();
  for(String l:lines){if(l.matches("^\\s*class\\s+.*"))throw new IOException("unsupported");Matcher m=DECL.matcher(l);if(m.matches())declared.add(m.group(1));}
  int present=0,unknown=0;List<String> rows=new ArrayList<>();
  for(int i=0;i<lines.length;i++){Matcher m=EMIT.matcher(lines[i]);if(!m.matches()){m=DIRECT.matcher(lines[i]);if(!m.matches())continue;}String name=m.group(1);if(declared.contains(name))present++;else{unknown++;if(rows.size()<10)rows.add("• wiersz "+(i+1)+": "+name);}}
  String out="Sygnały: lokalne deklaracje "+declared.size()+", emisje z lokalną deklaracją "+present+", emisje bez lokalnej deklaracji "+unknown+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);
  return out+"\nTylko proste deklaracje i literalne wywołania emit_signal / nazwa.emit. Brak lokalnej deklaracji nie oznacza błędu: sygnał może być odziedziczony lub należeć do obiektu. Nie wykonuję skryptu ani nie zmieniam pliku.";
 }
}
