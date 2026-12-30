package pl.localagent.ai;
import java.util.*;
import java.nio.charset.StandardCharsets;
public class TestTraceAudit052{
 public static void main(String[] args)throws Exception{
  Map<String,String> files=new HashMap<>();
  files.put("logic/weather.gd","extends RefCounted\nfunc step():\n    pass\n");
  files.put("calc.py","def f():\n    return 3/0\n");
  files.put("crash.txt","Traceback (most recent call last):\n File \"/tmp/test/calc.py\", line 2, in f\nZeroDivisionError\n at: step (res://logic/weather.gd:3)\n at: other (res://missing.gd:7)");
  String s=TraceAudit052.run(p->files.get(p).getBytes(StandardCharsets.UTF_8),"crash.txt",new ArrayList<>(files.keySet()),false);
  if(!s.contains("calc.py:2")||!s.contains("logic/weather.gd:3")||s.contains("/tmp/test")||s.contains("missing.gd")||!s.contains("nie potwierdzona przyczyna"))throw new AssertionError(s);
  if(!TraceAudit052.locations("File \"/other/one/calc.py\", line 2",Arrays.asList("calc.py","one/calc.py")).isEmpty())throw new AssertionError();
  if(!TraceAudit052.locations("at: res://../evil.gd:2",Arrays.asList("evil.gd")).isEmpty())throw new AssertionError("traversal");
  System.out.println("PASS: verified unique source locations from Python/Godot log, no absolute path access or guessed cause.");
 }
}
