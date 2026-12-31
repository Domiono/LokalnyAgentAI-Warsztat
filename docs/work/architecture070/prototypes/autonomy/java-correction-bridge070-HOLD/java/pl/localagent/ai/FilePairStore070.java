package pl.localagent.ai;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.nio.channels.*;import java.util.*;
import static pl.localagent.ai.Portable070.*;
/** JVM test-only atomic pair transaction; no production/Android fsync claim. */
final class FilePairStore070 implements Challenge070.AtomicHost{
 final Path file,lock;FilePairStore070(Path dir){file=dir.resolve("interaction.json");lock=dir.resolve("interaction.lock");}
 public <T>T transaction(Challenge070.Work<T> work)throws Exception{
  try(FileChannel c=FileChannel.open(lock,StandardOpenOption.CREATE,StandardOpenOption.WRITE);FileLock l=c.lock()){
   final Map<String,Object>initial=Files.exists(file)?obj(parse(decode(Files.readAllBytes(file)))):map("live",null,"challenge",null);if(!keys(initial,"live","challenge"))throw new IOException("pair state");
   final Map<String,Object>changed=copy(initial);
   Challenge070.Pair pair=new Challenge070.Pair(){public String live(){return (String)changed.get("live");}public String challenge(){return (String)changed.get("challenge");}public void live(String x){changed.put("live",x);}public void challenge(String x){changed.put("challenge",x);}};
   T out=work.run(pair);if(same(initial,changed))return out;
   Path tmp=Files.createTempFile(file.getParent(),"interaction-",".tmp");
   try{try(FileChannel ch=FileChannel.open(tmp,StandardOpenOption.WRITE)){ByteBuffer b=ByteBuffer.wrap(utf8(canonical(changed)));while(b.hasRemaining())ch.write(b);ch.force(true);}Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(FileChannel dir=FileChannel.open(file.getParent(),StandardOpenOption.READ)){dir.force(true);}}finally{Files.deleteIfExists(tmp);}return out;
  }
 }
}
