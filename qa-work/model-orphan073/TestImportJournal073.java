package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.nio.channels.*;import java.nio.file.attribute.*;import java.security.*;import java.util.*;import javax.crypto.*;import javax.crypto.spec.SecretKeySpec;
public class TestImportJournal073 {
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 interface Work{void run()throws Exception;}
 static void held(Work w)throws Exception{try{w.run();throw new AssertionError("unexpected grant");}catch(IOException expected){}}
 static String sha(byte[] b)throws Exception{return ImportJournal073.hex(MessageDigest.getInstance("SHA-256").digest(b));}
 static final byte[] OLD="existing-user-selected-synthetic-model".getBytes(),GOOD=new byte[128];
 static final ImportJournal073.Auth AUTH=b->{Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(new byte[32],"HmacSHA256"));return m.doFinal(b);};
 static final class Scope implements ImportJournal073.Scope{
  String epoch="original";boolean active=false;String registeredPointer;Set<String> protectedNames=new HashSet<>();
  public boolean registered(String pointer){return pointer.equals(registeredPointer);}
  public String exactState(){return epoch;}
  public boolean permitted(String a,String b){return !active&&!protectedNames.contains(a)&&!protectedNames.contains(b);}
 }
 static final class Store implements ImportJournal073.Store{
  Path f;Store(Path root){f=root.resolve("journal.txt");}
  public String read()throws Exception{return Files.exists(f)?Files.readString(f):null;}
  public boolean cas(String before,String after)throws Exception{
   if(!Objects.equals(before,read()))return false;if(after==null){Files.delete(f);return true;}
   Path temp=Files.createTempFile(f.getParent(),".test-journal-",".tmp");
   try(FileOutputStream file=new FileOutputStream(temp.toFile())){file.write(after.getBytes(java.nio.charset.StandardCharsets.US_ASCII));file.getFD().sync();}
   Files.move(temp,f,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);return true;
  }
 }
 static final class FS implements ImportJournal073.Filesystem{
  Path root;FS(Path root){this.root=root;}
  Path path(String n)throws IOException{ImportJournal073.need(n.matches("[.]import-[a-f0-9]{32}[.]part|imported-[a-f0-9]{32}[.]gguf"),"fixed path");return root.resolve(n);}
  ImportJournal073.Stat stat(Path p)throws Exception{
   try{Map<String,Object> m=Files.readAttributes(p,"unix:dev,ino,uid,nlink,size,lastModifiedTime,ctime,isRegularFile,isDirectory",LinkOption.NOFOLLOW_LINKS);
    return new ImportJournal073.Stat(((Number)m.get("dev")).longValue(),((Number)m.get("ino")).longValue(),((Number)m.get("size")).longValue(),((Number)m.get("uid")).longValue(),((Number)m.get("nlink")).longValue(),((FileTime)m.get("lastModifiedTime")).toMillis(),((FileTime)m.get("ctime")).toMillis(),(Boolean)m.get("isRegularFile"),(Boolean)m.get("isDirectory"));
   }catch(NoSuchFileException e){return null;}
  }
  public ImportJournal073.Stat root()throws Exception{return stat(root);}
  public ImportJournal073.Stat stat(String n)throws Exception{return stat(path(n));}
  public ImportJournal073.Stat createPart(String n)throws Exception{Files.createFile(path(n));try(FileChannel ch=FileChannel.open(path(n),StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);}return stat(n);}
  public ImportJournal073.Sink writer(String n,ImportJournal073.Stat exact)throws Exception{
   ImportJournal073.need(exact.same(stat(n))&&exact.size==0,"changed");FileChannel ch=FileChannel.open(path(n),StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);
   return new ImportJournal073.Sink(){public void write(byte[] b,int n)throws Exception{java.nio.ByteBuffer buf=java.nio.ByteBuffer.wrap(b,0,n);while(buf.hasRemaining()){ImportJournal073.need(ch.write(buf)>0,"stalled");}}public void sync()throws Exception{ch.force(true);}public void close()throws Exception{ch.close();}};
  }
  public void move(String a,String b,ImportJournal073.Stat exact)throws Exception{ImportJournal073.need(exact.same(stat(a))&&stat(b)==null,"changed");Files.move(path(a),path(b),StandardCopyOption.ATOMIC_MOVE);}
  public ImportJournal073.Data hash(String n,long cap)throws Exception{ImportJournal073.Stat a=stat(n);ImportJournal073.need(a!=null&&a.regular&&a.nlink==1&&a.size<=cap,"regular");MessageDigest m=MessageDigest.getInstance("SHA-256");long total=0;try(InputStream f=Files.newInputStream(path(n),LinkOption.NOFOLLOW_LINKS)){byte[] b=new byte[8192];for(int z;(z=f.read(b))!=-1;){total+=z;ImportJournal073.need(total<=cap&&total<=a.size,"limit");m.update(b,0,z);}}ImportJournal073.need(total==a.size&&a.same(stat(n)),"changed");return new ImportJournal073.Data(a,ImportJournal073.hex(m.digest()));}
  public void unlink(String n,ImportJournal073.Stat exact)throws Exception{ImportJournal073.need(exact.same(stat(n)),"changed");Files.delete(path(n));}
 }
 static final class Case{
  final Path root;final Scope scope=new Scope();final Store store;final FS fs;final ImportJournal073 j;
  Case(Path p)throws Exception{root=p;Files.createDirectories(p);store=new Store(p);fs=new FS(p);j=new ImportJournal073(AUTH,store,fs,scope);if(!Files.exists(root.resolve("model.gguf")))Files.write(root.resolve("model.gguf"),OLD);}
  String allocate()throws Exception{return j.allocate(j.begin());}
  String part(String raw)throws Exception{return j.open(raw).part();}
  String target(String raw)throws Exception{return j.open(raw).target();}
  void write(String n,byte[] b)throws Exception{try(FileOutputStream f=new FileOutputStream(fs.path(n).toFile())){f.write(b);f.getFD().sync();}}
  String checkpoint()throws Exception{String r=allocate();write(part(r),GOOD);return j.checkpoint(r,GOOD.length,sha(GOOD));}
  void old()throws Exception{need(Arrays.equals(Files.readAllBytes(root.resolve("model.gguf")),OLD),"old model changed");}
 }
 public static void main(String[] args)throws Exception{
  if(args.length>0){Case c=new Case(Paths.get(args[1]));String raw=c.checkpoint();if(args[0].equals("staged")){raw=c.j.staged(raw);Files.move(c.fs.path(c.part(raw)),c.fs.path(c.target(raw)),StandardCopyOption.ATOMIC_MOVE);}Runtime.getRuntime().halt(77);}
  Path dir=Files.createTempDirectory("import-journal073");
  try{
   Case c=new Case(dir.resolve("legacy"));String foreign=".import-"+"a".repeat(32)+".part";Files.write(c.fs.path(foreign),GOOD);held(()->c.j.inspect());need(Files.exists(c.fs.path(foreign)),"legacy removed");c.old();
   Case prepared=new Case(dir.resolve("prepared"));String pre=prepared.j.begin();Files.write(prepared.fs.path(prepared.part(pre)),GOOD);held(()->prepared.j.inspect());prepared.old();
   System.out.println("PASS no authenticated record / prepared-only crash: foreign legacy and ambiguous file retained");
   Case bytes=new Case(dir.resolve("bytes"));String raw=bytes.checkpoint();ImportJournal073.Review review=bytes.j.inspect();held(()->bytes.j.discard(review,false));bytes.write(bytes.part(raw),new byte[129]);held(()->bytes.j.discard(review,true));bytes.write(bytes.part(raw),GOOD);held(()->bytes.j.discard(review,true)); // metadata stale even if old bytes restored
   ImportJournal073.Review fresh=bytes.j.inspect();bytes.scope.epoch="changed";held(()->bytes.j.discard(fresh,true));bytes.scope.epoch="original";bytes.scope.active=true;held(()->bytes.j.inspect());bytes.scope.active=false;bytes.scope.protectedNames.add(bytes.target(raw));held(()->bytes.j.inspect());bytes.scope.protectedNames.clear();
   byte[] tampered=GOOD.clone();tampered[7]=3;bytes.write(bytes.part(raw),tampered);held(()->bytes.j.inspect());bytes.write(bytes.part(raw),GOOD);
   String signed=bytes.store.read();Files.writeString(bytes.store.f,signed.substring(0,signed.length()-1)+(signed.endsWith("0")?"1":"0"));held(()->bytes.j.inspect());Files.writeString(bytes.store.f,signed);bytes.old();
   System.out.println("PASS explicit approval, stale review/owner/selection, changed bytes/length, tampered HMAC all held");
   Case collision=new Case(dir.resolve("collision"));String col=collision.checkpoint();Files.write(collision.fs.path(collision.target(col)),GOOD);held(()->collision.j.inspect());Files.delete(collision.fs.path(collision.target(col)));
   Path heldPath=collision.root.resolve("held-real-part");Files.move(collision.fs.path(collision.part(col)),heldPath);Files.write(collision.fs.path(collision.part(col)),GOOD);held(()->collision.j.inspect());Files.delete(collision.fs.path(collision.part(col)));Files.createSymbolicLink(collision.fs.path(collision.part(col)),heldPath);held(()->collision.j.inspect());Files.delete(collision.fs.path(collision.part(col)));Files.move(heldPath,collision.fs.path(collision.part(col)));Path link=collision.root.resolve("hardlink");Files.createLink(link,collision.fs.path(collision.part(col)));held(()->collision.j.inspect());Files.delete(link);collision.old();
   System.out.println("PASS same-name different inode, symlink, hardlink, both-name collision all retained");
   Case activation=new Case(dir.resolve("activation"));String st=activation.j.staged(activation.checkpoint());Files.move(activation.fs.path(activation.part(st)),activation.fs.path(activation.target(st)),StandardCopyOption.ATOMIC_MOVE);String act=activation.j.activationPossible(st);held(()->activation.j.inspect());need(Files.exists(activation.fs.path(activation.target(act))),"activation possible deleted");activation.old();
   Case suffix=new Case(dir.resolve("suffix"));String sf=suffix.checkpoint();try(FileOutputStream f=new FileOutputStream(suffix.fs.path(suffix.part(sf)).toFile(),true)){f.write(3);f.getFD().sync();}held(()->suffix.j.inspect());suffix.old();
   System.out.println("PASS activation possible owner uncertain and torn/uncommitted suffix HOLD");
   for(String mode:Arrays.asList("copy","staged")){
    Path path=dir.resolve("halt-"+mode);Process child=new ProcessBuilder(System.getProperty("java.home")+"/bin/java","-cp",System.getProperty("java.class.path"),TestImportJournal073.class.getName(),mode,path.toString()).start();
    need(child.waitFor(10,java.util.concurrent.TimeUnit.SECONDS)&&child.exitValue()==77,"actual halt");
    Case restarted=new Case(path);ImportJournal073.Review a=restarted.j.inspect();need(a.sha.equals(sha(GOOD))&&a.st.size==GOOD.length,"exact crash bytes");restarted.j.discard(a,true);need(restarted.store.read()==null&&!Files.exists(restarted.fs.path(a.name)),"only exact orphan removed");restarted.old();
   }
   System.out.println("PASS actual separate JVM halt after committed copy and staged rename; exact signed bytes/identity then explicit discard only, old bytes retained");
  }finally{try(java.util.stream.Stream<Path> files=Files.walk(dir)){for(Path p:files.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
 }
}
