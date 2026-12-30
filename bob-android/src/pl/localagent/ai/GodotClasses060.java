package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;

final class GodotClasses060{
 static final String NAME="[A-Za-z_][A-Za-z0-9_]*";
 static final Pattern DECL=Pattern.compile("^class_name\\s+("+NAME+")\\s*(?:#.*)?$");
 static final Pattern AUTO=Pattern.compile("^("+NAME+")\\s*=\\s*\"\\*res://[^\"\\\\\\r\\n]+\"\\s*(?:;.*)?$"),OFF=Pattern.compile("^("+NAME+")\\s*=\\s*\"res://[^\"\\\\\\r\\n]+\"\\s*(?:;.*)?$");
 interface Reader{byte[] read(String path)throws Exception;}
 static boolean requested(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .?!]+$","");
  return Arrays.asList("sprawdz konflikty globalnych klas godot","znajdz konflikty globalnych klas godot","sprawdz powtorzone class_name w projekcie","sprawdz duplikaty klas godot","znajdz duplikaty klas godot","sprawdz konflikty klas w projekcie godot").contains(t);
 }
 static String declaration(String text)throws IOException{
  String[] rows=text.split("\\r?\\n");if(rows.length>5000||text.contains("\"\"\"")||text.contains("'''"))throw new IOException("limit");String result=null;
  for(String l:rows)if(l.startsWith("class_name ")){Matcher m=DECL.matcher(l);if(!m.matches()||result!=null)throw new IOException("ambiguous");result=m.group(1);}return result;
 }
 static String report(String config,List<String> paths,Reader read,boolean limited)throws Exception{
  String[] rows=config.split("\\r?\\n");if(rows.length>5000)throw new IOException("limit");
  Set<String> names=new TreeSet<>();boolean active=false;int held=0;
  for(String line:rows){String l=line.trim();if(l.startsWith("[")){active=l.equals("[autoload]");continue;}if(!active||l.isEmpty()||l.startsWith(";"))continue;
    Matcher m=AUTO.matcher(l);if(m.matches()){if(!names.add(m.group(1)))held++;}else if(!OFF.matcher(l).matches())held++;
  }
  Map<String,List<String>> registry=new TreeMap<>();int scanned=0,skipped=0,total=0;
  List<String> sorted=new ArrayList<>(new TreeSet<>(paths));if(sorted.size()>100)limited=true;
  for(int i=0;i<Math.min(100,sorted.size());i++){
   String p=sorted.get(i);
   try{byte[] raw=read.read(p);if(raw.length>80000)throw new IOException("limit");if(total+raw.length>4*1024*1024){limited=true;break;}total+=raw.length;
    String code=java.nio.charset.StandardCharsets.UTF_8.newDecoder().decode(java.nio.ByteBuffer.wrap(raw)).toString();if(code.startsWith("\uFEFF"))code=code.substring(1);
    String n=declaration(code);scanned++;if(n!=null)registry.computeIfAbsent(n,k->new ArrayList<>()).add(p);
   }catch(Exception e){skipped++;}
  }
  List<String> dups=new ArrayList<>(),overlaps=new ArrayList<>();int classes=0;
  for(Map.Entry<String,List<String>> row:registry.entrySet()){
   String n=row.getKey();List<String> ps=row.getValue();classes+=ps.size();List<String> labels=new ArrayList<>();for(int i=0;i<Math.min(6,ps.size());i++)labels.add(ps.get(i).substring(0,Math.min(160,ps.get(i).length())));
   if(ps.size()>1)dups.add("• klasa "+n+": "+String.join(", ",labels)+(ps.size()>6?" (+ kolejne)":""));
   if(names.contains(n))overlaps.add("• klasa "+n+" i autoload o tej samej nazwie: "+String.join(", ",labels));
  }
  String out="Globalne nazwy Godot: sprawdzone skrypty "+scanned+"; deklaracje class_name "+classes+"; włączone autoload "+names.size()+". Powtórzone nazwy klas: "+dups.size()+"; zbieżne z autoload: "+overlaps.size()+"; pominięte skrypty: "+skipped+", niepotwierdzone wpisy autoload: "+held+".";
  for(int i=0;i<Math.min(10,dups.size());i++)out+="\n"+dups.get(i);
  for(int i=0;i<Math.min(10,overlaps.size());i++)out+="\n"+overlaps.get(i);
  if(limited||skipped>0||held>0||dups.size()>10||overlaps.size()>10)out+="\nZakres niepełny.";
  return out+"\nTo kandydaci na konflikty jawnych globalnych nazw, nie wynik kompilacji Godot. Bez uruchamiania i zmian plików.";
 }
}
