package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
public final class TestGodotRefs069 {
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static long median(long[] x){Arrays.sort(x);return x[x.length/2];}
 static final class ResourceState implements ScriptAssets052.Exists {
  final File root;int calls,missingCalls;boolean race;ResourceState(File r,boolean mutate){root=r;race=mutate;}
  public boolean file(String rel)throws Exception{
   calls++;File file=new File(root,rel);File canonical=file.getCanonicalFile();
   yes(canonical.toPath().startsWith(root.getCanonicalFile().toPath()),"scope");
   if(rel.equals("assets/maps/missing.png")&&++missingCalls==2&&race)Files.write(file.toPath(),"added during final pass".getBytes(java.nio.charset.StandardCharsets.UTF_8));
   return canonical.isFile();
  }
 }
 static Map<File,byte[]> digests(File root)throws Exception{
  Map<File,byte[]> out=new HashMap<>();
  try(java.util.stream.Stream<java.nio.file.Path> paths=Files.walk(root.toPath())){for(Iterator<java.nio.file.Path> i=paths.iterator();i.hasNext();){File f=i.next().toFile();if(f.isFile())out.put(f,java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(f.toPath())));}}
  return out;
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]);Map<File,byte[]> before=digests(root);List<String> files=new ArrayList<>();
  for(File f:new File(root,"scenes").listFiles())files.add("scenes/"+f.getName());Collections.sort(files);
  ProjectAudit052.Reader reader=p->Files.readAllBytes(new File(root,p).toPath());
  long[] ot=new long[5],nt=new long[5];String answer=null;
  for(int i=0;i<5;i++){
   ResourceState old=new ResourceState(root,false),fresh=new ResourceState(root,false);
   long t=System.nanoTime();String left=GodotRefsReference069.run(reader,files,false,old);ot[i]=System.nanoTime()-t;
   t=System.nanoTime();String right=GodotMissing055.run(reader,files,false,fresh);nt[i]=System.nanoTime()-t;
   yes(old.calls==1920&&fresh.calls==8,"actual canonical filesystem checks "+old.calls+" "+fresh.calls);yes(left.equals(right),"exact counts and first15");
   if(answer==null)answer=left;else yes(answer.equals(left),"repeat exact");
  }
  yes(answer.contains("Godot: 960 (z UID: 240)")&&answer.contains("sprawdzone odwołania: 2880; niepotwierdzone: 960")&&!answer.contains("decoy.png"),"actual fixture counts");
  ResourceState race=new ResourceState(root,true);yes(GodotMissing055.run(reader,files,false,race).equals(GodotMissing055.STALE),"actual state change held");
  File target=new File(root,"assets/maps/missing.png");yes(target.isFile()&&race.missingCalls==2,"real resource created during final check");
  ResourceState a=new ResourceState(root,false),b=new ResourceState(root,false);String after=GodotMissing055.run(reader,files,false,a);yes(after.equals(GodotRefsReference069.run(reader,files,false,b))&&after.contains("Godot: 480 (z UID: 0)"),"fresh next invocation exact");
  yes(target.delete(),"fixture cleanup");Map<File,byte[]> later=digests(root);yes(later.keySet().equals(before.keySet()),"all paths unchanged");for(File f:before.keySet())yes(Arrays.equals(before.get(f),later.get(f)),"original bytes unchanged");
  System.out.println("Godot refs069 actual local canonical checks 1920 -> 8, 30 scenes/2880 declarations, old_ns="+median(ot)+" new_ns="+median(nt)+"; exact full report, real state mutation held and fresh subsequent audit, original files unchanged PASS");
 }
}
