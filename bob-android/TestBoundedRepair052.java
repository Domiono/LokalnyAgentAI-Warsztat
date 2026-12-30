package pl.localagent.ai;
import java.io.IOException;
final class TestBoundedRepair052{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String gd="extends RefCounted\nfunc opacity(v: float) -> float:\n    return v\n";
  String py="def remaining(stock, amount):\n    return stock - amount\n";
  BoundedRepair052.Request a=BoundedRepair052.request("Ogranicz przezroczystosc w pliku alpha.gd do zakresu 0-1"),s=BoundedRepair052.request("Popraw stan magazynu w pliku inventory.py zeby nie spadal ponizej zera");
  check(a!=null&&s!=null);check(BoundedRepair052.prepare(a,gd).text.equals(gd.replace("return v","return clampf(v, 0.0, 1.0)")));check(BoundedRepair052.prepare(s,py).text.equals(py.replace("return stock - amount","return max(0, stock - amount)")));
  boolean held=false;try{BoundedRepair052.prepare(a,gd.replace("return v","return v * 2"));}catch(IOException e){held=true;}check(held);
  System.out.println("PASS: named bounded repair alpha and stock exact patches, unsupported held.");
 }
}
