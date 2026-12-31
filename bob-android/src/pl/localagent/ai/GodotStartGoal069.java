package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
/** Reviewed literal Godot startup config correction; existing dependency walk. */
final class GodotStartGoal069 {
 static final String HOLD="Nie potwierdziłem jednego brakującego punktu startowego Godot i jednoznacznej lokalnej ścieżki zastępczej. Niczego nie zmieniłem.",STALE="Konfiguracja startowa, zależności lub zakres projektu Godot zmieniły się podczas kontroli. Ponów diagnozę.";
 static final String PATH="[A-Za-z0-9_-][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\\.(?:tscn|gd)";
 static final Pattern SECTION=Pattern.compile("\\s*\\[([A-Za-z0-9_./-]+)\\]\\s*"),LINE=Pattern.compile("(\\s*([A-Za-z0-9_./-]+)\\s*=\\s*\"\\*?res://)("+PATH+")(\"\\s*(?:;[^\\r\\n]*)?)");
 static boolean valid(String p){return p!=null&&p.length()<=160&&p.matches(PATH)&&ProjectRoutines065.safePath(p);}
 static Boolean allowed(String q){return CwdPathGoal069.allowed(q.replaceAll("(?iu)\\bnie uruchamia si[eę]\\b","nie startuje"));}
 static boolean request(String q){
  if(q==null||q.length()>300||allowed(q)==null||GodotStartup062.request(q))return false;
  String t=NaturalChat.fold(q);
  return CwdPathGoal069.has(t,"godot|gra|grze|projekt\\w*")&&CwdPathGoal069.has(t,"start\\w*|uruchami\\w*|uruchomieni\\w*|scen\\w*|autoload\\w*|startow\\w*")&&CwdPathGoal069.has(t,"nie|blad\\w*|brak\\w*|przenies\\w*|przemies\\w*|gubi\\w*")&&CwdPathGoal069.has(t,"godot|autoload\\w*|scen\\w*")&&!CwdPathGoal069.has(t,"a potem|nastepnie|rownoczesnie|oraz");
 }
 static final class Entry{int line,start,end;String key,path;Entry(int l,Matcher m){line=l;key=m.group(2);path=m.group(3);start=m.start(3);end=m.end(3);}}
 static List<Entry> config(String source){
  if(source.getBytes(StandardCharsets.UTF_8).length>80000||source.replace("\r\n","").contains("\r")||source.indexOf(0)>=0||source.contains("-----BEGIN "))return null;
  String[] lines=source.split("(?<=\\n)",-1);String section="";Set<String> sections=new HashSet<>(),paths=new HashSet<>(),keys=new HashSet<>();List<Entry> entries=new ArrayList<>();int version=0,main=0;
  for(int i=0;i<lines.length;i++){
   String x=CwdPathGoal069.strip(lines[i]),t=x.trim();if(t.isEmpty()||t.startsWith(";")||t.startsWith("#"))continue;
   if(t.equals("config_version=5")&&section.isEmpty()){version++;continue;}
   Matcher head=SECTION.matcher(x);if(head.matches()){section=head.group(1);if(Arrays.asList("application","autoload").contains(section)&&!sections.add(section))return null;continue;}
   if(!section.equals("application")&&!section.equals("autoload"))continue;
   if(section.equals("application")){String key=t.split("=",2)[0].trim();if(key.equals("run/main_loop_type"))return null;if(!key.equals("run/main_scene"))continue;main++;}
   Matcher m=LINE.matcher(x);if(!m.matches()||!valid(m.group(3)))return null;
   if(section.equals("application")&&(!m.group(3).endsWith(".tscn")||m.group(1).contains("*res://")))return null;
   if(!keys.add(section+":"+m.group(2))||!paths.add(m.group(3)))return null;
   entries.add(new Entry(i,m));
  }
  return version==1&&main==1&&entries.size()<=12&&entries.get(0).key.equals("run/main_scene")?entries:null;
 }
 static final class Result{String old,target,next,key,answer,marker,source;int line;Result(String a,String b,String n,int l,String k,String s){old=a;target=b;next=n;line=l;key=k;source=s;answer="W project.godot:"+line+" punkt startowy "+key+" wskazuje brakujący plik "+old+". Jedyny dostępny plik o identycznej nazwie to "+target+". Po zmianie samej ścieżki: brakujące jawne zależności startowe 1 → 0. Nie sprawdzałem zawartości binarnej ani wykonania projektu.";}}
 static Result select(String source,Set<String> paths,GodotStartup062.Exists exists)throws Exception{
  List<Entry> entries=config(source);if(entries==null)return null;Entry missing=null;
  for(Entry e:entries)if(!exists.exists(e.path)){if(missing!=null)return null;missing=e;}
  if(missing==null)return null;
  String base=missing.path.substring(missing.path.lastIndexOf('/')+1),target=null;
  for(String p:paths)if(p.substring(p.lastIndexOf('/')+1).equalsIgnoreCase(base)){if(target!=null)return null;target=p;}
  if(target==null||!valid(target)||!target.substring(target.lastIndexOf('/')+1).equals(base)||!exists.exists(target))return null;
  String[] lines=source.split("(?<=\\n)",-1);String old=lines[missing.line];lines[missing.line]=old.substring(0,missing.start)+target+old.substring(missing.end);String next=String.join("",lines);
  List<Entry> after=config(next);if(after==null||after.size()!=entries.size())return null;
  for(int i=0;i<after.size();i++)if(!after.get(i).path.equals(entries.get(i)==missing?target:entries.get(i).path))return null;
  return new Result(missing.path,target,next,missing.line+1,missing.key,source);
 }
 static boolean same(GodotStartup062.Details a,GodotStartup062.Details b){return a.partial==b.partial&&a.paths.equals(b.paths)&&a.uid.equals(b.uid)&&a.present.equals(b.present);}
 static Map<String,String> fingerprints(GodotStartup062.Details a,GodotStartup062.Details b,GodotStartup062.Read read,GodotStartup062.Exists exists)throws Exception{
  Set<String> all=new TreeSet<>(a.present);all.addAll(b.present);Map<String,String> marks=new TreeMap<>();
  for(String p:all){
   if(!exists.exists(p))throw new IOException(STALE);
   if(p.matches(".*\\.(tscn|tres|gd)")){
    String body=read.read(p);
    if(body.getBytes(StandardCharsets.UTF_8).length>80000)throw new IOException(HOLD);
    if(p.matches(".*\\.(tscn|tres)")){GodotMissing055.Scan s=GodotMissing055.scan(body);if(s.partial||s.hits.stream().anyMatch(x->x.uid))throw new IOException(HOLD);}
    marks.put(p,GodotSignalRepair066.hash(body));
   }else marks.put(p,"exists");
  }
  return marks;
 }
 static Result scan(String source,Set<String> paths,String project,GodotStartup062.Read read,GodotStartup062.Exists exists)throws Exception{
  Result r=select(source,paths,exists);if(r==null)return null;
  GodotStartup062.Details initial=new GodotStartup062.Details(),after=new GodotStartup062.Details();
  GodotStartup062.Read before=p->p.equals("project.godot")?source:read.read(p),candidate=p->p.equals("project.godot")?r.next:read.read(p);
  GodotStartup062.run(before,exists,initial);if(initial.partial||!initial.paths.equals(Collections.singletonList(r.old))||!initial.uid.equals(Collections.singletonList(false)))return null;
  GodotStartup062.run(candidate,exists,after);if(after.partial||!after.paths.isEmpty()||!after.present.contains(r.target))return null;
  Map<String,String> marks=fingerprints(initial,after,read,exists);
  GodotStartup062.Details again=new GodotStartup062.Details(),againAfter=new GodotStartup062.Details();GodotStartup062.run(before,exists,again);GodotStartup062.run(candidate,exists,againAfter);
  if(!same(initial,again)||!same(after,againAfter)||!marks.equals(fingerprints(initial,after,read,exists))||exists.exists(r.old))throw new IOException(STALE);
  StringBuilder mark=new StringBuilder(project).append("\n").append(GodotSignalRepair066.hash(source)).append("\n").append(GodotSignalRepair066.hash(r.next));
  for(String p:paths)mark.append("\n").append(p);
  for(Map.Entry<String,String> e:marks.entrySet())mark.append("\n").append(e.getKey()).append(":").append(e.getValue());
  r.marker=GodotSignalRepair066.hash(mark.toString());return r;
 }
}
