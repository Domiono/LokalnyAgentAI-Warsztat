package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.security.*;
final class AssetDuplicates061{
 static final long PER=16L*1024*1024,TOTAL=64L*1024*1024;
 static boolean requested(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  return t.matches("(?:(?:znajdz|sprawdz|pokaz) (?:mi )?(?:duplikaty|identyczne kopie|powtorzone pliki) (?:zasobow |plikow )?(?:w projekcie|projektu)|czy w projekcie sa duplikaty zasobow)");
 }
 static boolean asset(String path){return path.toLowerCase(Locale.ROOT).matches(".*\\.(glb|gltf|blend|fbx|obj|png|jpg|jpeg|webp|wav|ogg|mp3)");}
 interface Read{InputStream open(String path)throws Exception;}
 interface Stamp{long[] metadata(String path)throws Exception;}
 static final class Match{
  final long size;final List<String> paths;
  Match(long size,List<String> p){this.size=size;paths=p;}
  long excess(){return size*(paths.size()-1);}
 }
 static String run(ProjectSizes054.Scan scan,Read reader,Stamp stamp){
  Map<Long,List<String>> bysize=new TreeMap<>();for(ProjectSizes054.Entry e:scan.known)if(e.size>0)bysize.computeIfAbsent(e.size,k->new ArrayList<>()).add(e.path);
  int hashed=0,skipped=0;long read=0;boolean limited=scan.limited;Map<String,Match> groups=new HashMap<>();
  for(Map.Entry<Long,List<String>> entry:bysize.entrySet()){
   long size=entry.getKey();List<String> paths=entry.getValue();if(paths.size()<2)continue;
   Collections.sort(paths);
   for(String path:paths){
    if(size>PER||read+size>TOTAL){skipped++;limited=true;continue;}read+=size;
    try{
     long[] before=stamp.metadata(path);if(before[0]!=size)throw new IOException("changed");
     MessageDigest h=MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];long n=0;int k;
     try(InputStream in=reader.open(path)){if(in==null)throw new IOException("missing");
      while((k=in.read(b,0,(int)Math.min(b.length,size-n+1)))!=-1){if(k==0||n+k>size)throw new IOException("changed");n+=k;h.update(b,0,k);}
     }
     if(n!=size||!Arrays.equals(before,stamp.metadata(path)))throw new IOException("changed");
     StringBuilder hex=new StringBuilder();for(byte v:h.digest())hex.append(String.format(Locale.ROOT,"%02x",v&255));
     String key=size+":"+hex;Match match=groups.get(key);if(match==null){match=new Match(size,new ArrayList<>());groups.put(key,match);}match.paths.add(path);hashed++;
    }catch(Exception e){skipped++;limited=true;}
   }
  }
  List<Match> matches=new ArrayList<>();for(Match g:groups.values())if(g.paths.size()>1){Collections.sort(g.paths);matches.add(g);}
  matches.sort((a,b)->{int cmp=Long.compare(b.excess(),a.excess());return cmp!=0?cmp:a.paths.get(0).compareTo(b.paths.get(0));});
  long excess=0;for(Match g:matches)excess+=g.excess();
  StringBuilder out=new StringBuilder("Identyczne odczytane zasoby (SHA-256): "+matches.size()+" grup; dodatkowe bajty logiczne: "+excess+" B.\nMetadane: "+scan.known.size()+" plików; porównano rzeczywiste bajty "+hashed+" plików o powtarzającym się rozmiarze; pominięto "+skipped+", nieznany rozmiar "+scan.unknown+".");
  for(int i=0;i<Math.min(5,matches.size());i++){Match g=matches.get(i);out.append("\n• ").append(g.paths.size()).append(" identyczne pliki, każdy ").append(g.size).append(" B: ");for(int j=0;j<Math.min(5,g.paths.size());j++){if(j>0)out.append(", ");out.append(ProjectAudit052.label(g.paths.get(j)));}if(g.paths.size()>5)out.append(" …");}
  if(limited||scan.unknown>0||skipped>0||matches.size()>5)out.append("\nWynik ograniczony; nie sprawdzono wszystkich zasobów.");
  return out.append("\nTo identyczne odczytane bajty, nie dowód, że można usunąć kopie. Pliki mogą mieć różne odwołania, a fizyczne oszczędności zależą od systemu plików. Niczego nie usunąłem ani nie wysłałem.").toString();
 }
}
