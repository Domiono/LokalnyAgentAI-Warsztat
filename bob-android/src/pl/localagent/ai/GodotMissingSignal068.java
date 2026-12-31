package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
/** One missing Button.pressed connection with an exact existing root handler and Label effect. */
final class GodotMissingSignal068{
 static final String HOLD="Nie potwierdziłem jednego brakującego połączenia przycisku z istniejącą metodą. Niczego nie zmieniłem.";
 static final Set<String> BUTTONS=new HashSet<>(Arrays.asList("Button","TextureButton")),LABELS=new HashSet<>(Arrays.asList("Label","RichTextLabel"));
 static final Pattern HEADER=Pattern.compile("\\[(?:gd_scene|ext_resource|sub_resource|node|connection)(?: [^\\]\\r\\n]+)?\\]");
 static final String LITERAL="[^\"\\\\\\r\\n\\x00-\\x1f]{1,120}";
 static final Pattern ASSIGN=Pattern.compile("[ \\t]+(?:\\$([A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*)|get_node\\(\"("+GodotNodes057.PATH+")\"\\))\\.text\\s*=\\s*\"("+LITERAL+")\"");
 static boolean request(String text){
  if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;
  String t=NaturalChat.fold(text);return Pattern.compile("\\b(?:przycisk\\w*|klik\\w*)\\b").matcher(t).find()&&DiagnosisProtocol.symptom(text)&&Pattern.compile("\\b(?:napraw\\w*|popraw\\w*|ogarnij|zaradz\\w*|sprawdz\\w*|znajdz przyczyn\\w*)\\b").matcher(t).find();
 }
 static IOException bad(){return new IOException(HOLD);}
 static class Section{String header;List<String> body=new ArrayList<>();Section(String h){header=h;}}
 static List<Section> sections(String source)throws Exception{
  List<Section> out=new ArrayList<>();Section cur=null;for(String line:GodotTracks057.clean(source)){
   String s=line.trim();if(HEADER.matcher(s).matches()){cur=new Section(s);out.add(cur);}else if(cur==null){if(!s.isEmpty())throw bad();}else cur.body.add(s);
  }return out;
 }
 static class Node{String type;List<String> body;Node(String t,List<String> b){type=t;body=b;}}
 static class Tree{Map<String,Node> nodes=new TreeMap<>();List<String> connections=new ArrayList<>();}
 static Tree nodes(String scene)throws Exception{
  Tree tree=new Tree();
  for(Section s:sections(scene)){
   if(s.header.startsWith("[connection ")){tree.connections.add(s.header);continue;}
   if(!s.header.startsWith("[node "))continue;
   Map<String,String> a=GodotConnections060.attrs(s.header);String parent=a.get("parent"),p=parent==null?".":parent.equals(".")?a.get("name"):parent+"/"+a.get("name");
   if(tree.nodes.put(p,new Node(a.get("type"),s.body))!=null)throw bad();
  }return tree;
 }
 static class Handler{String method,label,value;int line;Handler(String m,String l,String v,int i){method=m;label=l;value=v;line=i;}}
 static Handler handler(String source,String type){
  if(!GodotSignalRepair066.BASE.contains(type))return null;
  List<String> rows=new ArrayList<>();List<Integer> lines=new ArrayList<>();int i=0;
  for(String s:source.replace("\r\n","\n").split("\n",-1)){i++;if(!s.trim().isEmpty()&&!s.trim().startsWith("#")){rows.add(s.replaceFirst("[ \\t]+$",""));lines.add(i);}}
  if(rows.size()!=3||!rows.get(0).equals("extends "+type))return null;
  Matcher f=Pattern.compile("func (_on_[A-Za-z0-9_]+_pressed)\\(\\):").matcher(rows.get(1)),a=ASSIGN.matcher(rows.get(2));
  if(!f.matches()||!a.matches())return null;return new Handler(f.group(1),a.group(1)!=null?a.group(1):a.group(2),a.group(3),lines.get(1));
 }
 static String text(List<String> body){
  String found=null;for(String row:body)if(Pattern.compile("^text\\s*=").matcher(row).find()){
   Matcher m=Pattern.compile("text\\s*=\\s*\"([^\"\\\\\\r\\n\\x00-\\x1f]{0,120})\"").matcher(row);
   if(found!=null||!m.matches())return null;found=m.group(1);
  }return found;
 }
 static String connection(String button,String method){return "[connection signal=\"pressed\" from=\""+button+"\" to=\".\" method=\""+method+"\"]";}
 static String append(String scene,String button,String method)throws Exception{
  if(scene.replace("\r\n","").contains("\r"))throw bad();
  String nl=scene.contains("\r\n")?"\r\n":"\n";
  if(nl.equals("\r\n")&&scene.replace("\r\n","").contains("\n"))throw bad();
  return scene+(scene.endsWith(nl)?"":nl)+nl+connection(button,method)+nl;
 }
 static GodotSignalRepair066.Result scan(Set<String> paths,Map<String,String> sources,String project,String goal)throws Exception{
  List<String> refs=new ArrayList<>(),scenes=new ArrayList<>();List<GodotNodeRepair067.Root> roots=new ArrayList<>();boolean uncertain=false,observed=false;
  for(Map.Entry<String,String> e:sources.entrySet())if(e.getKey().endsWith(".tscn"))try{GodotNodeRepair067.Root r=GodotNodeRepair067.rootScript(e.getValue());refs.addAll(r.refs);if(r.script!=null){if(!sources.containsKey(r.script))throw bad();roots.add(r);scenes.add(e.getKey());}}catch(Exception e1){uncertain=true;}
  GodotSignalRepair066.Result result=null;int hits=0;
  for(int i=0;i<roots.size();i++){
   GodotNodeRepair067.Root r=roots.get(i);String scene=scenes.get(i),src=sources.get(r.script);Handler h=handler(src,r.type);if(h==null)continue;Tree tree;
   try{tree=nodes(sources.get(scene));}catch(Exception e){uncertain=true;observed=true;continue;}
   if(!tree.connections.isEmpty())continue;observed=true;
   List<String> buttons=new ArrayList<>();for(Map.Entry<String,Node> e:tree.nodes.entrySet())if(!e.getKey().equals(".")&&BUTTONS.contains(e.getValue().type))buttons.add(e.getKey());
   if(buttons.size()!=1||!r.refs.equals(Collections.singletonList(r.script))||Collections.frequency(refs,r.script)!=1){uncertain=true;continue;}
   String button=buttons.get(0);Node label=tree.nodes.get(h.label),bn=tree.nodes.get(button);
   if(!h.method.equals("_on_"+GodotSignalRepair066.snake(button.substring(button.lastIndexOf('/')+1))+"_pressed")||label==null||!LABELS.contains(label.type)){uncertain=true;continue;}
   boolean disabled=bn.body.stream().anyMatch(x->x.matches("(?:disabled\\s*=\\s*true|visible\\s*=\\s*false|mouse_filter\\s*=\\s*2)"));String old=text(label.body);
   if(disabled||old==null||old.equals(h.value)){uncertain=true;continue;}
   String next;try{next=append(sources.get(scene),button,h.method);if(!nodes(next).connections.equals(Collections.singletonList(connection(button,h.method))))throw bad();}
   catch(Exception e){uncertain=true;continue;}
   StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(String q:paths)marks.append(q).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');
   String message="W "+scene+" przycisk "+button+" nie ma połączenia sygnału pressed. Istnieje dokładnie dopasowana metoda "+h.method+" w "+r.script+":"+h.line+", która zmienia napis w rzeczywistym węźle "+h.label+". Proponuję dopisać jedno połączenie do tej metody. Nie zmieniam skryptu ani pozostałych elementów sceny. Kontrola statyczna, nie test silnika.";
   result=new GodotSignalRepair066.Result(message,scene,next,"missing_signal068:"+GodotSignalRepair066.hash(marks.toString()+scene+"\n"+GodotSignalRepair066.hash(next)));hits++;
  }
  if(!observed)return null;
  if(Pattern.compile("(?m)^\\s*\\[autoload\\]\\s*$").matcher(sources.getOrDefault("project.godot","")).find())uncertain=true;
  return uncertain||hits!=1?new GodotSignalRepair066.Result(HOLD,null,null,null):result;
 }
}
