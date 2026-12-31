package pl.localagent.ai;
/** Standalone runtime proof for Java auto-scope gates, not SAF/Android UI. */
public final class TestGoalAutoScope068{
 public static void main(String[] args){
  String[] goals={"Sprawdź, czy w wybranym projekcie pliki CSV i JSON są poprawne","Jakie wymiary mają pliki PNG z tego folderu?","Jakie są sumy kontrolne CSV i JSON w tym projekcie?"};
  for(String q:goals){GoalFlow068.Goal g=GoalFlow068.interpret(q);if(!GoalFlow068.autoScope(q,g))throw new AssertionError("Scoped goal rejected: "+q);}
  for(String q:new String[]{"Sprawdź dwa pliki CSV w tym projekcie","Sprawdź pliki CSV i JSON w moim projekcie","Czy w przyszłości sprawdzisz pliki CSV i JSON w tym projekcie?","Sprawdź pliki CSV i JSON w tym projekcie w podfolderze","Czy format JSON i CSV jest poprawny w tym projekcie?","Sprawdź, czy program obsługuje format JSON i CSV w tym projekcie","Czy warto używać plików PNG w tym projekcie i jakie rozdzielczości wyglądają naturalnie?","Czy mogę sprawdzić pliki CSV i JSON w wybranym projekcie?"})if(GoalFlow068.autoScope(q,GoalFlow068.interpret(q)))throw new AssertionError("Invented scope: "+q);
  GoalFlow068.Goal goal=GoalFlow068.interpret(goals[0]);
  if(!GoalFlow068.autoTargetsValid(java.util.Arrays.asList("folder/Real.csv","Config.json"),goal))throw new AssertionError("Unique types held");
  for(java.util.List<String> bad:java.util.Arrays.asList(java.util.Arrays.asList("Real.csv","Other.csv"),java.util.Arrays.asList("Real.csv","kody_dostepowe.json"),java.util.Arrays.asList("../Real.csv","Config.json"),java.util.Arrays.asList("Real.csv","Config.png")))if(GoalFlow068.autoTargetsValid(bad,goal))throw new AssertionError("Invalid target list accepted: "+bad);
  for(String p:new String[]{"newline\nname.csv","quoted'file.csv","markup<name>.csv","folder /Real.csv"})if(GoalFlow068.autoLexical(p))throw new AssertionError("unsafe metadata name: "+p);
  if(!GoalFlow068.autoLexical("folder/Żółć test.csv"))throw new AssertionError("safe Polish name held");
  System.out.println("PASS actual JVM explicit auto-scope and type/private target validation, not native SAF proof");
 }
}
