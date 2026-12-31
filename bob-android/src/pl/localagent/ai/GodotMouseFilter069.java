package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;
/** Actual connected button that explicitly ignores pointer input, no arbitrary scene execution. */
final class GodotMouseFilter069 {
 static final String HOLD="Nie potwierdziłem jednego bezpiecznego ustawienia kliknięcia. Scena ma dodatkowe elementy lub niejednoznaczne właściwości. Niczego nie zmieniłem.";
 static final Set<String> OFFSETS=new HashSet<>(Arrays.asList("offset_left","offset_top","offset_right","offset_bottom"));
 static boolean has(String t,String r){return Pattern.compile(r).matcher(t).find();}
 static boolean request(String text){
  if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;
  String t=NaturalChat.fold(text);return has(t,"\\bklik\\w*\\b")&&has(t,"\\b(?:nie reaguje|nie dziala|nic sie nie dzieje)\\b")&&has(t,"\\b(?:napraw\\w*|popraw\\w*|ogarnij|sprawdz\\w*|znajdz przyczyn\\w*)\\b")&&!has(t,"\\b(?:a potem|nastepnie|rownoczesnie|oraz)\\b");
 }
 static IOException bad(){return new IOException(HOLD);}
 static Map<String,String> props(List<String> rows,String...extra)throws Exception{
  Set<String> allowed=new HashSet<>(OFFSETS);allowed.addAll(Arrays.asList(extra));Map<String,String> out=new TreeMap<>();
  for(String row:rows){if(row.isEmpty()||row.startsWith(";"))continue;Matcher m=Pattern.compile("([a-z_]+)\\s*=\\s*(.+)").matcher(row);if(!m.matches()||!allowed.contains(m.group(1))||out.put(m.group(1),m.group(2))!=null)throw bad();}return out;
 }
 static double[] rect(Map<String,String> p)throws Exception{
  double[] r=new double[4];String[] keys={"offset_left","offset_top","offset_right","offset_bottom"};for(int i=0;i<4;i++){String v=p.getOrDefault(keys[i],"0");if(!v.matches("\\d{1,4}(?:\\.\\d{1,4})?"))throw bad();r[i]=Double.parseDouble(v);}if(r[2]<=r[0]||r[3]<=r[1])throw bad();return r;
 }
 static String replace(String scene,String button)throws Exception{
  if(scene.replace("\r\n","").contains("\r")||scene.contains("\r\n")&&scene.replace("\r\n","").contains("\n"))throw bad();
  String[] rows=scene.split("(?<=\\n)",-1);boolean current=false;int count=0;StringBuilder out=new StringBuilder();
  for(String row:rows){String s=row.trim();if(s.startsWith("["))current=s.equals("[node name=\""+button+"\" type=\"Button\" parent=\".\"]");
   else if(current&&s.matches("mouse_filter\\s*=\\s*2")){int j=row.indexOf('2',row.indexOf('=')+1);if(j<0)throw bad();row=row.substring(0,j)+"0"+row.substring(j+1);count++;}out.append(row);}
  if(count!=1||scene.equals(out.toString()))throw bad();return out.toString();
 }
 static GodotSignalRepair066.Result scan(Set<String> paths,Map<String,String> sources,String project,String goal)throws Exception{
  List<String> refs=new ArrayList<>(),scenes=new ArrayList<>();List<GodotNodeRepair067.Root> roots=new ArrayList<>();boolean observed=false,uncertain=false;int hits=0;GodotSignalRepair066.Result result=null;
  for(Map.Entry<String,String> e:sources.entrySet())if(e.getKey().endsWith(".tscn"))try{GodotNodeRepair067.Root r=GodotNodeRepair067.rootScript(e.getValue());refs.addAll(r.refs);if(r.script!=null){if(!sources.containsKey(r.script))throw bad();roots.add(r);scenes.add(e.getKey());}}catch(Exception e1){uncertain=true;}
  for(int i=0;i<roots.size();i++){
   GodotNodeRepair067.Root r=roots.get(i);if(!"Control".equals(r.type))continue;String path=scenes.get(i),scene=sources.get(path);GodotMissingSignal068.Handler h=GodotMissingSignal068.handler(sources.get(r.script),r.type);if(h==null)continue;GodotMissingSignal068.Tree tree;
   try{tree=GodotMissingSignal068.nodes(scene);}catch(Exception e){uncertain=true;continue;}if(tree.connections.isEmpty())continue;
   List<String> buttons=new ArrayList<>();for(Map.Entry<String,GodotMissingSignal068.Node> e:tree.nodes.entrySet())if("Button".equals(e.getValue().type)&&e.getValue().body.stream().anyMatch(x->x.matches("mouse_filter\\s*=\\s*2")))buttons.add(e.getKey());if(buttons.isEmpty())continue;observed=true;
   try{
    if(buttons.size()!=1||tree.nodes.size()!=3||!r.refs.equals(Collections.singletonList(r.script))||Collections.frequency(refs,r.script)!=1)throw bad();
    String button=buttons.get(0);GodotMissingSignal068.Node label=tree.nodes.get(h.label),bn=tree.nodes.get(button);
    if(button.contains("/")||h.label.contains("/")||button.equals(h.label)||label==null||!"Label".equals(label.type)||!h.method.equals("_on_"+GodotSignalRepair066.snake(button)+"_pressed"))throw bad();
    if(!tree.connections.equals(Collections.singletonList(GodotMissingSignal068.connection(button,h.method))))throw bad();
    List<GodotMissingSignal068.Section> ss=GodotMissingSignal068.sections(scene);if(ss.size()!=6||ss.stream().filter(x->x.header.startsWith("[ext_resource type=\"Script\" ")).count()!=1||ss.stream().anyMatch(x->x.header.startsWith("[sub_resource ")||x.header.startsWith("[connection ")&&x.body.stream().anyMatch(y->!y.isEmpty()&&!y.startsWith(";"))))throw bad();
    Map<String,String> rp=props(tree.nodes.get(".").body,"script"),bp=props(bn.body,"text","mouse_filter","visible","disabled"),lp=props(label.body,"text","mouse_filter");
    if(!"2".equals(bp.get("mouse_filter"))||!"true".equals(bp.getOrDefault("visible","true"))||!"false".equals(bp.getOrDefault("disabled","false"))||!"2".equals(lp.get("mouse_filter")))throw bad();
    double[] rr=rect(rp),br=rect(bp),lr=rect(lp);
    if(!(rr[0]<=br[0]&&br[0]<br[2]&&br[2]<=rr[2]&&rr[1]<=br[1]&&br[1]<br[3]&&br[3]<=rr[3])||!(br[2]<=lr[0]||lr[2]<=br[0]||br[3]<=lr[1]||lr[3]<=br[1]))throw bad();
    String old=GodotMissingSignal068.text(label.body);if(old==null||old.equals(h.value))throw bad();
    String next=replace(scene,button);if(!"0".equals(props(GodotMissingSignal068.nodes(next).nodes.get(button).body,"text","mouse_filter","visible","disabled").get("mouse_filter")))throw bad();
    StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(String q:paths)marks.append(q).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');
    String message="W "+path+" przycisk "+button+" ma prawidłowe połączenie pressed, ale ignoruje zdarzenia myszy (mouse_filter=2). Istniejąca metoda w "+r.script+" zmienia napis w "+h.label+"; nie znalazłem innego nakładającego się elementu tej sceny. Proponuję zmienić tylko sposób odbioru kliknięcia. Kontrola statyczna, nie test silnika.";
    result=new GodotSignalRepair066.Result(message,path,next,"mouse_filter069:"+GodotSignalRepair066.hash(marks.toString()+path+"\n"+GodotSignalRepair066.hash(next)));hits++;
   }catch(Exception e){uncertain=true;}
  }
  if(!observed)return null;
  if(has(sources.getOrDefault("project.godot",""),"(?m)^\\s*\\[autoload\\]\\s*$"))uncertain=true;
  return uncertain||hits!=1?new GodotSignalRepair066.Result(HOLD,null,null,null):result;
 }
}
