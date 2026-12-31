package pl.localagent.ai;
public final class TestGoalReport068{
 public static void main(String[] args)throws Exception{
  for(String q:new String[]{"Zrób z tego raport do druku","Zrob z tego raport do druku","Zapisz wyniki jako raport","Daj mi raport z tych pomiarów"})
    if(!"report".equals(GoalReport068.request(q)))throw new AssertionError(q);
  for(String q:new String[]{"Zrób z tego raport i wyślij na GitHub","Zapisz raport w projekcie","Przygotuj raport w PDF"})
    if(!"hold".equals(GoalReport068.request(q)))throw new AssertionError(q);
  if(!"&lt;script&gt;&amp;&#x27;&quot;".equals(GoalReport068.escape("<script>&'\"")))throw new AssertionError();
  System.out.println("PASS JVM report request scope and HTML escape");
 }
}
