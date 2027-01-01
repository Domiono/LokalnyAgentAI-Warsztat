package pl.localagent.ai;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;
/** Private immutable candidate; never modifies any previous model path. HOLD until Android integration. */
final class SafeModelImport072 {
 static final long CAP=8L*1024*1024*1024,RESERVE=256L*1024*1024;
 interface Space{long usable()throws IOException;}
 interface Progress{void bytes(long n,long expected);}
 interface Selection{String current()throws Exception;boolean compareAndSet(String expected,String next)throws Exception;default boolean discardIfUnreferenced(Candidate candidate)throws Exception{return false;}}
 interface Activation{
  void start(File candidate,StartupCancel066 ticket)throws Exception;
  boolean healthy()throws Exception;
  boolean stillReady()throws Exception; // exact owned process, never a new launch
  boolean stopAndConfirm()throws Exception;
 }
 static final class Candidate{
  final File root,file;final long size;final String sha;
  private Candidate(File root,File file,long size,String sha){this.root=root;this.file=file;this.size=size;this.sha=sha;}
  String pointer(){return file.getName()+":"+size+":"+sha;}
 }
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 static boolean named(String name){return name!=null&&name.matches("imported-[a-f0-9]{32}\\.gguf");}
 private static int next(InputStream in,byte[] buf,StartupCancel066 ticket)throws Exception{
  for(int z=0;z<3;z++){ticket.check();if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Przerwano import.");
   int n=in.read(buf);ticket.check();if(Thread.currentThread().isInterrupted())throw new InterruptedIOException("Przerwano import.");
   if(n!=0)return n;
  }throw new IOException("Źródło nie dostarcza danych.");
 }
 private static void header(byte[] m,long size)throws IOException{
  if(m.length!=24||m[0]!='G'||m[1]!='G'||m[2]!='U'||m[3]!='F')throw new IOException("Niepełny nagłówek GGUF.");
  ByteBuffer b=ByteBuffer.wrap(m).order(ByteOrder.LITTLE_ENDIAN);int version=b.getInt(4);
  if(version!=2&&version!=3){b.order(ByteOrder.BIG_ENDIAN);version=b.getInt(4);}
  long tensors=b.getLong(8),metadata=b.getLong(16);
  // Only header sanity / impossible lower bounds, NOT full model compatibility.
  if((version!=2&&version!=3)||tensors<1||metadata<0||size<24||tensors>(size-24)/24||metadata>(size-24)/12)throw new IOException("Nieprawidłowy nagłówek GGUF.");
 }
 private static File root(File input)throws IOException{
  if(input==null||!input.isDirectory()||Files.isSymbolicLink(input.toPath()))throw new IOException("Brak prywatnego katalogu modelu.");
  return input.getCanonicalFile();
 }
 static Candidate record(File base,String pointer)throws Exception{
  if(pointer==null)throw new IOException("Brak potwierdzonego importu.");
  String[] p=pointer.split(":",-1);
  if(p.length!=3||!named(p[0])||!p[1].matches("[1-9][0-9]{0,10}")||!p[2].matches("[a-f0-9]{64}"))throw new IOException("Nieprawidłowy rejestr importu.");
  long size=Long.parseLong(p[1]);if(size<24||size>CAP)throw new IOException("Nieprawidłowy rozmiar importu.");
  File dir=root(base);return new Candidate(dir,new File(dir,p[0]),size,p[2]);
 }
 static void verifyRegistered(File root,String pointer,StartupCancel066 ticket)throws Exception{verify(record(root,pointer),ticket);}
 private static void verify(Candidate c,StartupCancel066 ticket)throws Exception{
  if(!named(c.file.getName())||!c.file.getParentFile().getCanonicalFile().equals(c.root)||!c.file.isFile()||Files.isSymbolicLink(c.file.toPath())||!c.file.getCanonicalFile().equals(c.file)||c.file.length()!=c.size)throw new IOException("Kandydat modelu zmienił się.");
  long n=0,stamp=c.file.lastModified();MessageDigest h=MessageDigest.getInstance("SHA-256");byte[] first=new byte[24];
  try(InputStream in=new FileInputStream(c.file)){
   new DataInputStream(in).readFully(first);header(first,c.size);h.update(first);n=24;byte[] b=new byte[1024*1024];
   for(int k;(k=next(in,b,ticket))!=-1;){if(n+k>c.size)throw new IOException("Kandydat modelu zmienił się.");h.update(b,0,k);n+=k;}
  }
  if(n!=c.size||c.file.length()!=c.size||stamp!=c.file.lastModified()||!hex(h.digest()).equals(c.sha))throw new IOException("Kandydat modelu zmienił się.");
 }
 static Candidate stage(File root,InputStream source,long expected,String expectedSha,Space space,StartupCancel066 ticket,Progress progress)throws Exception{
  return stage(root,source,expected,expectedSha,space,ticket,progress,CAP,RESERVE);
 }
 /** Explicit test seam for small caps; production caller must use fixed public overload. */
 static Candidate stage(File base,InputStream source,long expected,String expectedSha,Space space,StartupCancel066 ticket,Progress progress,long cap,long reserve)throws Exception{
  File root=root(base);
  if(source==null||space==null||ticket==null||cap<24||cap>CAP||reserve<0||reserve>RESERVE||expected< -1||expected>cap||expected>=0&&expected<24||expectedSha!=null&&!expectedSha.matches("[a-f0-9]{64}"))throw new IOException("Nieprawidłowy rozmiar lub źródło importu.");
  ticket.check();long free=space.usable();if(free<reserve||expected>=0&&free-reserve<expected)throw new IOException("Za mało wolnego miejsca na kandydat modelu.");
  String id=UUID.randomUUID().toString().replace("-","");File part=new File(root,".import-"+id+".part"),target=new File(root,"imported-"+id+".gguf");
  if(!part.createNewFile())throw new IOException("Kandydat już istnieje.");
  boolean moved=false,accepted=false;long n=0;MessageDigest h=MessageDigest.getInstance("SHA-256");
  try{
   byte[] b=new byte[1024*1024];byte[] prefix=new byte[24];int prefixN=0;
   try(FileOutputStream out=new FileOutputStream(part)){
    for(int k;(k=next(source,b,ticket))!=-1;){
     if(k>cap-n||expected>=0&&k>expected-n||space.usable()<reserve+k)throw new IOException("Limit importu lub miejsca.");
     int take=Math.min(k,24-prefixN);if(take>0){System.arraycopy(b,0,prefix,prefixN,take);prefixN+=take;}
     // Reject bad magic immediately; header count feasibility validated after exact byte count.
     if(prefixN>=4&&(prefix[0]!='G'||prefix[1]!='G'||prefix[2]!='U'||prefix[3]!='F'))throw new IOException("To nie jest model GGUF.");
     out.write(b,0,k);h.update(b,0,k);n+=k;if(progress!=null)progress.bytes(n,expected);
    }
    ticket.check();out.getFD().sync();
   }
   if(prefixN!=24||expected>=0&&n!=expected||part.length()!=n)throw new IOException("Niepełny import modelu.");
   header(prefix,n);String actual=hex(h.digest());if(expectedSha!=null&&!actual.equals(expectedSha))throw new IOException("Niezgodna suma modelu.");
   // Private app directory, random exact destination, no user-selected target path.
   if(Files.exists(target.toPath(),LinkOption.NOFOLLOW_LINKS))throw new IOException("Kandydat już istnieje.");
   Files.move(part.toPath(),target.toPath(),StandardCopyOption.ATOMIC_MOVE);moved=true;
   Candidate c=new Candidate(root,target,n,actual);verify(c,ticket);accepted=true;return c;
  }finally{if(!accepted){if(moved)Files.deleteIfExists(target.toPath());else Files.deleteIfExists(part.toPath());}}
 }
 /** On success keep exact healthy owner and atomically switch only the selection pointer.
  * On uncertain cleanup/commit keep unselected candidate; never erase old bytes.
  * Existing worker lease and engine admission are required by the host.
  */
 static boolean activate(Candidate c,String previous,Selection select,Activation engine,StartupCancel066 ticket)throws Exception{
  if(c==null||select==null||engine==null||ticket==null)throw new IOException("Brak kandydata.");
  boolean committed=false,started=false;
  try{
   ticket.check();if(!Objects.equals(select.current(),previous))throw new IOException("Wybór modelu zmienił się.");
   // stage already re-read immutable candidate; check exact bytes again before handing to engine.
   verify(c,ticket);ticket.check();started=true;engine.start(c.file,ticket);
   ticket.check();if(!engine.healthy())return false;
   if(ticket.finish())return false; // exact linearization; later cancel is too late
   if(!engine.stillReady())return false;
   if(!select.compareAndSet(previous,c.pointer()))return false;
   committed=true;return true;
  }finally{
   if(!committed){ticket.finish();boolean stopped=!started;
    if(started)try{stopped=engine.stopAndConfirm();}catch(Exception ignored){stopped=false;}
    // A selector exception may have committed; never remove a potentially selected file.
    // Selection owns the exact atomic reference check and deletion, not a TOCTOU boolean.
    if(stopped)try{select.discardIfUnreferenced(c);}catch(Exception ignored){}
   }
  }
 }
}
