package pl.localagent.ai;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.io.*;
public final class TestVerifiedSave049 {
 public static void main(String[] args)throws Exception{
  Path p=Files.createTempFile("bob-verified-save",".txt");
  try{
   byte[] expected="Nowa treść\n".getBytes(StandardCharsets.UTF_8);
   if(!VerifiedSave049.writeVerified(expected,()->Files.newOutputStream(p),()->Files.readAllBytes(p)))throw new AssertionError("real readback");
   if(VerifiedSave049.writeVerified(expected,()->Files.newOutputStream(p),()->{Files.writeString(p,"outside edit");return Files.readAllBytes(p);}))throw new AssertionError("false positive");
   if(!Files.readString(p).equals("outside edit"))throw new AssertionError("external write overwritten");
   if(VerifiedSave049.writeVerified(expected,()->Files.newOutputStream(p),()->{throw new IOException("read error");}))throw new AssertionError("failed read confirmed");
   System.out.println("PASS: verified real file readback, concurrent mismatch and failed read unconfirmed");
  }finally{Files.deleteIfExists(p);}
 }
}
