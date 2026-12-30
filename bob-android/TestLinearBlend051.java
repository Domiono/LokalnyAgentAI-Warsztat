package pl.localagent.ai;
public final class TestLinearBlend051{
 public static void main(String[] args){
  if(!"linear_blend".equals(OfflineRepair.kind("Popraw liniową interpolację. Przy wadze 0 ma dać wartość bieżącą, przy wadze 1 docelową.")))throw new AssertionError();
  for(String src:new String[]{"def blend(a,b,w):\n    return a + b * w\n","extends RefCounted\nfunc step_blend(a: float,b: float,w: float) -> float:\n    return a + b * w\n"}){
   OfflineRepair.Candidate c=OfflineRepair.candidate("linear_blend",src);if(c==null||!OfflineRepair.verify(src,OfflineRepair.apply(src,c),c))throw new AssertionError();
  }
  System.out.println("PASS: explicit endpoints and bounded exact linear interpolation in Python/GDScript.");
 }
}
