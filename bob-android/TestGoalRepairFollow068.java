package pl.localagent.ai;
import java.util.*;
public final class TestGoalRepairFollow068 {
 public static void main(String[] args)throws Exception{
  if(!GoalRepairFollow068.request("No to popraw",null).kind.equals("action")||!GoalRepairFollow068.request("Co możesz zrobić z tym błędem?",null).kind.equals("offer")||!GoalRepairFollow068.request("No to popraw i wyślij na GitHub",null).kind.equals("hold"))throw new AssertionError("request");
  for(String q:Arrays.asList("No to popraw, wyślij na GitHub","Popraw to, zapisz","Napraw to; wyślij","Napraw to; potem zapisz","Popraw to i usuń oryginał","No to popraw i skopiuj plik","Popraw to w pliku inny.json"))if(!GoalRepairFollow068.request(q,null).kind.equals("hold"))throw new AssertionError(q);
  if(!GoalRepairFollow068.request("Przygotuj propozycję poprawki bez zapisu",null).kind.equals("action"))throw new AssertionError("neutral safe");
  if(GoalRepairFollow068.request("Popraw zdjęcie kota",null)!=null)throw new AssertionError("unrelated");
  String raw="{\"limit\": 1, \"limit\": 1, \"size\": 8}\r\n";
  String next=GoalRepairFollow068.snapshot(raw,1);
  if(!next.equals("{ \"limit\": 1, \"size\": 8}\r\n"))throw new AssertionError(next);
  boolean held=false;
  try{GoalRepairFollow068.snapshot("{\"limit\":1,\"limit\":2}",1);}catch(IllegalArgumentException e){held=GoalRepairFollow068.DIFFERENT.equals(e.getMessage());}
  if(!held)throw new AssertionError("different values");
  held=false;try{GoalRepairFollow068.snapshot("{\"limit\":1}",1);}catch(IllegalArgumentException e){held=GoalRepairFollow068.STALE.equals(e.getMessage());}
  if(!held)throw new AssertionError("drift");
  System.out.println("PASS JVM natural repair followup, strict duplicate candidate, unequal values and drift held");
 }
}
