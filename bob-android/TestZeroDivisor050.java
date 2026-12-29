package pl.localagent.ai;
public final class TestZeroDivisor050{
 public static void main(String[] args){
  String task="Dzielenie przez zero powoduje błąd. Przy dzielniku 0 ma zwracać 0. Popraw.";
  if(!"zero_divisor".equals(OfflineRepair.kind(task)))throw new AssertionError();
  if(OfflineRepair.kind("Dzielenie przez zero nie ma zwracać 0. Popraw")!=null)throw new AssertionError();
  for(String src:new String[]{"def divide(a,b):\n    return a / b\n","extends RefCounted\nfunc ratio(n: float, d: float) -> float:\n    return n / d\n"}){
   OfflineRepair.Candidate c=OfflineRepair.candidate("zero_divisor",src);
   if(c==null||!OfflineRepair.verify(src,OfflineRepair.apply(src,c),c))throw new AssertionError();
  }
  if(OfflineRepair.candidate("zero_divisor","def unrelated(a,b):\n    return a / b\n")!=null)throw new AssertionError();
  System.out.println("PASS: explicit zero divisor fallback, actual Python/GDScript proposal only, unrelated source held.");
 }
}
