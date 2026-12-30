package pl.localagent.ai;
public class TestNumericSample052{
 public static void main(String[] args){
  NumericSample052.Request r=NumericSample052.request("Sprawdź funkcję net w pliku price.py dla 100; 0,1 oczekuję 90");
  if(r==null||!NumericSample052.run("def net(x,y):\n    return x * (1-y)\n",r).contains("Przykład zgodny"))throw new AssertionError();
  r=NumericSample052.request("Sprawdź funkcję step w pliku speed.gd dla 10; 2 oczekuję 2");
  if(!NumericSample052.run("extends RefCounted\nfunc step(a: float,b: float) -> float:\n    return a / b\n",r).contains("Przykład niezgodny"))throw new AssertionError();
  if(!NumericSample052.run("extends RefCounted\nfunc step(a: float,b: float) -> float:\n    return 1 / 2\n",r).contains("Nie mogę bezpiecznie"))throw new AssertionError();
  if(!NumericSample052.run("extends RefCounted\nfunc step(a: float,b: float) -> float:\n    return evil(a)\n",r).contains("Nie mogę bezpiecznie"))throw new AssertionError();
  System.out.println("PASS: named bounded pure arithmetic sample, Python/GDScript, no arbitrary calls or integer division.");
 }
}
