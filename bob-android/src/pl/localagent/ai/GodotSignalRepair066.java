package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.security.*;
import java.nio.charset.StandardCharsets;

final class GodotSignalRepair066 {
 static final String STALE="Scena, skrypty lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę sygnału.",HOLD="Nie potwierdziłem jednego bezpiecznego połączenia sygnału. Możliwe są inne błędy lub dziedziczenie. Niczego nie zmieniłem.",ID=GodotConnections060.NAME;
 static final Set<String> BASE=new HashSet<>(Arrays.asList("Node","Node2D","Node3D","Control","CanvasLayer","Button","TextureButton","CheckButton","CheckBox","Timer","Panel","MarginContainer","VBoxContainer","HBoxContainer","Area2D","Area3D","CharacterBody2D","CharacterBody3D")), BUTTON=new HashSet<>(Arrays.asList("Button","TextureButton","CheckButton","CheckBox"));
 static String fold(String t){return java.text.Normalizer.normalize(t.toLowerCase(Locale.ROOT).replace('ł','l'),java.text.Normalizer.Form.NFD).replaceAll("\\p{M}","");}
 static boolean has(String t,String r){return Pattern.compile("\\b(?:"+r+")\\b").matcher(fold(t)).find();}
 static boolean request(String t){return has(t,"popraw|napraw|ogarnij|zaradz")&&has(t,"przycisk\\w*|klik\\w*|sygnal\\w*|polacze\\w*|timer\\w*|czasomierz\\w*|odlicz\\w*");}
 static boolean relevant(String t,String s,String typ){return has(t,"sygnal\\w*|polacze\\w*")||("pressed".equals(s)&&BUTTON.contains(typ)&&has(t,"przycisk\\w*|klik\\w*"))||("timeout".equals(s)&&"Timer".equals(typ)&&has(t,"timer\\w*|czasomierz\\w*|odlicz\\w*"));}
 static IOException bad(){return new IOException(HOLD);}
 static int arity(String s)throws IOException{if(s==null||s.trim().isEmpty())return 0;String[] a=s.split(",",-1);Set<String> seen=new HashSet<>();if(a.length>8)throw bad();for(String p:a){p=p.trim();if(!p.matches(ID+"(?:\\s*:\\s*"+ID+")?")||!seen.add(p.split(":")[0].trim()))throw bad();}return a.length;}
 static class Decl{Set<String> names;Map<String,Integer> funcs=new HashMap<>(),signals=new HashMap<>();}
 static Decl declarations(String source,String typ)throws IOException{
  Decl d=new Decl();d.names=GodotConnections060.methods(source);if(!BASE.contains(typ)||d.names==null)throw bad();int extendsCount=0;
  for(String l:source.split("\\r?\\n")){
   if(l.matches("^extends\\b.*")){if(!l.trim().equals("extends "+typ))throw bad();extendsCount++;}
   if(l.matches("^class\\s.*"))throw bad();
   if(l.matches("^func\\s.*")){Matcher m=Pattern.compile("func\\s+("+ID+")\\s*\\(([^()]*)\\)(?:\\s*->\\s*"+ID+")?\\s*:\\s*(?:#.*)?").matcher(l);if(m.matches()){if(d.funcs.containsKey(m.group(1)))throw bad();int n;try{n=arity(m.group(2));}catch(IOException e){n=-1;}d.funcs.put(m.group(1),n);}}
   if(l.matches("^signal\\s.*")){Matcher m=Pattern.compile("signal\\s+("+ID+")(?:\\(([^()]*)\\))?\\s*(?:#.*)?").matcher(l);if(!m.matches()||d.signals.containsKey(m.group(1)))throw bad();d.signals.put(m.group(1),arity(m.group(2)));}
  }
  if(extendsCount!=1)throw bad();return d;
 }
 static String snake(String s){return s.replaceAll("([A-Z]+)([A-Z][a-z])","$1_$2").replaceAll("([a-z0-9])([A-Z])","$1_$2").replace('-','_').toLowerCase(Locale.ROOT);}
 static int distance(String a,String b){if(Math.max(a.length(),b.length())>100)return 99;int[] p=new int[b.length()+1];for(int j=0;j<p.length;j++)p[j]=j;for(int i=1;i<=a.length();i++){int[] q=new int[p.length];q[0]=i;for(int j=1;j<q.length;j++)q[j]=Math.min(Math.min(p[j]+1,q[j-1]+1),p[j-1]+(a.charAt(i-1)==b.charAt(j-1)?0:1));p=q;}return p[b.length()];}
 static class Hit{int line;String target,signal,src,old,newName,next;Hit(int i,String p,String s,String src,String o,String n,String x){line=i;target=p;signal=s;this.src=src;old=o;newName=n;next=x;}}
 static String script(String node,Map<String,String> refs,Map<String,String> attached,Map<String,String> sources)throws IOException{String p=refs.get(attached.get(node));if(p==null||!p.endsWith(".gd")||!sources.containsKey(p))throw bad();return p;}
 static List<Hit> inspect(String scene,Map<String,String> sources,String text)throws IOException{
  String[] rows=scene.split("(?<=\\n)",-1);if(rows.length>5000||!rows[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]"))throw bad();
  Map<String,String[]> nodes=new HashMap<>();Map<String,String> refs=new HashMap<>(),attached=new HashMap<>();Map<Integer,Map<String,String>> cs=new LinkedHashMap<>();String current=null;
  for(int i=1;i<rows.length;i++){
   String s=rows[i].trim();if(s.startsWith("[")){current=null;
    if(s.startsWith("[ext_resource ")){Map<String,String>a=GodotConnections060.attrs(s);if("Script".equals(a.get("type"))){String p=a.get("path"),id=a.get("id");if(a.containsKey("uid")||p==null||id==null||!p.startsWith("res://")||refs.put(id,p.substring(6))!=null)throw bad();}}
    else if(s.startsWith("[node ")){Map<String,String>a=GodotConnections060.attrs(s);String name=a.get("name"),parent=a.get("parent"),typ=a.get("type");if(a.containsKey("instance")||a.containsKey("instance_placeholder")||!s.matches(GodotConnections060.NODE)||typ==null||name==null||!name.matches("[A-Za-z0-9_][A-Za-z0-9_-]*"))throw bad();if(parent==null)current=".";else{if(!nodes.containsKey(parent))throw bad();current=parent.equals(".")?name:parent+"/"+name;}if(nodes.put(current,new String[]{name,typ})!=null)throw bad();}
    else if(s.startsWith("[connection ")){if(!s.matches(GodotConnections060.CONNECTION))throw bad();Map<String,String>a=GodotConnections060.attrs(s);if(a.size()!=4||!a.keySet().containsAll(Arrays.asList("signal","from","to","method")))throw bad();cs.put(i,a);}
   }else if(current!=null&&s.matches("^script\\s*=.*")){Matcher m=Pattern.compile("script\\s*=\\s*ExtResource\\(\"([^\"\\\\]+)\"\\)").matcher(s);if(!m.matches()||attached.put(current,m.group(1))!=null)throw bad();}
  }
  if(!nodes.containsKey("."))throw bad();Set<List<String>> seen=new HashSet<>();List<Hit> out=new ArrayList<>();
  for(Map.Entry<Integer,Map<String,String>> entry:cs.entrySet()){
   int i=entry.getKey();Map<String,String>a=entry.getValue();String src=a.get("from"),target=a.get("to"),signal=a.get("signal"),old=a.get("method");if(!nodes.containsKey(src)||!nodes.containsKey(target))throw bad();String typ=nodes.get(src)[1];if(!relevant(text,signal,typ))continue;
   if(!seen.add(Arrays.asList(src,signal,target)))throw bad();String p=script(target,refs,attached,sources);Decl d=declarations(sources.get(p),nodes.get(target)[1]);if(d.names.contains(old))continue;
   int n;if(BUTTON.contains(typ)&&signal.equals("pressed")||typ.equals("Timer")&&signal.equals("timeout"))n=0;else{Decl source=declarations(sources.get(script(src,refs,attached,sources)),typ);if(!source.signals.containsKey(signal))throw bad();n=source.signals.get(signal);}
   String next="_on_"+snake(nodes.get(src)[0])+"_"+signal;if(!Objects.equals(d.funcs.get(next),n)||!old.startsWith("_on_")||distance(old,next)<1||distance(old,next)>2)throw bad();String token="method=\""+old+"\"";int at=rows[i].indexOf(token);if(at<0||rows[i].indexOf(token,at+1)>=0)throw bad();String[] copy=rows.clone();copy[i]=copy[i].replace(token,"method=\""+next+"\"");out.add(new Hit(i,p,signal,src,old,next,String.join("",copy)));
  }return out;
 }
 static class Result{String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static String hash(String s)throws Exception{byte[] b=MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8));StringBuilder x=new StringBuilder();for(byte v:b)x.append(String.format(Locale.ROOT,"%02x",v&255));return x.toString();}
 static Result scan(Set<String> paths,Map<String,String> sources,String project,String text)throws Exception{
  List<Hit> hits=new ArrayList<>();List<String> files=new ArrayList<>();boolean uncertain=false;
  if(request(text))for(Map.Entry<String,String> e:sources.entrySet()){if(!e.getKey().endsWith(".tscn")||!e.getValue().contains("[connection "))continue;try{for(Hit h:inspect(e.getValue(),sources,text)){hits.add(h);files.add(e.getKey());}}catch(IOException|RuntimeException ex){uncertain=true;}}
  if(hits.isEmpty()&&!uncertain){Result missing=GodotMissingSignal068.request(text)?GodotMissingSignal068.scan(paths,sources,project,text):null,mouse=GodotMouseFilter069.request(text)?GodotMouseFilter069.scan(paths,sources,project,text):null;if(missing!=null&&mouse!=null)return new Result(HOLD,null,null,null);return missing!=null?missing:mouse;}
  if(uncertain||hits.size()!=1)return new Result(HOLD,null,null,null);
  Hit h=hits.get(0);String p=files.get(0);if(!inspect(h.next,sources,text).isEmpty())return new Result(HOLD,null,null,null);
  StringBuilder marks=new StringBuilder(project).append('\n').append(text).append('\n');for(String q:paths)marks.append(q).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(hash(e.getValue())).append('\n');
  String message="Znalazłem przerwane połączenie "+h.src+"."+h.signal+" w "+p+":"+(h.line+1)+": "+h.old+". W "+h.target+" jest dokładnie pasująca metoda "+h.newName+" z właściwą liczbą argumentów. Przygotowałem zmianę wyłącznie nazwy metody w scenie. Kontrola statyczna, nie test silnika. Zatwierdź zapis.";
  return new Result(message,p,h.next,hash(marks.toString()+p+"\n"+hash(h.next)));
 }
}
