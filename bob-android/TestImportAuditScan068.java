package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.*;import java.nio.charset.StandardCharsets;
public final class TestImportAuditScan068 {
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static final class Fixture{
  final Path root;int lists,reads,guardCount;boolean renameOnLast,mutate,pressure;Fixture(Path r)throws Exception{root=r;}
  ImportAuditScan068.Index list()throws Exception{
   lists++;ImportAuditScan068.Index i=new ImportAuditScan068.Index();
   try(DirectoryStream<Path> stream=Files.newDirectoryStream(root,"*.py")){for(Path p:stream)i.add(p.getFileName().toString(),p.toRealPath().toString(),true);}return i;
  }
  byte[] read(String id)throws Exception{
   reads++;Path p=Paths.get(id);byte[] raw=Files.readAllBytes(p);
   if(mutate&&reads==1){java.nio.file.attribute.FileTime t=Files.getLastModifiedTime(p);Arrays.fill(raw,(byte)'x');byte[] actual=Files.readAllBytes(p);Files.write(p,raw);Files.setLastModifiedTime(p,t);raw=actual;}
   if(renameOnLast&&reads==120)Files.move(p,p.resolveSibling("changed.py"));
   return raw;
  }
  void guard()throws Exception{guardCount++;if(pressure&&reads==1)throw new ImportAuditScan068.Pressure();}
  String run()throws Exception{return ImportAuditScan068.run(this::list,this::read,this::guard);}
 }
 static void fill(Path root)throws Exception{Files.createDirectories(root);for(int i=0;i<60;i++)Files.write(root.resolve(String.format(Locale.ROOT,"file%02d.py",i)),("import os\n#"+i+"\n").getBytes(StandardCharsets.UTF_8));}
 public static void main(String[] args)throws Exception{
  Path base=Paths.get(args[0]);Path first=base.resolve("normal");fill(first);Fixture f=new Fixture(first);String out=f.run();check(out.contains("60 plików"),out);check(f.lists==3&&f.reads==120,"three fresh metadata passes, all original bytes re-read");
  Path change=base.resolve("datachange");fill(change);Fixture c=new Fixture(change);c.mutate=true;check(c.run().equals(ProjectImportAudit065.STALE),"same size/mtime raw bytes changed");
  Path rename=base.resolve("rename");fill(rename);Fixture r=new Fixture(rename);r.renameOnLast=true;check(r.run().equals(ProjectImportAudit065.STALE),"rename during final verification held");
  Path low=base.resolve("low");fill(low);Fixture l=new Fixture(low);l.pressure=true;try{l.run();throw new AssertionError("pressure did not stop");}catch(ImportAuditScan068.Pressure expected){}check(l.reads==1,"pressure stopped after single source");
  ImportAuditScan068.Index duplicate=new ImportAuditScan068.Index();duplicate.add("a.py","ID",true);try{duplicate.add("b.py","ID",true);throw new AssertionError("aliased document accepted");}catch(IOException expected){}
  System.out.println("PASS actual 60-file Java audit: three fresh maps, 120 reads, same size/mtime mutation held, last-read rename held, low-memory cancellation after one read, document ID alias rejected.");
 }
}
