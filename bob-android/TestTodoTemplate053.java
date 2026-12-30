package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
final class TestTodoTemplate053{
 public static void main(String[] args)throws Exception{
  StandaloneTools052.Request r=StandaloneTools052.requested("Utwórz prostą listę zadań HTML w pliku todo.html");
  if(r==null||!"todo".equals(r.kind)||!"todo.html".equals(r.path))throw new AssertionError("request");
  if(StandaloneTools052.requested("Utwórz listę zadań HTML w pliku ../todo.html")!=null)throw new AssertionError("path");
  StringBuilder hash=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(StandaloneTools052.content(r.kind).getBytes(StandardCharsets.UTF_8)))hash.append(String.format(java.util.Locale.ROOT,"%02x",b&255));
  if(!hash.toString().equals("edc9bb4cca3f588f25d50801820bfdea472920a8a18fdb7a62268395fc5f9c8e"))throw new AssertionError("SHA "+hash);
  System.out.println("PASS task list exact static offline template, named creation only, matching SHA");
 }
}
