package pl.localagent.ai;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.util.*;import java.util.concurrent.TimeUnit;
public class TestJournaledImport073 {
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 static byte[] header(int n){byte[] b=new byte[n];ByteBuffer v=ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN);v.put(new byte[]{'G','G','U','F'}).putInt(3).putLong(1).putLong(0);return b;}
 static final byte[] GOOD=header(128);
 static class Live {
  final TestImportJournal073.Case c;final JournaledModelImport073 session;final StartupCancel066 ticket=new StartupCancel066();
  Live(Path p)throws Exception{c=new TestImportJournal073.Case(p);session=new JournaledModelImport073(p.toFile(),c.j);}
  SafeModelImport072.Candidate stage(byte[] data,SafeModelImport072.Progress progress)throws Exception{return session.stage(new ByteArrayInputStream(data),data.length,TestImportJournal073.sha(data),()->Files.getFileStore(c.root).getUsableSpace(),ticket,progress);}
  String previous="old";
  final SafeModelImport072.Selection selection=new SafeModelImport072.Selection(){
   public String current(){return previous;}
   public boolean compareAndSet(String expected,String next)throws Exception{
    if(!expected.equals(previous))return false;
    Path pointer=c.root.resolve("selected.txt"),tmp=Files.createTempFile(c.root,".select-",".tmp");
    try(FileOutputStream file=new FileOutputStream(tmp.toFile())){file.write(next.getBytes(java.nio.charset.StandardCharsets.US_ASCII));file.getFD().sync();}
    Files.move(tmp,pointer,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);previous=next;c.scope.registeredPointer=next;c.scope.protectedNames.add(next.split(":")[0]);return true;
   }
   public boolean discardIfUnreferenced(SafeModelImport072.Candidate candidate)throws Exception{return session.discardStopped(candidate);}
  };
  final class Owner implements SafeModelImport072.Activation{
   final SafeModelImport072.Candidate candidate;final boolean ready,stopProof;Process child;
   Owner(SafeModelImport072.Candidate c,boolean ready,boolean stopProof){candidate=c;this.ready=ready;this.stopProof=stopProof;}
   public void start(File p,StartupCancel066 ticket)throws Exception{need(candidate.file.equals(p),"exact candidate");session.beforeActivation(candidate);child=new ProcessBuilder(System.getProperty("java.home")+"/bin/java","-cp",System.getProperty("java.class.path"),TestJournaledImport073.class.getName(),"worker").start();ticket.bind(child);}
   public boolean healthy(){return ready&&child!=null&&child.isAlive();}
   public boolean stillReady(){return healthy();}
   public boolean stopAndConfirm()throws Exception{if(!stopProof)return false;return stop();}
   boolean stop()throws Exception{if(child==null)return true;child.destroy();return child.waitFor(5,TimeUnit.SECONDS)&&!child.isAlive();}
  }
 }
 public static void main(String[] args)throws Exception{
  if(args.length>0){
   if(args[0].equals("worker")){Thread.sleep(30000);return;}
   Live x=new Live(Paths.get(args[1]));
   if(args[0].equals("copy"))x.stage(header(10*1024*1024),(n,t)->{if(n==JournaledModelImport073.CHECKPOINT)Runtime.getRuntime().halt(77);});
   else{SafeModelImport072.Candidate candidate=x.stage(GOOD,null);if(args[0].equals("activation"))x.session.beforeActivation(candidate);if(args[0].equals("registered")){x.session.beforeActivation(candidate);need(x.selection.compareAndSet("old",candidate.pointer()),"registry");}Runtime.getRuntime().halt(77);}
   throw new AssertionError("not halted");
  }
  Path dir=Files.createTempDirectory("journal-writer073");
  try{
   Live bad=new Live(dir.resolve("invalid"));try{bad.stage(new byte[128],null);throw new AssertionError("invalid imported");}catch(IOException expected){}bad.session.cleanupBeforeActivation();need(bad.c.store.read()==null,"invalid journal");bad.c.old();
   Live cancel=new Live(dir.resolve("cancel"));try{cancel.stage(header(2*1024*1024),(n,t)->cancel.ticket.requestCooperative(null));throw new AssertionError("cancel imported");}catch(IOException expected){}cancel.session.cleanupBeforeActivation();need(cancel.c.store.read()==null,"cancel journal");cancel.c.old();
   Live ok=new Live(dir.resolve("ok"));SafeModelImport072.Candidate candidate=ok.stage(GOOD,null);Live.Owner owner=ok.new Owner(candidate,true,true);
   try{need(SafeModelImport072.activate(candidate,"old",ok.selection,owner,ok.ticket),"healthy activation");ok.session.success();need(ok.c.store.read()==null&&Arrays.equals(Files.readAllBytes(candidate.file.toPath()),GOOD)&&Files.readString(ok.c.root.resolve("selected.txt")).equals(candidate.pointer()),"normal commit preserved");ok.c.old();}finally{need(owner.stop(),"cleanup healthy child");}
   Live badHealth=new Live(dir.resolve("health"));candidate=badHealth.stage(GOOD,null);owner=badHealth.new Owner(candidate,false,true);
   need(!SafeModelImport072.activate(candidate,"old",badHealth.selection,owner,badHealth.ticket)&&!owner.child.isAlive()&&badHealth.c.store.read()==null&&!candidate.file.exists(),"failed health exact owner stop and cleanup");badHealth.c.old();
   Live uncertain=new Live(dir.resolve("uncertain-owner"));candidate=uncertain.stage(GOOD,null);owner=uncertain.new Owner(candidate,false,false);
   try{need(!SafeModelImport072.activate(candidate,"old",uncertain.selection,owner,uncertain.ticket)&&owner.child.isAlive()&&candidate.file.exists()&&uncertain.c.store.read()!=null,"uncertain stop must preserve");TestImportJournal073.held(()->uncertain.c.j.inspect());uncertain.c.old();}finally{need(owner.stop(),"test child cleanup");}
   System.out.println("PASS actual journaled writer invalid/cancel cleanup, healthy real child pointer commit+no deletion, failed-health exact stopped child cleanup, uncertain live owner HOLD");
   for(String mode:Arrays.asList("copy","staged","activation","registered")){
    Path path=dir.resolve("halt-"+mode);Process child=new ProcessBuilder(System.getProperty("java.home")+"/bin/java","-cp",System.getProperty("java.class.path"),TestJournaledImport073.class.getName(),mode,path.toString()).start();
    need(child.waitFor(25,TimeUnit.SECONDS)&&child.exitValue()==77,"actual halt "+mode);
    TestImportJournal073.Case c=new TestImportJournal073.Case(path);String raw=c.store.read();
    if(mode.equals("activation")){TestImportJournal073.held(()->c.j.inspect());TestImportJournal073.held(()->c.j.inspectRegistered());need(Files.exists(c.fs.path(c.target(raw))),"activation hold");}
    else if(mode.equals("registered")){String pointer=Files.readString(path.resolve("selected.txt"));c.scope.registeredPointer=pointer;c.scope.protectedNames.add(c.target(raw));TestImportJournal073.held(()->c.j.inspect());ImportJournal073.Review review=c.j.inspectRegistered();c.j.retireReviewed(review,true);need(c.store.read()==null&&Arrays.equals(Files.readAllBytes(c.fs.path(review.name)),GOOD),"registered retire deleted model");}
    else{ImportJournal073.Review review=c.j.inspect();need(review.st.size==(mode.equals("copy")?JournaledModelImport073.CHECKPOINT:128),"exact checkpoint");c.j.discard(review,true);need(c.store.read()==null&&!Files.exists(c.fs.path(review.name)),"only orphan discarded");}
    c.old();
   }
   System.out.println("PASS actual separate JVM halt of new writer after 8MiB checkpoint/staged rename/activation possible/registered commit; explicit verified discard or no-delete retirement, uncertain activation held, old model preserved");
  }finally{try(java.util.stream.Stream<Path> files=Files.walk(dir)){for(Path p:files.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
 }
}
