package pl.localagent.ai;
import java.util.*;
/** Actual JVM multi-file proof using existing bounded helper composer and evaluator. */
public class ReviewChecksProbe068{
 public static void main(String[] args)throws Exception{
  Map<String,String> sources=new TreeMap<>();sources.put("rates.py","def cost(price, discount):\n    return price - discount\n");sources.put("invoice.py","from rates import cost\ndef invoice_total(price, discount):\n    return cost(price, discount) + 2\n");
  Map<String,String> after=new TreeMap<>(sources);after.put("rates.py",sources.get("rates.py").replace(" - "," + "));
  Set<String> affected=ReviewChecks068.affected(Collections.singleton("rates.py"),ReviewChecks068.edges(sources.keySet(),sources));
  if(!affected.equals(sources.keySet()))throw new AssertionError(affected.toString());
  String old=ReviewChecks068.expanded("invoice.py",sources,sources.keySet()),next=ReviewChecks068.expanded("invoice.py",after,sources.keySet());
  List<double[]> rows=Arrays.asList(new double[]{100,20,82},new double[]{50,5,47},new double[]{7,2,7},new double[]{10,0,12});
  CodingWorkflow068.Bundle b=CodingWorkflow068.numericBundle("invoice.py",old,rows,"test_invoice.py","project",null);
  if(!b.baseline.equals(Arrays.asList("pass","pass","pass","pass")))throw new AssertionError(b.baseline.toString());
  List<String> got=b.evaluate.run(next);if(!got.equals(Arrays.asList("fail","fail","fail","pass")))throw new AssertionError(got.toString());
  String detail=ReviewChecks068.example("invoice.py",old,next,b,0);
  if(!detail.contains("oczekiwano 82, obecnie 82, po zmianie 122"))throw new AssertionError(detail);
  System.out.println("PASS JVM actual dependent invoice 4/4 -> 1/4; concrete expected/current/candidate 82/82/122.");
 }
}
