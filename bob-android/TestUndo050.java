package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
public final class TestUndo050{
 static byte[] bytes(String s){return s.getBytes(StandardCharsets.UTF_8);}
 static final class S implements Undo050.Store{
  String saved="";public Undo050.Record load()throws Exception{return Undo050.decode(saved);}
  public void save(Undo050.Record r)throws Exception{saved=r==null?"":Undo050.encode(r);}
 }
 static final class T implements Undo050.Target{
  final Path p;String id="doc1";boolean revoked=false,notTruncate=false,readFail=false;
  T(Path p){this.p=p;}
  public String identity(String path)throws IOException{if(revoked||!Files.exists(p))throw new IOException("revoked");return id;}
  public byte[] read(String path)throws Exception{identity(path);if(readFail)throw new IOException("read failed");return Files.readAllBytes(p);}
  public OutputStream open(String path,String expected)throws IOException{
   if(!identity(path).equals(expected))throw new IOException("different target");
   return notTruncate?Files.newOutputStream(p,StandardOpenOption.WRITE):Files.newOutputStream(p);
  }
 }
 interface Run {void run()throws Exception;}
 static void fail(Run run)throws Exception{try{run.run();throw new AssertionError("unexpected success");}catch(IOException expected){}}
 static void check(boolean b){if(!b)throw new AssertionError("check failed");}
 public static void main(String[] args)throws Exception{
  Path p=Files.createTempFile("bob-undo",".txt");
  try{
   S s=new S();T t=new T(p);byte[] old=bytes("abc\r\n"),after=bytes("abcdefg\n");
   Files.write(p,old);Undo050.Record r=Undo050.prepare(s,"proj","script.txt",t.id,old,after);
   fail(()->Undo050.candidate(s,t,"proj"));check(Arrays.equals(s.load().original,old));
   Files.write(p,after);Undo050.verify(s,t,r);
   S restarted=new S();restarted.saved=s.saved;check(Undo050.candidate(restarted,t,"proj").id.equals(r.id));
   fail(()->Undo050.candidate(restarted,t,"other"));t.revoked=true;fail(()->Undo050.restore(restarted,t,"proj",r.id));t.revoked=false;
   t.id="replacement";fail(()->Undo050.restore(restarted,t,"proj",r.id));t.id="doc1";
   Files.write(p,bytes("external"));fail(()->Undo050.verifiedCurrent(t,r));fail(()->Undo050.restore(restarted,t,"proj",r.id));check(Files.readString(p).equals("external"));Files.write(p,after);
   fail(()->Undo050.restore(restarted,t,"proj","bad nonce"));
   // A non-truncating provider must not report success.
   t.notTruncate=true;fail(()->Undo050.restore(restarted,t,"proj",r.id));check(restarted.load()!=null);check(!Arrays.equals(Files.readAllBytes(p),old));t.notTruncate=false;
   Files.write(p,after);t.readFail=true;fail(()->Undo050.restore(restarted,t,"proj",r.id));t.readFail=false;check(Arrays.equals(Files.readAllBytes(p),after));
   check(Arrays.equals(Files.readAllBytes(p),after));Undo050.restore(restarted,t,"proj",r.id);check(Arrays.equals(Files.readAllBytes(p),old));check(restarted.load()==null);
   check(Undo050.requested("Cofnij ostatnią poprawkę."));check(!Undo050.requested("napisz poradnik jak cofnąć ostatnią poprawkę"));
   System.out.println("PASS: persisted restart, exact CRLF, moved/revoked/external target, non-truncation unconfirmed, read failure, one-time approved restore");
  }finally{Files.deleteIfExists(p);}
 }
}
