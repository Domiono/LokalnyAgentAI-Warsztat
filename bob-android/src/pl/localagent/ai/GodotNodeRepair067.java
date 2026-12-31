package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.*;

final class GodotNodeRepair067 {
 static final String HOLD="Nie potwierdziłem jednej bezpiecznej ścieżki węzła. Scena lub powiązanie skryptu może być niepełne. Niczego nie zmieniłem.",STALE="Scena, skrypty lub zakres projektu zmieniły się podczas kontroli ścieżki. Ponów diagnozę.";
 static final Pattern PATH=Pattern.compile("^\\s*(?:(?:@onready\\s+)?var\\s+[A-Za-z_]\\w*(?:\\s*:\\s*[A-Za-z_]\\w*)?\\s*=\\s*|return\\s+)(?:get_node\\(\\s*\"("+GodotNodes057.PATH+")\"\\s*\\)|\\$([A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*))\\s*(?:#.*)?$");
 static boolean request(String t){return GodotSignalRepair066.has(t,"napraw|popraw|ogarnij|zaradz")&&(GodotSignalRepair066.has(t,"wezel|wezla|wezly|wezlow|wezlem|wezl\\w*|get_node")||GodotSignalRepair066.has(t,"godot")&&GodotSignalRepair066.has(t,"node\\w*"));}
 static IOException bad(){return new IOException(HOLD);}
 static class Root{Set<String> known=new TreeSet<>();List<String> refs=new ArrayList<>();String type,script;}
 static Root rootScript(String scene)throws Exception{
  String[] rows=scene.split("\\r?\\n");if(rows.length>5000||!rows[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]"))throw bad();
  Root r=new Root();Map<String,String[]> refs=new HashMap<>();List<String> assignments=new ArrayList<>();boolean partial=false,current=false;String script=null;
  for(int i=1;i<rows.length;i++){
   String s=rows[i].trim();if(s.startsWith("[")){current=false;
    if(s.startsWith("[ext_resource ")){Map<String,String>a=GodotConnections060.attrs(s);if("Script".equals(a.get("type"))){String p=a.get("path"),id=a.get("id");if(p==null||id==null||!p.startsWith("res://")||refs.put(id,new String[]{p.substring(6),a.containsKey("uid")?"uid":""})!=null)throw bad();r.refs.add(p.substring(6));}}
    else if(s.startsWith("[node ")){Map<String,String>a=GodotConnections060.attrs(s);String name=a.get("name"),parent=a.get("parent"),typ=a.get("type");if(!s.matches(GodotConnections060.NODE)||s.contains("instance=")||s.contains("instance_placeholder=")||typ==null||name==null||!name.matches("[A-Za-z0-9_][A-Za-z0-9_-]*")){partial=true;continue;}if(parent==null){if(r.type!=null)partial=true;else{r.type=typ;current=true;}}else if(r.type!=null&&(parent.equals(".")||r.known.contains(parent))){String path=parent.equals(".")?name:parent+"/"+name;if(!r.known.add(path))partial=true;}else partial=true;}
   }else if(s.matches("^script\\s*=.*")){Matcher m=Pattern.compile("script\\s*=\\s*ExtResource\\(\"([^\"\\\\]+)\"\\)").matcher(s);if(!m.matches())throw bad();assignments.add(m.group(1));if(current){if(script!=null)throw bad();script=m.group(1);}}
  }
  if(r.type==null)throw bad();if(script!=null){String[] link=refs.get(script);if(link==null||!link[1].isEmpty()||partial||Collections.frequency(assignments,script)!=1)throw bad();r.script=link[0];}return r;
 }
 static class Hit{int line;String old,next,newPath;Hit(int i,String o,String n,String p){line=i;old=o;next=n;newPath=p;}}
 static String parent(String p){int i=p.lastIndexOf('/');return i<0?"":p.substring(0,i);}
 static String tail(String p){return p.substring(p.lastIndexOf('/')+1);}
 static List<Hit> inspect(String source,Root root)throws Exception{
  String[] rows=source.split("(?<=\\n)",-1);if(!GodotSignalRepair066.BASE.contains(root.type)||rows.length>5000||source.contains("\"\"\"")||source.contains("'''"))throw bad();
  int ext=0;for(String l:rows)if(l.matches("(?s)^extends\\b.*")){if(!l.trim().equals("extends "+root.type))throw bad();ext++;}
  if(ext!=1||Pattern.compile("(?m)^class\\s|\\b(?:add_child|remove_child|reparent|set_name|queue_free)\\s*\\(|\\bname\\s*=").matcher(source).find())throw bad();List<Hit> hits=new ArrayList<>();
  for(int i=0;i<rows.length;i++){Matcher m=PATH.matcher(rows[i].replaceFirst("[\\r\\n]+$",""));if(!m.matches())continue;int ix=m.group(1)!=null?1:2;String old=m.group(ix);if(root.known.contains(old))continue;
   List<String> options=new ArrayList<>();for(String p:root.known){int d=GodotSignalRepair066.distance(tail(old),tail(p));if(parent(old).equals(parent(p))&&tail(old).length()>=4&&d>=1&&d<=2)options.add(p);}if(options.size()!=1)throw bad();String next=options.get(0);if(ix==2&&!next.matches("[A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*"))throw bad();String[] copy=rows.clone();copy[i]=rows[i].substring(0,m.start(ix))+next+rows[i].substring(m.end(ix));hits.add(new Hit(i+1,old,String.join("",copy),next));
  }return hits;
 }
 static GodotSignalRepair066.Result scan(Set<String> paths,Map<String,String> sources,String project,String text)throws Exception{
  List<String> refs=new ArrayList<>(),scenes=new ArrayList<>(),hitScenes=new ArrayList<>(),hitScripts=new ArrayList<>();List<Root> roots=new ArrayList<>(),hitRoots=new ArrayList<>();List<Hit> hits=new ArrayList<>();boolean uncertain=false;
  for(Map.Entry<String,String> e:sources.entrySet())if(e.getKey().endsWith(".tscn")){try{Root r=rootScript(e.getValue());refs.addAll(r.refs);if(r.script!=null){if(!sources.containsKey(r.script))throw bad();roots.add(r);scenes.add(e.getKey());}}catch(Exception ex){uncertain=true;}}
  for(int i=0;i<roots.size();i++){Root r=roots.get(i);try{List<Hit> found=inspect(sources.get(r.script),r);if(!found.isEmpty()&&Collections.frequency(refs,r.script)!=1)throw bad();for(Hit h:found){hits.add(h);hitScenes.add(scenes.get(i));hitScripts.add(r.script);hitRoots.add(r);}}catch(Exception ex){uncertain=true;}}
  if(hits.isEmpty()&&!uncertain)return null;
  if(uncertain||hits.size()!=1)return new GodotSignalRepair066.Result(HOLD,null,null,null);
  Hit h=hits.get(0);String p=hitScripts.get(0),scene=hitScenes.get(0);if(!inspect(h.next,hitRoots.get(0)).isEmpty())return new GodotSignalRepair066.Result(HOLD,null,null,null);
  StringBuilder marks=new StringBuilder(project).append('\n').append(text).append('\n');for(String q:paths)marks.append(q).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');
  String answer="Znalazłem brakującą statyczną ścieżkę węzła "+h.old+" w "+p+":"+h.line+". Skrypt jest przypisany do korzenia sceny "+scene+"; jedyna podobna ścieżka w tym samym rodzicu to "+h.newPath+". Przygotowałem zmianę jednego literału. Kontrola statyczna, nie test silnika. Zatwierdź zapis.";
  return new GodotSignalRepair066.Result(answer,p,h.next,GodotSignalRepair066.hash(marks.toString()+p+"\n"+GodotSignalRepair066.hash(h.next)));
 }
}
