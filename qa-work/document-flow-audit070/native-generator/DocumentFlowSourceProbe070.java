package pl.localagent.ai;
import org.json.*;import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.util.*;
public class DocumentFlowSourceProbe070{
 public static void main(String[] args)throws Exception{
  byte[] tpl=Files.readAllBytes(Paths.get(args[0]));
  for(int i=1;i<args.length;i+=3){
   JSONObject goal=new JSONObject(new String(Files.readAllBytes(Paths.get(args[i])),StandardCharsets.UTF_8));byte[] python=Files.readAllBytes(Paths.get(args[i+1]));
   if(!DocumentFlowSource070.verifySource(tpl,python))throw new AssertionError("Python parity failed "+args[i]);
   byte[] nativeSource=DocumentFlowSource070.source(tpl,goal);if(!DocumentFlowSource070.verifySource(tpl,nativeSource))throw new AssertionError();
   Files.write(Paths.get(args[i+2]),nativeSource);System.out.println("PASS JVM native source generation "+DocumentFlowSource070.packageName(goal)+" "+ArtifactPhoto.sha(nativeSource));
  }
  byte[] changed=tpl.clone();changed[0]^=1;JSONObject g=new JSONObject(new String(Files.readAllBytes(Paths.get(args[1])),StandardCharsets.UTF_8));
  try{DocumentFlowSource070.source(changed,g);throw new AssertionError("tamper accepted");}catch(java.io.IOException expected){}
  System.out.println("PASS pinned native template tamper hold");
 }
}
