package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotNodes057{
 static final String PATH="[A-Za-z0-9_][A-Za-z0-9_-]*(?:/[A-Za-z0-9_][A-Za-z0-9_-]*)*";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|zweryfikuj)\\s+(?:ścieżki|sciezki)\\s+(?:węzłów|wezlow)\\s+skryptu\\s+([A-Za-z0-9_./-]{1,160}\\.gd)\\s+w\\s+scenie\\s+([A-Za-z0-9_./-]{1,160}\\.tscn)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String report(String script,String scene)throws Exception{
  String[] lines=scene.split("\\r?\\n"),code=script.split("\\r?\\n");if(lines.length>5000||code.length>5000||!lines[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]"))throw new IOException("limit");
  if(script.contains("\"\"\"")||script.contains("'''"))throw new IOException("multiline");
  Set<String> known=new HashSet<>();boolean root=false,partial=false;
  Pattern attr=Pattern.compile("([A-Za-z_][A-Za-z0-9_]*)=\"([^\"\\\\\\r\\n]*)\"");
  String header="\\[node(?: [A-Za-z_][A-Za-z0-9_]*=\"[^\"\\\\\\r\\n]*\")+\\]";
  for(int i=1;i<lines.length;i++){
   String s=lines[i].trim();if(!s.startsWith("[node "))continue;
   Map<String,String> a=new HashMap<>();Matcher m=attr.matcher(s);boolean duplicate=false;while(m.find())if(a.put(m.group(1),m.group(2))!=null)duplicate=true;
   if(duplicate||s.contains("instance=")||s.contains("instance_placeholder=")||!s.matches(header)){partial=true;continue;}
   String name=a.get("name"),parent=a.get("parent");if(name==null||!name.matches("[A-Za-z0-9_][A-Za-z0-9_-]*")||!a.containsKey("type")){partial=true;continue;}
   if(parent==null){if(root)partial=true;else root=true;}
   else if(root&&(parent.equals(".")||known.contains(parent))){String path=parent.equals(".")?name:parent+"/"+name;if(!known.add(path))partial=true;}
   else partial=true;
  }
  if(!root)throw new IOException("root");
  Pattern q=Pattern.compile("^\\s*(?:(?:@onready\\s+)?var\\s+[A-Za-z_]\\w*(?:\\s*:\\s*[A-Za-z_]\\w*)?\\s*=\\s*|return\\s+)(?:get_node(?:_or_null)?\\(\\s*\"("+PATH+")\"\\s*\\)|\\$("+PATH+"))\\s*(?:#.*)?$");
  int present=0,missing=0,unknown=0;List<String> rows=new ArrayList<>();
  for(int i=0;i<code.length;i++){Matcher m=q.matcher(code[i]);if(!m.matches())continue;String path=m.group(1)!=null?m.group(1):m.group(2);if(known.contains(path))present++;else if(partial)unknown++;else{missing++;if(rows.size()<10)rows.add("• wiersz "+(i+1)+": "+path);}}
  String out="Jawne ścieżki węzłów: obecne "+present+", brak w deklaracjach "+missing+", niepotwierdzone "+unknown+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);
  if(partial)out+="\nScena zawiera nieobsługiwane deklaracje; brakujące ścieżki pozostają niepotwierdzone.";
  return out+"\nZałożenie: skrypt na korzeniu wskazanej sceny. Tylko proste przypisania/return z literalnym get_node lub $. Nie sprawdzam węzłów dynamicznych, instancjonowania ani działania silnika. Niczego nie zmieniłem.";
 }
}
