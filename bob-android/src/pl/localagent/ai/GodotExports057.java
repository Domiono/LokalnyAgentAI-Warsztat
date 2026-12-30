package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotExports057{
 static final String NAME="[A-Za-z_][A-Za-z0-9_]*";
 static final Pattern DECL=Pattern.compile("^@export\\s+var\\s+("+NAME+")(?:\\s*:\\s*"+NAME+")?\\s*(?::?=\\s*[^#]+)?\\s*(?:#.*)?$");
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|zweryfikuj)\\s+(?:parametry|właściwości|wlasciwosci)\\s+eksportowane\\s+skryptu\\s+([A-Za-z0-9_./-]{1,160}\\.gd)\\s+w\\s+scenie\\s+([A-Za-z0-9_./-]{1,160}\\.tscn)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String report(String script,String scene,String path)throws Exception{
  String[] lines=scene.split("\\r\\n|\\n|\\r"),code=script.split("\\r\\n|\\n|\\r");
  if(lines.length>5000||code.length>5000||!lines[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]"))throw new IOException("scene");
  if(script.contains("\"\"\"")||script.contains("'''"))throw new IOException("script");
  List<String> names=new ArrayList<>();int unsupported=0;
  for(String l:code){if(l.matches("^\\s*class\\s+.*"))throw new IOException("class");Matcher m=DECL.matcher(l);if(m.matches()){if(names.contains(m.group(1)))throw new IOException("duplicate");names.add(m.group(1));}else if(l.startsWith("@export"))unsupported++;}
  Map<String,String> refs=new HashMap<>();Set<String> props=new HashSet<>();boolean root=false,active=false;String ref=null;
  Pattern attr=Pattern.compile("([A-Za-z_][A-Za-z0-9_]*)=\"([^\"\\\\\\r\\n]*)\""),prop=Pattern.compile("("+NAME+")\\s*=\\s*(.+)"),ext=Pattern.compile("ExtResource\\(\"([^\"\\\\]+)\"\\)");
  for(int i=1;i<lines.length;i++){String s=lines[i].trim();if(s.startsWith("[ext_resource ")){Map<String,String> a=new HashMap<>();Matcher m=attr.matcher(s);while(m.find())a.put(m.group(1),m.group(2));if("Script".equals(a.get("type"))&&a.containsKey("id")&&a.containsKey("path"))if(refs.put(a.get("id"),a.get("path"))!=null)throw new IOException("duplicate");}
   if(s.startsWith("[node ")&&!root){if(!s.matches("\\[node(?: [A-Za-z_][A-Za-z0-9_]*=\"[^\"\\\\\\r\\n]*\")+\\]")||s.contains(" parent=")||!s.contains(" type=")||!s.contains(" name="))throw new IOException("root");root=active=true;continue;}
   if(s.startsWith("["))active=false;if(!active)continue;
   Matcher m=prop.matcher(s);if(!m.matches())continue;String key=m.group(1);if(!props.add(key))throw new IOException("duplicate");
   if(key.equals("script")){Matcher x=ext.matcher(m.group(2));if(!x.matches())throw new IOException("ref");ref=x.group(1);}
  }
  if(!root||ref==null||!("res://"+path).equals(refs.get(ref)))throw new IOException("root script");
  List<String> set=new ArrayList<>(),unset=new ArrayList<>();for(String n:names){if(props.contains(n))set.add(n);else unset.add(n);}
  return "Eksportowane parametry: "+names.size()+", wpisane na korzeniu sceny "+set.size()+", bez jawnej wartości w scenie "+unset.size()+".\nWpisane: "+show(set)+"\nBez wpisu: "+show(unset)+"\nNieobsługiwane deklaracje @export: "+unsupported+". Tylko proste @export var i potwierdzony skrypt korzenia; brak wpisu nie jest błędem oraz nie przesądza o wartości w grze. Niczego nie zmieniłem.";
 }
 static String show(List<String> l){return l.isEmpty()?"—":String.join(", ",l.subList(0,Math.min(l.size(),15)));}
}
