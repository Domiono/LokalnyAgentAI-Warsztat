package pl.localagent.ai;
import java.util.*;
public final class TestGoalClarification068{
 public static void main(String[] args) {
  GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź wielkość Miasto.glb i Miasto2.glb");
  if(g==null||!g.mode.equals("clarify"))throw new AssertionError("not ambiguous");
  List<String[]> options=GoalFlow068.metricOptions(g,g.targets);
  if(options.size()!=2||!options.get(0)[0].equals("dimensions")||!options.get(1)[0].equals("metadata"))throw new AssertionError("wrong options");
  if(!"dimensions".equals(GoalFlow068.metricChoice("wybieram 1",g,g.targets))||!"metadata".equals(GoalFlow068.metricChoice("2",g,g.targets))||GoalFlow068.metricChoice("sha-256",g,g.targets)!=null||GoalFlow068.metricChoice("1 i usuń",g,g.targets)!=null)throw new AssertionError("wrong selection");
  String q="Czy suma kontrolna Obraz.png jest zgodna z oczekiwaną?";
  GoalFlow068.Goal pending=GoalFlow068.interpret(q);if(pending==null||!pending.mode.equals("hash_expected"))throw new AssertionError("missing expected");
  String digest="a".repeat(64);GoalFlow068.Goal actual=GoalFlow068.interpret("Porównaj sumę kontrolną Obraz.png z oczekiwaną "+digest);
  if(actual==null||!actual.mode.equals("hash")||!digest.equals(actual.expected)||!digest.equals(GoalFlow068.skeleton(actual,actual.targets).get(0).expected))throw new AssertionError("comparison binding");
  if(GoalFlow068.exactExpected("1234")!=null||!digest.equals(GoalFlow068.exactExpected(digest)))throw new AssertionError("bad expected parser");
  for(String text:new String[]{"Sprawdź sumę kontrolną kody_dostepowe.txt","Czy w przyszłości da się sprawdzić próbki Dzwiek.wav i Obraz.png?","„Sprawdź wielkość Miasto.glb i Miasto2.glb”"}){GoalFlow068.Goal h=GoalFlow068.interpret(text);if(h==null||!h.mode.equals("hold"))throw new AssertionError("unsafe: "+text);}
  if(GoalFlow068.validText("Sprawdź sumę kontrolną kody_dostepowe.txt"))throw new AssertionError("private path not redacted");
  System.out.println("PASS Java actual clarification parser, bounded choices, comparison binding, private/hypothetical/quoted holds (not Android runtime)");
 }
}
