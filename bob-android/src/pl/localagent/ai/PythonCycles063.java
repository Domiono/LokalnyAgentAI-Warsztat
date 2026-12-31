package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
final class PythonCycles063{
 static final String BAD="Nie potwierdziłem grafu importów Python. Wybierz istniejący plik startowy .py w projekcie.";
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\\s+(?:cykliczne importy|cykle importów|cykle importow)\\s+(?:Python\\s+)?(?:od|w)\\s+(?:pliku\\s+)?([A-Za-z0-9_./-]{1,140}\\.py)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static class Edge{int line;String dest;Edge(int i,String d){line=i;dest=d;}}
 static Set<String> reach(Map<String,List<Edge>> graph,String start){ArrayDeque<String> q=new ArrayDeque<>();q.push(start);Set<String> seen=new HashSet<>();while(!q.isEmpty()){String p=q.pop();if(!seen.add(p))continue;for(Edge e:graph.get(p))if(graph.containsKey(e.dest))q.push(e.dest);}return seen;}
 static String run(String entry,PythonStartup062.Read read,PythonStartup062.Exists exists)throws Exception{
  if(!SceneSummary053.printable("res://"+entry)||!exists.exists(entry))throw new IOException(BAD);
  ArrayDeque<String> q=new ArrayDeque<>();q.add(entry);Map<String,List<Edge>> graph=new TreeMap<>();boolean partial=false;long total=0;
  while(!q.isEmpty()&&graph.size()<60){String p=q.remove();if(graph.containsKey(p))continue;List<Edge> edges=new ArrayList<>();graph.put(p,edges);
   try{String s=read.read(p);int size=s.getBytes(StandardCharsets.UTF_8).length;total+=size;if(size>80000||total>2*1024*1024){partial=true;break;}
    if(s.contains("\"\"\"")||s.contains("'''")||s.contains("-----BEGIN ")&&s.contains("PRIVATE KEY-----")){partial=true;continue;}
    if(s.startsWith("\ufeff"))s=s.substring(1);String[] lines=s.split("\\R");int count=0;
    for(int i=0;i<lines.length;i++){if(i>=5000||count>=100){partial=true;break;}String line=lines[i];Matcher m=PythonImports052.IMPORT.matcher(line);if(!m.matches())m=PythonImports052.FROM.matcher(line);
     if(!m.matches()){if(Pattern.compile("^\\s*(?:from|import)\\s+|\\b(?:__import__|import_module)\\s*\\(").matcher(line).find())partial=true;continue;}
     count++;String mod=m.group(1);if(!Dependencies055.visible(mod)){partial=true;continue;}Set<String> candidates=new LinkedHashSet<>();
     try{for(String v:PythonImports052.options(p,mod))if(SceneSummary053.printable("res://"+v)&&exists.exists(v))candidates.add(v);}catch(Exception e){partial=true;continue;}
     if(candidates.size()==1){String dest=candidates.iterator().next();edges.add(new Edge(i+1,dest));if(q.size()<500)q.add(dest);else partial=true;}
     else if(candidates.size()>1||mod.startsWith("."))partial=true;
    }
   }catch(Exception e){partial=true;}
  }
  if(!q.isEmpty())partial=true;
  Set<String> assigned=new HashSet<>();List<List<String>> groups=new ArrayList<>();
  for(String p:graph.keySet()){if(assigned.contains(p))continue;List<String> group=new ArrayList<>();for(String x:reach(graph,p))if(reach(graph,x).contains(p))group.add(x);Collections.sort(group);assigned.addAll(group);boolean self=false;for(Edge e:graph.get(p))if(e.dest.equals(p))self=true;if(group.size()>1||self)groups.add(group);}
  StringBuilder out=new StringBuilder("Graf importów Python: odczytane pliki "+graph.size()+"; cykliczne grupy "+groups.size()+".");
  for(int j=0;j<Math.min(5,groups.size());j++){List<String> group=groups.get(j);out.append("\nGrupa ").append(j+1).append(": ").append(String.join(", ",group)).append(".");int edges=0;for(String p:group)for(Edge e:graph.get(p))if(group.contains(e.dest)){if(edges++<12)out.append("\n").append(p).append(":").append(e.line).append(" → ").append(e.dest);}if(edges>12)out.append("\nDalsze krawędzie pominięte.");}
  if(partial||groups.size()>5)out.append("\nZakres niepełny: pominięte złożone, warunkowe lub niejednoznaczne importy albo limity.");
  if(groups.isEmpty())out.append("\nNie wykryłem cyklu w potwierdzonych jawnych lokalnych importach.");
  return out.append("\nTo statyczne kandydaty na cykle, nie dowód błędu podczas uruchomienia. Nie uruchomiłem kodu i nie zmieniłem plików.").toString();
 }
}
