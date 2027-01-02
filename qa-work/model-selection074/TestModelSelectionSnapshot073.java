package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;
public final class TestModelSelectionSnapshot073 {
 static final String imported="imported-1234567890abcdef1234567890abcdef.gguf";
 static class BarrierFile extends File {
  final CountDownLatch observed=new CountDownLatch(1),rolled=new CountDownLatch(1);final int trigger;final AtomicInteger reads=new AtomicInteger();
  BarrierFile(File f,int trigger){super(f.getPath());this.trigger=trigger;}
  @Override public String getName(){String result=super.getName();if(reads.incrementAndGet()==trigger){observed.countDown();try{if(!rolled.await(5,TimeUnit.SECONDS))throw new AssertionError("rollback barrier timeout");}catch(InterruptedException e){Thread.currentThread().interrupt();throw new AssertionError(e);}}return result;}
 }
 static final class Old {volatile File model,conversationModelDuringCoding;
 private String modelSelectionText(){ModelProfiles p=ModelProfiles.byFile(model.getName());return "Model: "+(SafeModelImport072.named(model.getName())?"Importowany GGUF "+model.getName().substring(9,17):p==null?model.getName():p.name)+(model.isFile()?" · zapisany":" · niepobrany")+(conversationModelDuringCoding!=null?" · tylko na czas kodowania":" · Zmień");}
 }
 static final class Fixed {volatile File model,conversationModelDuringCoding;
 private String modelSelectionText(){final File displayed=model;final String name=displayed.getName();ModelProfiles p=ModelProfiles.byFile(name);return "Model: "+(SafeModelImport072.named(name)?"Importowany GGUF "+name.substring(9,17):p==null?name:p.name)+(displayed.isFile()?" · zapisany":" · niepobrany")+(conversationModelDuringCoding!=null?" · tylko na czas kodowania":" · Zmień");}
 }
 static void require(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("model-label-snapshot073");File normal=root.resolve("model.gguf").toFile(),candidate=root.resolve(imported).toFile();Files.write(normal.toPath(),new byte[]{1,2,3});Files.write(candidate.toPath(),new byte[]{4,5,6});
  ExecutorService ex=Executors.newSingleThreadExecutor();try{
   Old old=new Old();BarrierFile a=new BarrierFile(candidate,2);old.model=a;Future<?> f=ex.submit(()->{try{require(a.observed.await(5,TimeUnit.SECONDS),"old validated candidate");old.model=normal;}catch(InterruptedException e){throw new RuntimeException(e);}finally{a.rolled.countDown();}});
   try{old.modelSelectionText();throw new AssertionError("old race not reproduced");}catch(StringIndexOutOfBoundsException expected){require(normal.getName().length()==10&&a.reads.get()==2&&old.model==normal,"exact rollback");System.out.println("BASELINE reproduced actual Java volatile rollback race: imported-name predicate, then normal filename length10 substring(9,17) throws");}f.get(5,TimeUnit.SECONDS);
   Fixed fixed=new Fixed();BarrierFile b=new BarrierFile(candidate,1);fixed.model=b;Future<?> g=ex.submit(()->{try{require(b.observed.await(5,TimeUnit.SECONDS),"fixed captured candidate name");fixed.model=normal;}catch(InterruptedException e){throw new RuntimeException(e);}finally{b.rolled.countDown();}});
   String first=fixed.modelSelectionText();g.get(5,TimeUnit.SECONDS);require(first.equals("Model: Importowany GGUF 12345678 · zapisany · Zmień")&&b.reads.get()==1&&fixed.model==normal,"snapshot label not exact: "+first);
   String next=fixed.modelSelectionText();require(next.equals("Model: "+ModelProfiles.THREE.name+" · zapisany · Zmień"),"next label not current");
   require(java.util.Arrays.equals(Files.readAllBytes(normal.toPath()),new byte[]{1,2,3})&&java.util.Arrays.equals(Files.readAllBytes(candidate.toPath()),new byte[]{4,5,6}),"data changed");
   fixed.model=root.resolve("bielik-15b-chat.gguf").toFile();require(fixed.modelSelectionText().equals("Model: "+ModelProfiles.BIELIK_SMALL.name+" · niepobrany · Zmień"),"missing model label");fixed.conversationModelDuringCoding=normal;require(fixed.modelSelectionText().endsWith(" · tylko na czas kodowania"),"coding label");
   System.out.println("PASS exact fixed Java method in deterministic two-thread rollback: one captured name, coherent candidate label, next actual current normal label, no file change; missing/coding labels preserved");
  }finally{ex.shutdownNow();Files.delete(candidate.toPath());Files.delete(normal.toPath());Files.delete(root);}
 }
}
