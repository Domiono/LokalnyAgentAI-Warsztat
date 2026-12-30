package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
final class GodotUid059 {
 interface Read {byte[] get(String path)throws Exception;}
 interface Exists {boolean get(String path)throws Exception;}
 static boolean requested(String text){String t=NaturalChat.fold(text).replaceAll("[ ?!.]+$","");return Arrays.asList("sprawdz duplikaty uid w projekcie godot","sprawdz identyfikatory uid godot","znajdz powtorzone uid w godot").contains(t);}
 static String label(String s){String x=s.replaceAll("[\\p{Cntrl}]", "?");return x.substring(0,Math.min(x.length(),160));}
 static String report(List<String> paths,Read read,Exists exists,boolean limited){
  Map<String,List<String>> groups=new LinkedHashMap<>();List<String> orphans=new ArrayList<>(),rows=new ArrayList<>();int checked=0,unknown=0,dup=0;
  for(int i=0;i<Math.min(100,paths.size());i++){String p=paths.get(i);try{byte[] raw=read.get(p);if(raw.length>128)throw new IOException("limit");String uid=StandardCharsets.US_ASCII.newDecoder().decode(ByteBuffer.wrap(raw)).toString().trim();if(!uid.matches("uid://[a-z0-9]{1,32}"))throw new IOException("format");groups.computeIfAbsent(uid,k->new ArrayList<>()).add(p);checked++;if(!exists.get(p.substring(0,p.length()-4)))orphans.add(p);}catch(Exception e){unknown++;}}
  for(Map.Entry<String,List<String>> e:groups.entrySet())if(e.getValue().size()>1){dup++;if(rows.size()<10){List<String> ps=e.getValue();List<String> show=new ArrayList<>();for(int i=0;i<Math.min(6,ps.size());i++)show.add(label(ps.get(i)));rows.add(e.getKey()+": "+String.join(", ",show));}}
  for(int i=0;i<Math.min(10,orphans.size());i++)rows.add("Brak pliku bazowego: "+label(orphans.get(i)));
  String out="Godot .uid: odczytane "+checked+", powtarzające się identyfikatory "+dup+", brak pliku bazowego "+orphans.size()+", niepotwierdzone "+unknown+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);
  return out+"\n"+(limited||paths.size()>100||unknown>0?"Odczyt ograniczony do części projektu. ":"")+"Tylko jawne pliki .uid; nie sprawdzam bazy UID silnika ani konfliktów osadzonych w scenach. Nie zmieniam i nie usuwam plików.";
 }
}
