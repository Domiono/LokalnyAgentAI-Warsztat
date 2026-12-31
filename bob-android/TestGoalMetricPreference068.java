package pl.localagent.ai;
import java.util.*;
public final class TestGoalMetricPreference068 {
 public static void main(String[] args) {
  String[][] valid={{"Nie, chodziło mi o rozmiar pliku, nie wymiary","metadata"},{"Nie chodzi mi o wymiary siatki, tylko o rozmiar pliku na dysku","metadata"},{"Chodziło mi o wymiary lokalnych siatek, a nie metadane pliku","dimensions"},{"Nie, chodziło mi o wielkość na dysku, nie wymiary modelu","metadata"}};
  for(String[] r:valid)if(!r[1].equals(GoalMetricPreference068.contrast(r[0])))throw new AssertionError(r[0]);
  for(String t:new String[]{"Chodzi mi o metadane, a nie wymiary, wyślij je na GitHub","Chodziło mi o usunięcie pliku, a nie metadane","Chodzi mi o wymiary, a nie wymiary siatki","Chodzi mi o to, nie wiem","Chodzi mi o wymiary"})if(GoalMetricPreference068.contrast(t)!=null)throw new AssertionError(t);
  GoalFlow068.Goal goal=GoalFlow068.interpret("Sprawdź wielkość A.glb i B.glb");
  if(!"metadata".equals(GoalFlow068.metricChoice(valid[0][0],goal,goal.targets)))throw new AssertionError("wrong goal choice");
  if(!"dimensions".equals(GoalFlow068.metricChoice("Chodzi mi o wymiary",goal,goal.targets)))throw new AssertionError("ordinary choice regression");
  if(GoalFlow068.metricChoice("Chodzi mi o metadane, a nie wymiary, wyślij je na GitHub",goal,goal.targets)!=null)throw new AssertionError("mixed");
  if(!"glb".equals(GoalMetricPreference068.group(Arrays.asList(".glb")))||GoalMetricPreference068.group(Arrays.asList(".png"))!=null)throw new AssertionError("scope group");
  System.out.println("PASS JVM actual Polish contrast and safe goal choice; persistence requires Android runtime");
 }
}
