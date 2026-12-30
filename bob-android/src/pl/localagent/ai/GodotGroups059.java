package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotGroups059 {
 static final String NAME="[A-Za-z_][A-Za-z0-9_-]{0,63}";
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|zweryfikuj)\\s+grupy\\s+skryptu\\s+([A-Za-z0-9_./-]{1,160}\\.gd)\\s+w\\s+scenie\\s+([A-Za-z0-9_./-]{1,160}\\.tscn)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static final Pattern HEADER=Pattern.compile("\\[node(?: [A-Za-z_][A-Za-z0-9_]*=\"[^\"\\\\\\r\\n]*\"| unique_id=[0-9]{1,20})+(?: groups=\\[(?:\""+NAME+"\"(?:\\s*,\\s*\""+NAME+"\")*)?\\])?\\]");
 static final Pattern GROUP=Pattern.compile(" groups=\\[([^\\]]*)\\]\\]$"),ITEM=Pattern.compile("\"("+NAME+")\"");
 static final Pattern CALL=Pattern.compile("^\\s*(?:(?:@onready\\s+)?var\\s+[A-Za-z_]\\w*(?:\\s*:\\s*[A-Za-z_]\\w*)?\\s*(?::?=)\\s*|return\\s+)get_tree\\(\\)\\.(?:get_nodes_in_group|get_first_node_in_group|has_group)\\(\\s*&?\"("+NAME+")\"\\s*\\)\\s*(?:#.*)?$");
 static String[] clean(String s)throws Exception{if(s.getBytes(java.nio.charset.StandardCharsets.UTF_8).length>80000||s.contains("-----BEGIN ")&&s.contains("PRIVATE KEY-----"))throw new IOException("limit");if(s.startsWith("\uFEFF"))s=s.substring(1);String[] lines=s.split("\\r?\\n");if(lines.length>5000)throw new IOException("limit");for(String line:lines){boolean quote=false,escape=false;for(int j=0;j<line.length();j++){char c=line.charAt(j);if(escape){escape=false;continue;}if(quote&&c=='\\'){escape=true;continue;}if(!quote&&c==';')break;if(c=='"')quote=!quote;}if(quote)throw new IOException("multiline");}return lines;}
 static String report(String script,String scene)throws Exception{
  String[] sl=clean(scene),code=clean(script);if(sl.length==0||!sl[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]")||script.contains("\"\"\"")||script.contains("'''"))throw new IOException("format");
  Map<String,Integer> seen=new HashMap<>();int nodes=0,held=0,present=0,missing=0;List<String> rows=new ArrayList<>();
  for(int i=1;i<sl.length;i++){String s=sl[i].trim();if(!s.startsWith("[node "))continue;if(!HEADER.matcher(s).matches()||!s.contains(" name=\"")||!s.contains(" type=\"")){held++;continue;}nodes++;Matcher g=GROUP.matcher(s);if(g.find()){Set<String> names=new HashSet<>();Matcher m=ITEM.matcher(g.group(1));while(m.find())names.add(m.group(1));for(String name:names)seen.put(name,seen.getOrDefault(name,0)+1);}}
  if(nodes==0)throw new IOException("nodes");
  for(int i=0;i<code.length;i++){Matcher m=CALL.matcher(code[i]);if(!m.matches())continue;String name=m.group(1);int count=seen.getOrDefault(name,0);if(count>0)present++;else missing++;if(rows.size()<12&&!Pattern.compile("secret|token|password|credential|private_key|pesel",Pattern.CASE_INSENSITIVE).matcher(name).find()&&ProjectReadPolicy.scrub(name).equals(name))rows.add("• wiersz "+(i+1)+": "+name+" — "+(count>0?"jawne węzły "+count:"brak jawnej deklaracji"));}
  String out="Grupy Godot w scenie: "+seen.size()+", sprawdzone węzły "+nodes+", niepotwierdzone nagłówki "+held+". Wywołania z jawną grupą "+present+", bez jawnej deklaracji "+missing+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);
  return out+"\nTylko literalne get_tree().get_nodes_in_group / get_first_node_in_group / has_group i jawne nagłówki sceny. Grupy mogą być dodane dynamicznie lub pochodzić z innych scen; brak deklaracji nie dowodzi błędu. Pliki bez zmian.";
 }
}
