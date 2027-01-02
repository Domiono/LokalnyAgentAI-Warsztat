package pl.bob.ecjcoreqa;
import java.nio.file.*;import java.io.*;import java.util.*;
public final class HostDex {
 public static void main(String[] args)throws Exception{Path root=Paths.get(args[0]).toRealPath();for(String mode:Arrays.asList("good","valid")){Path out=root.resolve(mode+"-out");SortedMap<String,byte[]> map=new TreeMap<>();try(java.util.stream.Stream<Path> files=Files.walk(out)){Iterator<Path> i=files.filter(Files::isRegularFile).iterator();while(i.hasNext()){Path f=i.next();if(!f.toRealPath().startsWith(out)||Files.isSymbolicLink(f)||!f.toString().endsWith(".class")||Files.size(f)>8192)throw new IllegalStateException("class scope");map.put(out.relativize(f).toString().replace(File.separatorChar,'/'),Files.readAllBytes(f));}}byte[] dex=CoreDex.convert(map);System.out.println("DEX "+mode+" bytes="+dex.length+" sha256="+CoreCompile.sha(dex));}}
}
