package pl.localagent.ai;
import java.io.*;
import java.util.Arrays;
/** Bounded caller-supplied byte IO; no provider details or automatic retries. */
final class VerifiedSave049{
 interface Open {OutputStream output()throws IOException;}
 interface Read {byte[] bytes()throws Exception;}
 static boolean writeVerified(byte[] intended,Open open,Read read)throws IOException{
  try(OutputStream out=open.output()){if(out==null)throw new IOException("Nie uzyskano zapisu.");out.write(intended);}
  try{return Arrays.equals(intended,read.bytes());}catch(Exception e){return false;}
 }
}
