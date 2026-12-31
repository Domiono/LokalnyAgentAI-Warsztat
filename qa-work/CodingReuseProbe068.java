package pl.localagent.ai;
import java.util.*;
/** Actual JVM core proof; no project execution or Android JSON required. */
public class CodingReuseProbe068{
 public static void main(String[] args)throws Exception{
  String target="def reservation_cost(days, rate):\n    return days + rate\n";
  String helper="def booking_cost(days, rate):\n    return days * rate\n";
  Map<String,String> sources=new TreeMap<>();sources.put("booking.py",target);sources.put("booking_rules.py",helper);sources.put("receipt.py","from booking import reservation_cost\ndef receipt_total(days, rate):\n    return reservation_cost(days, rate)\n");
  List<double[]> rows=Arrays.asList(new double[]{2,20,40},new double[]{5,10,50},new double[]{3,7,21},new double[]{2,2,4});
  CodingWorkflow068.Bundle b=CodingWorkflow068.numericBundle("booking.py",target,rows,"test_booking.py","project",null);
  if(!b.baseline.equals(Arrays.asList("fail","fail","fail","pass")))throw new AssertionError(b.baseline.toString());
  List<CodingReuse068.Candidate> found=CodingReuse068.find("booking.py",target,sources.keySet(),sources,"Cena rezerwacji jest nieprawidłowa, popraw to",Collections.singletonList(b));
  if(found.size()!=1||!found.get(0).path.equals("booking_rules.py"))throw new AssertionError("Expected unique helper");
  String exp="from booking_rules import booking_cost as bob_local_rule\ndef reservation_cost(days, rate):\n    return bob_local_rule(days, rate)\n";
  if(!found.get(0).next.equals(exp))throw new AssertionError(found.get(0).next);
  HelperComposition066.Composition comp=HelperComposition066.compose("booking.py",sources.keySet(),sources,Collections.singletonMap("booking.py",exp));
  if(!b.evaluate.run(comp.source).equals(Arrays.asList("pass","pass","pass","pass")))throw new AssertionError("Expected 4/4");
  if(!CodingReuse068.related("booking.py",sources.keySet(),sources).contains("receipt.py:1 (jawny import)"))throw new AssertionError("Missing linked path");
  sources.put("another_booking.py",helper.replace("booking_cost","reservation_rule"));
  if(CodingReuse068.find("booking.py",target,sources.keySet(),sources,"Cena rezerwacji jest nieprawidłowa, popraw to",Collections.singletonList(b)).size()!=2)throw new AssertionError("Ambiguity must remain");
  System.out.println("PASS JVM actual 1/4 -> 4/4 existing helper delegation, preserved signature, linked caller and ambiguous candidates.");
 }
}
