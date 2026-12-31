package pl.localagent.ai;
import java.util.*;
public class CopyTests067Parity{
 static void check(boolean yes){if(!yes)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  check(Arrays.equals(CopyTests067.request("Skopiuj sprawdzone testy z cost.py do total.py"),new String[]{"cost.py","total.py"}));
  String src="def fee(x,y):\n    return x * y + 7\n",dst="def total(a,b):\n    return a * b + 7\n";
  RepairTransfer067.Parts a=RepairTransfer067.simple("cost.py",src),b=RepairTransfer067.simple("total.py",dst);
  check(RepairTransfer067.same(a,b));check(!RepairTransfer067.same(a,RepairTransfer067.simple("total.py",dst.replace("a * b","a + b"))));
  check(ExampleRepair059.diverse(new double[][]{{2,3,13},{4,5,27},{0,4,7}}));
  check(!ExampleRepair059.diverse(new double[][]{{2,3,13},{2,3,13},{2,3,13}}));
  System.out.println("PASS JVM actual equivalent formula + diverse tests preflight");
 }
}
