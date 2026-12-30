package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class GodotTracks057{
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|zweryfikuj)\\s+(?:cele|ścieżki|sciezki)\\s+(?:ścieżek|sciezek|tracków|trackow)?\\s*animacji\\s+([A-Za-z0-9_./-]{1,160}\\.tres)\\s+w\\s+scenie\\s+([A-Za-z0-9_./-]{1,160}\\.tscn)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String[] clean(String s){
  if(s.length()>80000||(s.contains("-----BEGIN ")&&s.contains("PRIVATE KEY-----")))throw new IllegalArgumentException("limit");
  if(s.startsWith("\ufeff"))s=s.substring(1);
  String[] lines=s.split("\\r\\n|\\r|\\n",-1);
  if(lines.length>5000)throw new IllegalArgumentException("limit");
  for(String raw:lines){boolean quoted=false,escaped=false;for(int i=0;i<raw.length();i++){char c=raw.charAt(i);if(escaped){escaped=false;continue;}if(quoted&&c=='\\'){escaped=true;continue;}if(!quoted&&c==';')break;if(c=='"')quoted=!quoted;}if(quoted)throw new IllegalArgumentException("multiline");}
  return lines;
 }
 static String report(String animation,String scene){
  String[] lines=clean(animation),sl=clean(scene);
  if(!lines[0].matches("\\[gd_resource type=\"Animation\"(?: [^\\]]+)?\\]")||!sl[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]"))throw new IllegalArgumentException("resource");
  Set<String> known=new HashSet<>();boolean root=false,partial=false;
  Pattern attr=Pattern.compile("([A-Za-z_][A-Za-z0-9_]*)=\"([^\"\\\\\\r\\n]*)\"");
  String header="\\[node(?: [A-Za-z_][A-Za-z0-9_]*=\"[^\"\\\\\\r\\n]*\")+\\]";
  for(int i=1;i<sl.length;i++){
   String s=sl[i];if(!s.startsWith("[node "))continue;s=s.replaceFirst(" unique_id=[0-9]{1,20}\\]$","]");
   Map<String,String> a=new HashMap<>();Matcher m=attr.matcher(s);boolean dup=false;while(m.find())if(a.put(m.group(1),m.group(2))!=null)dup=true;
   String name=a.get("name"),parent=a.get("parent");
   if(dup||s.contains("instance=")||s.contains("instance_placeholder=")||!s.matches(header)||name==null||!name.matches("[A-Za-z0-9_][A-Za-z0-9_-]*")||!a.containsKey("type")){partial=true;continue;}
   if(parent==null){if(root)partial=true;else root=true;}
   else if(root&&(parent.equals(".")||known.contains(parent))){if(!known.add(parent.equals(".")?name:parent+"/"+name))partial=true;}
   else partial=true;
  }
  if(!root)throw new IllegalArgumentException("root");
  TreeSet<Integer> decl=new TreeSet<>();Map<Integer,String> paths=new HashMap<>();Map<Integer,Integer> nums=new HashMap<>();boolean active=false,seen=false;
  Pattern start=Pattern.compile("^tracks/([0-9]{1,4})/"),pathLine=Pattern.compile("^tracks/[0-9]{1,4}/path\\s*="),literal=Pattern.compile("tracks/[0-9]{1,4}/path\\s*=\\s*NodePath\\(\"([^\"\\\\\\r\\n]{1,250})\"\\)");
  for(int i=1;i<lines.length;i++){String line=lines[i];if(line.matches("^\\[[A-Za-z_].*")){active=line.equals("[resource]");if(active){if(seen)throw new IllegalArgumentException("duplicate");seen=true;}}if(!active)continue;
   Matcher m=start.matcher(line);if(!m.find())continue;int k=Integer.parseInt(m.group(1));decl.add(k);
   if(pathLine.matcher(line).find()){if(nums.containsKey(k))throw new IllegalArgumentException("duplicate");nums.put(k,i+1);Matcher v=literal.matcher(line);paths.put(k,v.matches()?v.group(1).split(":",2)[0]:null);}
  }
  if(!seen||decl.isEmpty()||decl.size()>250)throw new IllegalArgumentException("tracks");
  int present=0,missing=0,unknown=0;List<String> rows=new ArrayList<>();
  for(int k:decl){String p=paths.get(k);if(".".equals(p)||(p!=null&&known.contains(p)))present++;else if(partial||p==null||!p.matches(GodotNodes057.PATH))unknown++;else{missing++;if(rows.size()<10)rows.add("• ścieżka "+k+" (wiersz "+nums.get(k)+")");}}
  return "Cele ścieżek animacji: obecne węzły "+present+", brak w deklaracjach "+missing+", niepotwierdzone "+unknown+"."+(rows.isEmpty()?"":"\n"+String.join("\n",rows))+"\nZałożenie: AnimationPlayer używa korzenia wskazanej sceny jako root_node. Tylko nazwy węzłów; nie potwierdzam kości, właściwości, klatek, instancjonowania ani odtwarzania. Pliki bez zmian.";
 }
}
