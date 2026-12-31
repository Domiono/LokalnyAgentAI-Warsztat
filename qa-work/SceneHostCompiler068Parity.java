package pl.localagent.ai;
import java.io.*;
import java.util.Base64;
import java.nio.charset.StandardCharsets;
/** Synthetic source facts only; real Java host compiler, no JSON stub or model invocation. */
public final class SceneHostCompiler068Parity {
 public static void main(String[] args)throws Exception{
  int n=0;
  try(BufferedReader in=new BufferedReader(new InputStreamReader(new FileInputStream(args[0]),StandardCharsets.UTF_8))){
   for(String line;(line=in.readLine())!=null;){String[] row=line.split("\\t",-1);String text=new String(Base64.getDecoder().decode(row[0]),StandardCharsets.UTF_8),expected=new String(Base64.getDecoder().decode(row[1]),StandardCharsets.UTF_8);
    SceneHostCompiler068.Plan p=null;try{p=SceneHostCompiler068.compile(text);}catch(IOException held){}
    String actual=p==null?"HOLD":String.join("\n",p.canonical);
    if(!actual.equals(expected))throw new AssertionError("case "+n+" expected "+expected+" actual "+actual);n++;
   }
  }
  if(n<11)throw new AssertionError();System.out.println("PASS JVM actual scene source fact plan parity "+n);
 }
}
