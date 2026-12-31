package pl.localagent.ai;
import java.util.*;
public final class PendingContractHarness065 {
 public static void main(String[] args)throws Exception{
  String old="def discount(a,b):\n    return a*(1-b)\n", next="def discount(a,b,c):\n    return a*(1-b)+c\n";
  Map<String,String> callers=new TreeMap<>();callers.put("Main.py","from Price import discount as price\nresult = price(100,20)\n");callers.put("Other.py","import Price as rates\nresult = rates.discount(100, b=20)\n");
  String report=PendingContract065.inspect("Price",old,next,callers,false);
  if(!report.contains("zmienione jawne sygnatury 1; sprawdzone wywołania 2; kandydaci na regresje 2")||!report.contains("Main.py:2")||!report.contains("Other.py:2")||!report.contains("Nie zalecam zapisu"))throw new AssertionError(report);
  report=PendingContract065.inspect("Price",old,"def discount(a,b):\n    return a*(1-b/100)\n",callers,false);
  if(!report.contains("kandydaci na regresje 0"))throw new AssertionError(report);
  callers.clear();callers.put("Main.py","from Price import discount\ndiscount=another\ndiscount(1,2)\n");
  report=PendingContract065.inspect("Price",old,next,callers,false);
  if(!report.contains("kandydaci na regresje 0")||!report.contains("Zakres niepełny"))throw new AssertionError(report);
  System.out.println("PASS JVM actual Java production analyzer: changed signature 2 regressions, no regression for body-only change, shadow held");
 }
}
