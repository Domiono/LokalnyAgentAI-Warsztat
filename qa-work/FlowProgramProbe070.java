package pl.localagent.ai;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import org.json.*;
public final class FlowProgramProbe070 {
 public static void main(String[] args)throws Exception{
  byte[] tpl=Files.readAllBytes(Paths.get(args[0]));JSONObject goal=new JSONObject(new String(Files.readAllBytes(Paths.get(args[1])),StandardCharsets.UTF_8));
  byte[] raw=FlowProgram070.source(tpl,goal);if(!FlowProgram070.verifySource(tpl,raw))throw new AssertionError("source");
  Files.write(Paths.get(args[2]),raw);
  JSONObject bad=new JSONObject(goal.toString());bad.put("network","public_read");
  try{FlowProgram070.source(tpl,bad);throw new AssertionError("network");}catch(java.io.IOException expected){}
  bad=new JSONObject(goal.toString());bad.getJSONArray("nodes").getJSONObject(5).put("expression","total + 1");
  try{FlowProgram070.source(tpl,bad);throw new AssertionError("cycle");}catch(java.io.IOException expected){}
  raw[raw.length-1]=1;if(FlowProgram070.verifySource(tpl,raw))throw new AssertionError("tamper");
  System.out.println("FLOW070_ANDROID_SOURCE_PARITY_HOLDS_OK");
 }
}
