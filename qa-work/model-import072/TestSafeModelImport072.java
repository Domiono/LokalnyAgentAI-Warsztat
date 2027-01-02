package pl.localagent.ai;
import java.io.*;import java.net.*;import java.nio.*;import java.nio.file.*;import java.security.*;
import java.util.*;import java.util.concurrent.*;
/** Actual small filesystem transactions and actual no-model loopback health child. */
public class TestSafeModelImport072{
 static final String OLD="model.gguf:prior-selection";static final byte[] OLD_BYTES="GGUF-old-synthetic-bytes-never-replaced".getBytes(java.nio.charset.StandardCharsets.US_ASCII);
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 interface Work{void run()throws Exception;}
 static void held(Work f)throws Exception{try{f.run();throw new AssertionError("unexpected import acceptance");}catch(IOException expected){}}
 static byte[] headerFixture(int size){ByteBuffer b=ByteBuffer.allocate(size).order(ByteOrder.LITTLE_ENDIAN);b.put(new byte[]{'G','G','U','F'}).putInt(3).putLong(1).putLong(0);return b.array();}
 static String sha(byte[] b)throws Exception{return SafeModelImport072.hex(MessageDigest.getInstance("SHA-256").digest(b));}
 static class Selector implements SafeModelImport072.Selection{
  final Path root,file;Selector(Path r){root=r;file=r.resolve("selected.txt");}
  public synchronized String current()throws Exception{return Files.readString(file);}
  public synchronized boolean compareAndSet(String expected,String next)throws Exception{
   if(!current().equals(expected))return false;
   Path t=Files.createTempFile(root,".pointer-",".tmp");
   try(FileOutputStream out=new FileOutputStream(t.toFile())){out.write(next.getBytes(java.nio.charset.StandardCharsets.UTF_8));out.getFD().sync();}
   Files.move(t,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);return true;
  }
 }
 static class Fixture{
  final Path root,old;final Selector select;final byte[] data=headerFixture(128);
  Fixture(Path r)throws Exception{root=Files.createDirectory(r);old=root.resolve("model.gguf");Files.write(old,OLD_BYTES);select=new Selector(root);Files.writeString(select.file,OLD);}
  SafeModelImport072.Candidate stage(StartupCancel066 ticket)throws Exception{return SafeModelImport072.stage(root.toFile(),new ByteArrayInputStream(data),data.length,sha(data),()->Files.getFileStore(root).getUsableSpace(),ticket,null);}
  void oldIntact()throws Exception{need(Arrays.equals(Files.readAllBytes(old),OLD_BYTES),"old file changed");}
  void oldSelected()throws Exception{oldIntact();need(select.current().equals(OLD),"old pointer changed");}
  long candidates()throws Exception{try(java.util.stream.Stream<Path>s=Files.list(root)){return s.filter(x->x.getFileName().toString().startsWith("imported-")||x.getFileName().toString().startsWith(".import-")).count();}}
 }
 static List<String> javaCmd(String...args){List<String> cmd=new ArrayList<>(Arrays.asList(Paths.get(System.getProperty("java.home"),"bin","java").toString(),"-cp",System.getProperty("java.class.path"),TestSafeModelImport072.class.getName()));cmd.addAll(Arrays.asList(args));return cmd;}
 static class Health implements SafeModelImport072.Activation{
  final Fixture fixture;final boolean ready,cancelAtHealth,changeSelection;Process owner;Path port;StartupCancel066 ticket;
  Health(Fixture f,boolean ready,boolean cancelAtHealth,boolean changeSelection){fixture=f;this.ready=ready;this.cancelAtHealth=cancelAtHealth;this.changeSelection=changeSelection;}
  public void start(File candidate,StartupCancel066 t)throws Exception{
   need(candidate.isFile()&&candidate.getParentFile().getCanonicalFile().equals(fixture.root.toFile().getCanonicalFile()),"candidate not isolated");fixture.oldIntact();ticket=t;
   port=fixture.root.resolve("health-port");owner=new ProcessBuilder(javaCmd("--health",port.toString(),ready?"ok":"fail")).redirectErrorStream(true).start();
   t.bind(owner);long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(5);
   while(!Files.exists(port)){t.check();if(!owner.isAlive()||System.nanoTime()>deadline)throw new IOException("synthetic health child failed");Thread.sleep(10);}
  }
  public boolean healthy()throws Exception{
   int n=Integer.parseInt(Files.readString(port));HttpURLConnection c=(HttpURLConnection)new URL("http://127.0.0.1:"+n+"/health").openConnection();c.setInstanceFollowRedirects(false);c.setConnectTimeout(2000);c.setReadTimeout(2000);
   boolean ok;try{ok=c.getResponseCode()==200;if(ok){try(InputStream in=c.getInputStream()){ok=new String(in.readAllBytes(),java.nio.charset.StandardCharsets.UTF_8).equals("{\"status\":\"ok\"}");}}}finally{c.disconnect();}
   if(cancelAtHealth)need(ticket.requestCooperative(owner),"late model cancel denied");
   if(changeSelection)need(fixture.select.compareAndSet(OLD,"other-current-selection"),"stale selection mutation");
   return ok&&owner.isAlive();
  }
  public boolean stillReady(){return owner!=null&&owner.isAlive();}
  public boolean stopAndConfirm()throws Exception{if(owner==null)return true;owner.destroy();boolean ok=owner.waitFor(5,TimeUnit.SECONDS);Files.deleteIfExists(port);return ok&&!owner.isAlive();}
 }
 static void healthWorker(Path port,boolean ready)throws Exception{
  try(ServerSocket s=new ServerSocket(0,8,InetAddress.getByName("127.0.0.1"))){
   Path tmp=Files.createTempFile(port.getParent(),".health-port-",".tmp");Files.writeString(tmp,Integer.toString(s.getLocalPort()));Files.move(tmp,port,StandardCopyOption.ATOMIC_MOVE);
   while(true){try(Socket c=s.accept()){
    c.setSoTimeout(2000);BufferedReader in=new BufferedReader(new InputStreamReader(c.getInputStream(),java.nio.charset.StandardCharsets.US_ASCII));String line;
    while((line=in.readLine())!=null&&!line.isEmpty()){}
    byte[] body=(ready?"{\"status\":\"ok\"}":"{\"status\":\"loading\"}").getBytes(java.nio.charset.StandardCharsets.US_ASCII);
    OutputStream out=c.getOutputStream();out.write(("HTTP/1.1 "+(ready?"200 OK":"503 Unavailable")+"\r\nContent-Type: application/json\r\nContent-Length: "+body.length+"\r\nConnection: close\r\n\r\n").getBytes(java.nio.charset.StandardCharsets.US_ASCII));out.write(body);out.flush();
   }}
  }
 }
 public static void main(String[] args)throws Exception{
  if(args.length>0&&args[0].equals("--health")){healthWorker(Paths.get(args[1]),args[2].equals("ok"));return;}
  if(args.length>0&&args[0].startsWith("--crash-")){
   Path root=Paths.get(args[1]);StartupCancel066 t=new StartupCancel066();
   if(args[0].equals("--crash-copy")){
    byte[] data=headerFixture(2*1024*1024);
    SafeModelImport072.stage(root.toFile(),new ByteArrayInputStream(data),data.length,sha(data),()->Files.getFileStore(root).getUsableSpace(),t,(n,e)->Runtime.getRuntime().halt(77));
   }else{
    byte[] data=headerFixture(128);SafeModelImport072.stage(root.toFile(),new ByteArrayInputStream(data),data.length,sha(data),()->Files.getFileStore(root).getUsableSpace(),t,null);
   }Runtime.getRuntime().halt(77);return;
  }
  Path root=Files.createTempDirectory("safe-import-qa");
  try{
   Fixture f=new Fixture(root.resolve("invalid"));long free=Files.getFileStore(f.root).getUsableSpace();need(free>SafeModelImport072.RESERVE+1024,"host storage unavailable");
   held(()->SafeModelImport072.stage(f.root.toFile(),new ByteArrayInputStream(new byte[]{'G','G','U','F'}),-1,null,()->free,new StartupCancel066(),null));f.oldSelected();need(f.candidates()==0,"magic-only staging left");
   held(()->SafeModelImport072.stage(f.root.toFile(),new ByteArrayInputStream(f.data),f.data.length,"a".repeat(64),()->free,new StartupCancel066(),null));
   held(()->SafeModelImport072.stage(f.root.toFile(),new ByteArrayInputStream(f.data),f.data.length+1,null,()->free,new StartupCancel066(),null));
   final int[] reads={0};InputStream counting=new ByteArrayInputStream(f.data){public synchronized int read(byte[] b,int off,int len){reads[0]++;return super.read(b,off,len);}};
   held(()->SafeModelImport072.stage(f.root.toFile(),counting,f.data.length,null,()->SafeModelImport072.RESERVE+f.data.length-1,new StartupCancel066(),null));need(reads[0]==0,"disk preflight read source");
   held(()->SafeModelImport072.stage(f.root.toFile(),new ByteArrayInputStream(f.data),-1,null,()->free,new StartupCancel066(),null,64,0));
   InputStream zero=new InputStream(){public int read(){return 0;}public int read(byte[] b){return 0;}};
   held(()->SafeModelImport072.stage(f.root.toFile(),zero,-1,null,()->free,new StartupCancel066(),null));
   StartupCancel066 cancelCopy=new StartupCancel066();held(()->SafeModelImport072.stage(f.root.toFile(),new ByteArrayInputStream(f.data),f.data.length,null,()->free,cancelCopy,(n,e)->cancelCopy.requestCooperative(null)));
   f.oldSelected();need(f.candidates()==0,"failed/cancelled candidate remained");
   System.out.println("PASS truncated magic-only, wrong SHA/size, reserve before source read, cap before write, zero-progress and cooperative copy cancel: old exact bytes/pointer, no stage remains");
   Fixture bad=new Fixture(root.resolve("health-fail"));StartupCancel066 t=new StartupCancel066();SafeModelImport072.Candidate cand=bad.stage(t);bad.oldSelected();need(Arrays.equals(Files.readAllBytes(cand.file.toPath()),bad.data),"candidate bytes");
   Health h=new Health(bad,false,false,false);need(!SafeModelImport072.activate(cand,OLD,bad.select,h,t),"503 activated");bad.oldSelected();need(!h.owner.isAlive()&&bad.candidates()==0,"failed child/candidate cleanup");
   Fixture died=new Fixture(root.resolve("died-after-health"));t=new StartupCancel066();cand=died.stage(t);
   Health vanished=new Health(died,true,false,false){public boolean healthy()throws Exception{boolean accepted=super.healthy();need(accepted,"expected actual HTTP200");owner.destroy();need(owner.waitFor(5,TimeUnit.SECONDS),"healthy child exit");return true;}};
   need(!SafeModelImport072.activate(cand,OLD,died.select,vanished,t),"dead owner activated");died.oldSelected();need(!vanished.owner.isAlive()&&died.candidates()==0,"dead owner candidate cleanup");
   Fixture launchFailed=new Fixture(root.resolve("launch-failure-after-spawn"));t=new StartupCancel066();cand=launchFailed.stage(t);
   Health launch=new Health(launchFailed,true,false,false){public void start(File f,StartupCancel066 t)throws Exception{super.start(f,t);throw new IOException("synthetic start failed after real child");}};
   try{SafeModelImport072.activate(cand,OLD,launchFailed.select,launch,t);throw new AssertionError("start failure accepted");}catch(IOException expected){}
   launchFailed.oldSelected();need(!launch.owner.isAlive()&&launchFailed.candidates()==0,"failed launch owner cleanup");
   Fixture c=new Fixture(root.resolve("cancel-health"));t=new StartupCancel066();cand=c.stage(t);h=new Health(c,true,true,false);
   need(!SafeModelImport072.activate(cand,OLD,c.select,h,t),"cancel after ready committed");c.oldSelected();need(!h.owner.isAlive()&&c.candidates()==0,"cancel child/candidate cleanup");
   Fixture stale=new Fixture(root.resolve("stale-selection"));t=new StartupCancel066();cand=stale.stage(t);h=new Health(stale,true,false,true);
   need(!SafeModelImport072.activate(cand,OLD,stale.select,h,t),"stale selection overwritten");stale.oldIntact();need(stale.select.current().equals("other-current-selection")&&!h.owner.isAlive()&&stale.candidates()==0,"stale cleanup");
   Fixture ok=new Fixture(root.resolve("ready"));t=new StartupCancel066();cand=ok.stage(t);h=new Health(ok,true,false,false);
   try{need(SafeModelImport072.activate(cand,OLD,ok.select,h,t),"healthy candidate held");ok.oldIntact();need(ok.select.current().equals(cand.pointer())&&h.owner.isAlive()&&ok.candidates()==1,"atomic healthy selection");}finally{need(h.stopAndConfirm(),"healthy test child cleanup");}
   Fixture uncertain=new Fixture(root.resolve("uncertain-selector"));t=new StartupCancel066();cand=uncertain.stage(t);h=new Health(uncertain,true,false,false);
   Selector delegate=uncertain.select;SafeModelImport072.Selection ambiguous=new SafeModelImport072.Selection(){public String current()throws Exception{return delegate.current();}public boolean compareAndSet(String a,String b)throws Exception{need(delegate.compareAndSet(a,b),"atomic pointer");throw new IOException("interrupted after pointer");}};
   try{SafeModelImport072.activate(cand,OLD,ambiguous,h,t);throw new AssertionError("uncertain claimed success");}catch(IOException expected){}
   uncertain.oldIntact();need(uncertain.select.current().equals(cand.pointer())&&cand.file.isFile()&&!h.owner.isAlive(),"uncertain selected candidate deleted");
   System.out.println("PASS actual no-model HTTP503 health failure, owner died after HTTP200, launch failed after child start, cancellation after HTTP200, stale selection and exact owner cleanup; HTTP200 commits only pointer, old exact bytes remain; uncertain post-commit retains selected candidate");
   for(String mode:Arrays.asList("--crash-copy","--crash-stage")){
    Fixture crash=new Fixture(root.resolve(mode.substring(2)));Process child=new ProcessBuilder(javaCmd(mode,crash.root.toString())).start();need(child.waitFor(15,TimeUnit.SECONDS)&&child.exitValue()==77,"actual process halt");crash.oldSelected();need(crash.candidates()==1,"crash staging evidence");
   }
   System.out.println("PASS actual independent JVM process halt during copy and after atomic move: old exact model bytes + selection pointer survive; one private unselected incomplete/candidate retained, no automatic activation");
  }finally{try(java.util.stream.Stream<Path> x=Files.walk(root)){for(Path p:x.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
 }
}
