package pl.localagent.ai;
public class TestStandaloneTools052{
 public static void main(String[] args){
  StandaloneTools052.Request r=StandaloneTools052.requested("Utwórz prosty kalkulator HTML w pliku calc.html");
  if(r==null||!r.path.equals("calc.html")||!StandaloneTools052.content(r.kind).contains("Nie można dzielić przez zero"))throw new AssertionError();
  r=StandaloneTools052.requested("Zrób konwerter długości HTML w pliku length.html");
  if(r==null||!StandaloneTools052.content(r.kind).contains("units={"))throw new AssertionError();
  if(StandaloneTools052.requested("Utwórz kalkulator HTML w pliku ../calc.html")!=null)throw new AssertionError();
  try{
   for(String kind:new String[]{"calculator","length"}){
    StringBuilder digest=new StringBuilder();for(byte b:java.security.MessageDigest.getInstance("SHA-256").digest(StandaloneTools052.content(kind).getBytes(java.nio.charset.StandardCharsets.UTF_8)))digest.append(String.format(java.util.Locale.ROOT,"%02x",b&255));
    String expected=kind.equals("calculator")?"cb17297c63bb7eaf098386a2378d277c844d6a360fc8d1386169320ae43908b7":"62c0d9f2b15ae5b8241ed5897f113d2678b9fd1111b730bc71f19b7c79f27302";
    if(!digest.toString().equals(expected))throw new AssertionError("template mismatch");
   }
  }catch(Exception e){throw new AssertionError(e);}
  System.out.println("PASS: fixed offline HTML templates, safe filename and explicit creation intent.");
 }
}
