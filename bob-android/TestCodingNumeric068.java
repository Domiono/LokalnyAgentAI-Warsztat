package pl.localagent.ai;
import java.util.*;
public class TestCodingNumeric068{
 public static void main(String[] args)throws Exception{
  String source="def total(price, discount):\n    return price + discount\n";
  double[][] data={{100,20,80},{50,5,45},{7,2,5},{10,0,10}};
  FunctionProbe059.Function existing=new FunctionProbe059.Function(source,false);
  int unknown=0;for(double[] row:data)try{existing.call(Arrays.copyOf(row,row.length-1));}catch(java.io.IOException e){unknown++;}
  if(unknown!=4)throw new AssertionError("Prior bug not reproduced");
  CodingWorkflow068.Bundle b=CodingWorkflow068.numericBundle("checkout.py",source,Arrays.asList(data),"test_checkout.py","project",null);
  if(!b.baseline.equals(Arrays.asList("fail","fail","fail","pass")))throw new AssertionError(b.baseline.toString());
  List<String> after=b.evaluate.run(source.replace("price + discount","price - discount"));
  if(!after.equals(Arrays.asList("pass","pass","pass","pass")))throw new AssertionError(after.toString());
  System.out.println("PASS JVM actual legacy 0/4 with four unknown; corrected 1/4 → 4/4 with unchanged expected cell, existing FunctionProbe evaluator.");
 }
}
