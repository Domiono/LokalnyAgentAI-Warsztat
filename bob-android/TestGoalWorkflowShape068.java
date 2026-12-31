package pl.localagent.ai;
import java.util.*;
public final class TestGoalWorkflowShape068 {
 public static void main(String[] args){
  if(!"Nowe.csv i Inne.json".equals(GoalWorkflowShape068.tail("Sprawdź tak samo Nowe.csv i Inne.json")))throw new AssertionError("natural tail");
  GoalFlow068.Goal g=GoalFlow068.interpret("Zrób tę samą kontrolę dla New.png i B.glb");
  if(g==null||!g.mode.equals("reuse")||!g.targets.equals(Arrays.asList("New.png","B.glb")))throw new AssertionError("exact type role scope");
  if(!GoalWorkflowShape068.types(g.targets).equals(Arrays.asList(".png",".glb")))throw new AssertionError("ordered roles");
  for(String q:new String[]{"Sprawdź tak samo Nowe.csv i Inne.json, a potem wyślij","Sprawdź tak samo kody_dostepowe.csv i Inne.json"}){GoalFlow068.Goal h=GoalFlow068.interpret(q);if(h==null||!h.mode.equals("hold"))throw new AssertionError("unsafe reuse");}
  if(GoalFlow068.interpret("Sprawdź tak samo plik Obraz.png")!=null)throw new AssertionError("single-file legacy overridden");
  GoalFlow068.Goal learned=new GoalFlow068.Goal("dimensions",g.targets,g.formats,"");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(learned,g.targets);
  if(steps==null||steps.size()!=2||!steps.get(0).kind.equals("png")||!steps.get(1).kind.equals("glb"))throw new AssertionError("extra read");
  if(!GoalWorkflowShape068.ACCEPT.contains(GoalWorkflowShape068.norm("Tak, sprawdź"))||GoalWorkflowShape068.ACCEPT.contains(GoalWorkflowShape068.norm("Tak, sprawdź i wyślij")))throw new AssertionError("unsafe confirmation");
  System.out.println("PASS JVM actual Polish shape parser, exact ordered file roles and confirmation guard; native persistence pending");
 }
}
