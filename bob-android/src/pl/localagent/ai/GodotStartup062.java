package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotStartup062{
 static final String BAD="Nie potwierdziłem konfiguracji startowej. Wybierz folder z project.godot.";
 static boolean request(String t){return Arrays.asList("sprawdz projekt godot przed uruchomieniem","dlaczego projekt godot nie startuje","sprawdz zaleznosci startowe godot").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 interface Read{String read(String p)throws Exception;}
 interface Exists{boolean exists(String p)throws Exception;}
 static class Edge{String ref;List<String> chain;boolean uid;Edge(String r,List<String> c,boolean u){ref=r;chain=c;uid=u;}}
 static final class Details{final List<String> paths=new ArrayList<>();final List<Boolean> uid=new ArrayList<>();final Set<String> present=new HashSet<>();boolean partial;}
 static String run(Read read,Exists exists)throws Exception{return run(read,exists,null);}
 static String run(Read read,Exists exists,Details details)throws Exception{
  String body=read.read("project.godot"),section="";List<String> main=new ArrayList<>();Map<String,String> auto=new LinkedHashMap<>();boolean partial=false;
  Pattern val=Pattern.compile("\"(\\*?(?:res|uid)://[^\"\\\\]+)\"\\s*(?:;.*)?");
  for(String raw:body.split("\\r\\n|\\r|\\n")){
   String line=raw.trim();if(line.isEmpty()||line.startsWith(";")||line.startsWith("#"))continue;
   if(line.matches("\\[[A-Za-z0-9_./-]+\\]")){section=line.substring(1,line.length()-1);continue;}
   if(!section.equals("application")&&!section.equals("autoload"))continue;
   int i=line.indexOf('=');String key=(i<0?line:line.substring(0,i)).trim();if(section.equals("application")&&!key.equals("run/main_scene"))continue;
   if(i<0||!key.matches("[A-Za-z0-9_./-]+")){partial=true;continue;}
   Matcher m=val.matcher(line.substring(i+1).trim());if(!m.matches()){partial=true;continue;}
   String ref=m.group(1).replaceFirst("^\\*","");
   if(section.equals("application"))main.add(ref);else if(auto.containsKey(key))partial=true;else auto.put(key,ref);
  }
  if(main.size()!=1){partial=true;main.clear();}main.addAll(auto.values());int entries=main.size();
  ArrayDeque<Edge> q=new ArrayDeque<>();for(String r:main)q.add(new Edge(r,Collections.emptyList(),false));
  Set<String> seen=new HashSet<>();List<String> missing=new ArrayList<>();int uncertain=0,total=0,scanned=0;
  while(!q.isEmpty()&&seen.size()<150){
   Edge e=q.remove();if(!SceneSummary053.printable(e.ref)){uncertain++;continue;}if(!seen.add(e.ref))continue;
   String p=e.ref.substring(6),lower=p.toLowerCase(Locale.ROOT);List<String> chain=new ArrayList<>(e.chain);chain.add(p);
   try{
    if(!exists.exists(p)){if(details!=null){details.paths.add(p);details.uid.add(e.uid);}missing.add(String.join(" → ",chain)+(e.uid?" (ma UID; możliwe przeniesienie)":""));continue;}
    if(!lower.matches(".*\\.(tscn|tres|gd)$")){if(!lower.matches(".*\\.(png|jpg|jpeg|webp|wav|ogg|mp3|svg|ttf|otf)$"))uncertain++;else if(details!=null&&!e.uid)details.present.add(p);continue;}
    body=read.read(p);total+=body.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;if(total>4*1024*1024){partial=true;break;}
    scanned++;if(details!=null&&!e.uid)details.present.add(p);List<Edge> next=new ArrayList<>();
    if(lower.endsWith(".gd")){
     String[] lines=body.split("\\r\\n|\\r|\\n",-1);
     if(lines.length>5000||body.contains("\"\"\"")||body.contains("'''")){partial=true;continue;}
     for(String l:lines){if(l.trim().startsWith("#"))continue;Matcher m=GodotPreloads060.PAT.matcher(l);
      if(m.matches())next.add(new Edge(m.group(1)!=null?m.group(1):m.group(2),chain,false));
      else if(Pattern.compile("\\b(?:preload|load)\\s*\\(|^\\s*extends\\s+['\"]").matcher(l).find())partial=true;}
    }else{GodotMissing055.Scan s=GodotMissing055.scan(body);partial|=s.partial;for(GodotMissing055.Hit h:s.hits)next.add(new Edge(h.ref,chain,h.uid));}
    if(chain.size()>=12||q.size()+next.size()>1000){partial=true;continue;}q.addAll(next);
   }catch(Exception ex){uncertain++;}
  }
  partial|=!q.isEmpty()||uncertain>0;if(details!=null)details.partial=partial;
  StringBuilder out=new StringBuilder("Start Godot: punkty wejścia "+entries+", sprawdzone ścieżki "+seen.size()+", odczytane sceny/zasoby/skrypty "+scanned+".\nBrakujące jawne ścieżki: "+missing.size()+"; niepotwierdzone: "+uncertain+".");
  for(String s:missing.subList(0,Math.min(10,missing.size())))out.append("\n• ").append(s);
  if(!missing.isEmpty())out.append("\nNajpierw sprawdź wskazane łańcuchy od sceny startowej lub autoload.");
  if(partial||missing.size()>10)out.append("\nZakres niepełny: UID, zasoby binarne, dynamiczne zależności lub limity mogą wymagać Godota.");
  return out.append("\nAnaliza statyczna tylko osiągalnych jawnych ścieżek, nie kompilacja ani potwierdzenie uruchomienia. Niczego nie zmieniłem.").toString();
 }
}
