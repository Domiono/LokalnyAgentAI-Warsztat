package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class GodotMasks059 {
 static final String NAME="[A-Za-z_][A-Za-z0-9_-]{0,63}";
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|porównaj|porownaj)\\s+maski\\s+kolizji\\s+("+NAME+")\\s+i\\s+("+NAME+")\\s+w\\s+scenie\\s+([A-Za-z0-9_./-]{1,160}\\.tscn)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3)}:null;}
 static final class Node{String dim;final List<String> layer=new ArrayList<>(),mask=new ArrayList<>();}
 static long val(List<String> l){if(l.size()!=1||!l.get(0).matches("[0-9]{1,10}"))throw new IllegalArgumentException("mask");long x=Long.parseLong(l.get(0));if(x>0xffffffffL)throw new IllegalArgumentException("mask");return x;}
 static Node one(List<Node> n){if(n.size()!=1||n.get(0).dim==null)throw new IllegalArgumentException("node");return n.get(0);}
 static String report(String text,String a,String b){
  if(a.equals(b))throw new IllegalArgumentException("distinct");String[] lines=GodotTracks057.clean(text);if(lines.length==0||!lines[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]"))throw new IllegalArgumentException("scene");
  Map<String,List<Node>> nodes=new HashMap<>();nodes.put(a,new ArrayList<>());nodes.put(b,new ArrayList<>());Node active=null;
  Pattern nm=Pattern.compile("\\bname=\"("+NAME+")\""),attr=Pattern.compile("([A-Za-z_][A-Za-z0-9_]*)=\"[^\"\\\\\\r\\n]*\""),type=Pattern.compile("\\btype=\"(?:CharacterBody|RigidBody|StaticBody|AnimatableBody|Area)(2D|3D)\""),prop=Pattern.compile("(collision_layer|collision_mask)\\s*=\\s*(.*)");
  for(int i=1;i<lines.length;i++){String s=lines[i].trim();if(s.matches("^\\[[A-Za-z_].*")){active=null;if(!s.startsWith("[node "))continue;Matcher n=nm.matcher(s);if(!n.find()||!nodes.containsKey(n.group(1)))continue;Node e=new Node();nodes.get(n.group(1)).add(e);s=s.replaceFirst(" unique_id=[0-9]{1,20}\\]$","]");Matcher m=attr.matcher(s);Set<String> fields=new HashSet<>();boolean duplicate=false;while(m.find())if(!fields.add(m.group(1)))duplicate=true;
   if(duplicate||s.contains("instance=")||!s.matches("\\[node(?: [A-Za-z_][A-Za-z0-9_]*=\"[^\"\\\\\\r\\n]*\")+\\]"))continue;Matcher t=type.matcher(s);if(t.find()){e.dim=t.group(1);active=e;}}
   else if(active!=null){Matcher p=prop.matcher(s);if(p.matches())("collision_layer".equals(p.group(1))?active.layer:active.mask).add(p.group(2));}}
  Node na=one(nodes.get(a)),nb=one(nodes.get(b));if(!na.dim.equals(nb.dim))throw new IllegalArgumentException("dimension");long la=val(na.layer),ma=val(na.mask),lb=val(nb.layer),mb=val(nb.mask),x=ma&lb,y=mb&la;
  return "Filtry kolizji "+na.dim+": "+a+" warstwa "+la+", maska "+ma+"; "+b+" warstwa "+lb+", maska "+mb+".\nMaska "+a+" × warstwa "+b+": "+x+" — "+(x!=0?"zgodne bity":"brak wspólnych bitów")+"\nMaska "+b+" × warstwa "+a+": "+y+" — "+(y!=0?"zgodne bity":"brak wspólnych bitów")+"\nTo tylko jawne 32-bitowe maski, porównanie w obu kierunkach. Nie potwierdzam rzeczywistej kolizji, kształtów, monitorowania ani wartości w chwili gry. Bez zmian pliku.";
 }
}
