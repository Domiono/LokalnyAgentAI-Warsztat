package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
/** Exact local scene AnimationLibrary playback repair; no engine/project execution. */
final class AnimationNameGoal068{
 static final String HOLD="Nie potwierdziłem jednej lokalnej nazwy animacji w rzeczywiście przypisanej bibliotece. Niczego nie zmieniłem.";
 static final String ID="[A-Za-z0-9_][A-Za-z0-9_-]{0,63}",CLIP="[A-Za-z][A-Za-z0-9_]{3,63}";
 static final Pattern HEADER=Pattern.compile("\\[(?:gd_scene|ext_resource|sub_resource|node|connection)(?: [^\\]\\r\\n]+)?\\]");
 static final Pattern CALL=Pattern.compile("[ \\t]+(?:\\$([A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*)|get_node\\(\"("+GodotNodes057.PATH+")\"\\))\\.play\\(\"("+CLIP+")\"\\)");
 static boolean request(String text){
  if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;
  String t=NaturalChat.fold(text);return Pattern.compile("\\banimac\\w*\\b").matcher(t).find()&&(DiagnosisProtocol.symptom(text)||Pattern.compile("\\bnie odtwarza\\w*\\b").matcher(t).find())&&Pattern.compile("\\b(?:napraw\\w*|popraw\\w*|ogarnij|zaradz\\w*|sprawdz\\w*|znajdz przyczyn\\w*)\\b").matcher(t).find();
 }
 static boolean related(String goal,String name){
  String t=NaturalChat.fold(goal),n=NaturalChat.fold(name);String[][] pairs={{"\\bchod\\w*\\b","walk|gait|chod"},{"\\bbieg\\w*\\b","run|sprint|bieg"},{"\\bskok\\w*\\b|\\bskacz\\w*\\b","jump|skok"}};
  for(String[] pair:pairs)if(Pattern.compile(pair[0]).matcher(t).find()&&!Pattern.compile(pair[1]).matcher(n).find())return false;return true;
 }
 static IOException bad(){return new IOException(HOLD);}
 static class Section{String header;List<String> body=new ArrayList<>();Section(String h){header=h;}}
 static List<Section> sections(String source)throws Exception{
  List<Section> out=new ArrayList<>();Section cur=null;for(String line:GodotTracks057.clean(source)){
   String s=line.trim();if(HEADER.matcher(s).matches()){cur=new Section(s);out.add(cur);}else if(cur==null){if(!s.isEmpty())throw bad();}else cur.body.add(s);
  }return out;
 }
 static Map<String,String> mapping(List<String> body,String prop,String kp)throws Exception{
  int found=-1;for(int i=0;i<body.size();i++)if(Pattern.compile("^"+Pattern.quote(prop)+"\\s*=").matcher(body.get(i)).find()){if(found!=-1)throw bad();found=i;}
  if(found<0)throw bad();StringBuilder b=new StringBuilder(body.get(found));
  if(!body.get(found).endsWith("}"))for(int i=found+1;i<body.size();i++){String s=body.get(i);b.append(' ').append(s);if(s.endsWith("}"))break;}
  Matcher m=Pattern.compile(Pattern.quote(prop)+"\\s*=\\s*\\{\\s*(.*?)\\s*\\}").matcher(b.toString());if(!m.matches())throw bad();
  Map<String,String> pairs=new TreeMap<>();Pattern pair=Pattern.compile("\\s*&?\"("+kp+")\"\\s*:\\s*SubResource\\(\"("+ID+")\"\\)\\s*");
  for(String item:m.group(1).split(",",-1)){Matcher r=pair.matcher(item);if(!r.matches()||pairs.size()>=8||pairs.put(r.group(1),r.group(2))!=null)throw bad();}return pairs;
 }
 static class Resource{String type;List<String> body;Resource(String t,List<String> b){type=t;body=b;}}
 static Set<String> names(String scene,String path)throws Exception{
  Map<String,Resource> sub=new TreeMap<>(),nodes=new TreeMap<>();
  for(Section s:sections(scene)){
   if(s.header.startsWith("[sub_resource ")){Map<String,String>a=GodotConnections060.attrs(s.header);if(!a.keySet().equals(new HashSet<>(Arrays.asList("type","id")))||sub.put(a.get("id"),new Resource(a.get("type"),s.body))!=null)throw bad();}
   else if(s.header.startsWith("[node ")){Map<String,String>a=GodotConnections060.attrs(s.header);String parent=a.get("parent"),p=parent==null?".":parent.equals(".")?a.get("name"):parent+"/"+a.get("name");if(nodes.put(p,new Resource(a.get("type"),s.body))!=null)throw bad();}
  }
  Resource node=nodes.get(path);if(node==null||!"AnimationPlayer".equals(node.type))throw bad();
  for(String line:node.body)if(Pattern.compile("^script\\s*=").matcher(line).find())throw bad();
  Map<String,String> lib=mapping(node.body,"libraries","");if(!lib.keySet().equals(Collections.singleton("")))throw bad();
  Resource library=sub.get(lib.get(""));if(library==null||!"AnimationLibrary".equals(library.type))throw bad();
  Map<String,String> clips=mapping(library.body,"_data",CLIP);
  for(String id:clips.values())if(sub.get(id)==null||!"Animation".equals(sub.get(id).type))throw bad();
  return clips.keySet();
 }
 static class Call{final String path,old;final int line;Call(String p,String o,int l){path=p;old=o;line=l;}}
 static Call call(String source,String type){
  if(!GodotSignalRepair066.BASE.contains(type))return null;
  List<String> rows=new ArrayList<>();List<Integer> lines=new ArrayList<>();int i=0;for(String s:source.replace("\r\n","\n").split("\n",-1)){i++;if(!s.trim().isEmpty()&&!s.trim().startsWith("#")){rows.add(s.replaceFirst("[ \\t]+$",""));lines.add(i);}}
  if(rows.size()!=3||!rows.get(0).equals("extends "+type)||!rows.get(1).matches("func [A-Za-z_]\\w*\\(\\):"))return null;
  Matcher m=CALL.matcher(rows.get(2));return m.matches()?new Call(m.group(1)!=null?m.group(1):m.group(2),m.group(3),lines.get(2)):null;
 }
 static String replace(String src,Call c,String next,String type){
  String[] rows=src.split("(?<=\\n)",-1);if(c.line<1||c.line>rows.length)return null;String token="\""+c.old+"\"",row=rows[c.line-1];
  if(row.indexOf(token)<0||row.indexOf(token)!=row.lastIndexOf(token))return null;rows[c.line-1]=row.replace(token,"\""+next+"\"");String result=String.join("",rows);Call live=call(result,type);
  return live!=null&&live.path.equals(c.path)&&live.old.equals(next)&&live.line==c.line?result:null;
 }
 static GodotSignalRepair066.Result scan(Set<String> paths,Map<String,String> sources,String project,String goal)throws Exception{
  List<String> refs=new ArrayList<>(),scenes=new ArrayList<>();List<GodotNodeRepair067.Root> roots=new ArrayList<>();boolean uncertain=false,observed=false;
  for(Map.Entry<String,String> e:sources.entrySet())if(e.getKey().endsWith(".tscn"))try{GodotNodeRepair067.Root r=GodotNodeRepair067.rootScript(e.getValue());refs.addAll(r.refs);if(r.script!=null){if(!r.refs.equals(Collections.singletonList(r.script)))uncertain=true;if(!sources.containsKey(r.script))throw bad();roots.add(r);scenes.add(e.getKey());}}catch(Exception e1){uncertain=true;}
  GodotSignalRepair066.Result result=null;int hits=0;
  for(int i=0;i<roots.size();i++){
   GodotNodeRepair067.Root root=roots.get(i);String scene=scenes.get(i),src=sources.get(root.script);
   Call c=call(src,root.type);if(c==null)continue;Set<String> names;
   try{names=names(sources.get(scene),c.path);}catch(Exception e){observed=true;uncertain=true;continue;}
   if(names.contains(c.old))continue;observed=true;
   List<String> near=new ArrayList<>();for(String n:names){int d=GodotSignalRepair066.distance(c.old,n);if(d>=1&&d<=2)near.add(n);}
   if(Collections.frequency(refs,root.script)!=1||near.size()!=1||!related(goal,near.get(0))){uncertain=true;continue;}
   String n=near.get(0),next=replace(src,c,n,root.type);if(next==null){uncertain=true;continue;}
   StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(String q:paths)marks.append(q).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');
   String message=root.script+":"+c.line+" próbuje odtworzyć "+c.old+", ale w "+scene+" węzeł "+c.path+" ma w przypisanej bibliotece jedną podobną animację "+n+". Potwierdziłem nazwę w rzeczywistych deklaracjach sceny. Zmiana dotyczy jednego literału; klipy pozostają bez zmian. Kontrola statyczna, nie test silnika.";
   result=new GodotSignalRepair066.Result(message,root.script,next,"animation068:"+GodotSignalRepair066.hash(marks.toString()+root.script+"\n"+GodotSignalRepair066.hash(next)));hits++;
  }
  if(!observed)return null;
  if(Pattern.compile("(?m)^\\s*\\[autoload\\]\\s*$").matcher(sources.getOrDefault("project.godot","")).find())uncertain=true;
  return uncertain||hits!=1?new GodotSignalRepair066.Result(HOLD,null,null,null):result;
 }
}
