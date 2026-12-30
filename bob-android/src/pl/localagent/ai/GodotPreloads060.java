package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;

final class GodotPreloads060{
 static final String NAME=GodotClasses060.NAME;
 static final Pattern PAT=Pattern.compile("^\\s*(?:const\\s+"+NAME+"(?:\\s*:\\s*"+NAME+")?\\s*(?::=|=)\\s*preload\\s*\\(\\s*\"([^\"\\\\]+)\"\\s*\\)|extends\\s+\"([^\"\\\\]+)\")\\s*(?:#.*)?$");
 static final Pattern UNCERTAIN=Pattern.compile("\\bpreload\\s*\\(|^\\s*extends\\s+['\"]");
 static boolean requested(String text){return Arrays.asList("sprawdz cykle zaleznosci skryptow godot","sprawdz zapetlone skrypty godot","znajdz cykle preload godot","sprawdz cykle preload godot","sprawdz cykliczne zaleznosci gdscript").contains(NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .?!]+$",""));}
 static final class Scan{Set<String> links=new TreeSet<>();boolean partial;}
 static Scan scan(String s)throws IOException{
  String[] rows=s.split("\\r\\n|\\r|\\n",-1);
  if(rows.length>5000||s.contains("\"\"\"")||s.contains("'''")||(s.contains("-----BEGIN ")&&s.contains("PRIVATE KEY-----")))throw new IOException("unsupported");
  Scan result=new Scan();for(String line:rows){if(line.trim().startsWith("#"))continue;if(line.length()>2048){result.partial=true;continue;}
   Matcher m=PAT.matcher(line);if(m.matches()){
    String p=m.group(1)!=null?m.group(1):m.group(2);
    if(!p.toLowerCase(Locale.ROOT).endsWith(".gd"))continue;
    if(!SceneSummary053.printable(p)){result.partial=true;continue;}
    result.links.add(p.substring(6));
   }else if(UNCERTAIN.matcher(line).find())result.partial=true;
  }return result;
 }
 static String run(List<String> paths,GodotClasses060.Reader read,boolean limited){
  List<String> sorted=new ArrayList<>(new TreeSet<>(paths));Map<String,Set<String>> graph=new TreeMap<>();int failed=0,total=0;
  if(sorted.size()>100)limited=true;
  for(String p:sorted.subList(0,Math.min(100,sorted.size()))){try{byte[] raw=read.read(p);if(raw.length>80000)throw new IOException("limit");if(total+raw.length>4*1024*1024){limited=true;break;}total+=raw.length;String s=java.nio.charset.StandardCharsets.UTF_8.newDecoder().decode(java.nio.ByteBuffer.wrap(raw)).toString();if(s.startsWith("\uFEFF"))s=s.substring(1);Scan r=scan(s);graph.put(p,r.links);limited|=r.partial;}catch(Exception e){failed++;}}
  List<String> nodes=new ArrayList<>(graph.keySet());Map<String,Set<String>> reach=new HashMap<>();int edges=0,outside=0;
  for(String n:nodes){Set<String> a=new TreeSet<>(graph.get(n));a.retainAll(nodes);edges+=a.size();outside+=graph.get(n).size()-a.size();reach.put(n,a);}
  for(String k:nodes)for(String n:nodes)if(reach.get(n).contains(k))reach.get(n).addAll(reach.get(k));
  List<List<String>> groups=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(String n:nodes)if(reach.get(n).contains(n)&&!seen.contains(n)){List<String> group=new ArrayList<>();for(String m:nodes)if(reach.get(n).contains(m)&&reach.get(m).contains(n)){group.add(m);seen.add(m);}groups.add(group);}
  StringBuilder out=new StringBuilder("Skrypty Godot: sprawdzone "+nodes.size()+", lokalne powiązania preload/extends "+edges+", grupy cykli skryptów "+groups.size()+", poza zakresem "+outside+", pominięte "+failed+".");
  for(List<String> g:groups.subList(0,Math.min(10,groups.size()))){List<String> labels=new ArrayList<>();for(String x:g.subList(0,Math.min(8,g.size())))labels.add(x.substring(0,Math.min(160,x.length())));out.append("\n• ").append(String.join(", ",labels));if(g.size()>8)out.append(" (lista skrócona)");}
  if(limited||failed>0||outside>0||groups.size()>10)out.append("\nZakres niepełny.");
  return out.append("\nTylko jawne ścieżki res:// do .gd w stałych preload i extends. Kandydaci na cykle, nie wynik kompilacji; dynamiczne i inne zależności nie są oceniane. Bez uruchamiania i zmian plików.").toString();
 }
}
