package pl.localagent.ai;
public final class TestGdscriptGuard049{
 static String s(String body){return "extends RefCounted\n\nfunc step(x: float, y: float) -> float:\n"+body+"\n";}
 public static void main(String[] args){
  if(!GdscriptGuard049.issue(s("    return (x + y) % 360")).contains("operand float"))throw new AssertionError();
  if(!GdscriptGuard049.issue(s("    n = x + y\n    return clampf(n, 0.0, 100.0)")).contains("deklaracji var"))throw new AssertionError();
  if(!GdscriptGuard049.issue(s("    var n = x + y\n    return n % 360")).contains("operand float"))throw new AssertionError();
  for(String body:new String[]{"    return fposmod(x+y,360.0)","    var n = x + y\n    return clampf(n, 0.0, 100.0)","    return x*y;","    return int(x)%360"})if(GdscriptGuard049.issue(s(body))!=null)throw new AssertionError(body);
  System.out.println("PASS: narrow GDScript syntax guard");
 }
}
