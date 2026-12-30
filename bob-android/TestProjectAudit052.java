package pl.localagent.ai;
import java.util.*;
import java.nio.charset.StandardCharsets;
public class TestProjectAudit052{
 public static void main(String[] args)throws Exception{
  LinkedHashMap<String,byte[]> files=new LinkedHashMap<>();
  files.put("a.py","def f():\r\n    return 1\r\n".getBytes(StandardCharsets.UTF_8));files.put("b.py",files.get("a.py").clone());files.put("c.py","def f():\n    return 1\n".getBytes(StandardCharsets.UTF_8));files.put("bad.json","{\"x\":1} trailing".getBytes(StandardCharsets.UTF_8));files.put("tree.gd","extends RefCounted\n".getBytes(StandardCharsets.UTF_8));
  ProjectAudit052.Reader r=p->{if(!files.containsKey(p))throw new java.io.IOException();return files.get(p);};
  List<String> paths=new ArrayList<>(files.keySet());
  String s=ProjectAudit052.syntax(ProjectAudit052.scan(r,paths,false,true));
  if(!s.contains("błędy: 1")||!s.contains("Python bez pełnego parsera: 3")||!s.contains("GDScript bez wykrytej usterki: 1"))throw new AssertionError(s);
  s=ProjectAudit052.duplicates(ProjectAudit052.scan(r,paths,false,false));
  if(!s.contains("Grupy identyczne: 1")||!s.contains("a.py = b.py")||s.contains("c.py"))throw new AssertionError(s);
  if(!ProjectAudit052.compare(r,"a.py","b.py").contains("Identyczne bajtowo")||!ProjectAudit052.compare(r,"a.py","c.py").contains("Różne bajtowo"))throw new AssertionError();
  if(ProjectAudit052.command("Porównaj pliki a.py i b.py")==null||ProjectAudit052.command("Porównaj pliki a.py i a.py")!=null)throw new AssertionError("command");
  for(int i=0;i<50;i++)paths.add("z"+i+".py");
  if(!ProjectAudit052.scan(r,paths,false,false).limited)throw new AssertionError("cap");
  System.out.println("PASS: bounded project audit, exact CRLF-aware duplicate and comparison; parser limitations disclosed.");
 }
}
