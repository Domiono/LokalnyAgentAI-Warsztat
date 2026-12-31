package pl.localagent.ai;
public final class RepairTransfer067Parity{
 public static void main(String[] args)throws Exception{
  String a="def fee(x,y):\n    return x + y + 7\n",b="def total(a,b):\n    return a + b + 7\n";
  RepairTransfer067.Parts pa=RepairTransfer067.simple("cost.py",a),pb=RepairTransfer067.simple("total.py",b);
  if(!RepairTransfer067.same(pa,pb))throw new AssertionError("renamed parameters");
  if(RepairTransfer067.same(pa,RepairTransfer067.simple("total.py",b.replace(" + 7"," + 8"))))throw new AssertionError("changed literal");
  if(!RepairTransfer067.change(pb,1,"*").equals(b.replace("a + b","a * b")))throw new AssertionError("one operator only");
  String g="extends RefCounted\nfunc fee(x: int,y: int) -> int:\n    return x + y + 7\n";
  if(RepairTransfer067.same(pa,RepairTransfer067.simple("cost.gd",g)))throw new AssertionError("language boundary");
  String[] q=RepairTransfer067.request("Przenieś sprawdzoną naprawę wzoru z cost.py do total.py");
  if(q==null||!q[0].equals("cost.py")||!q[1].equals("total.py"))throw new AssertionError("command");
  java.util.Set<String> old=new java.util.HashSet<>();old.add(RepairTransfer067.inputKey(new double[]{3,7,28}));
  if(!RepairTransfer067.independentFailure(pb.f,old,new double[][]{{3,7,28},{5,2,17},{1,3,10}}))throw new AssertionError("independent failed destination case");
  if(RepairTransfer067.independentFailure(pb.f,old,new double[][]{{3,7,28},{5,2,14}}))throw new AssertionError("existing or passing case not independent");
  System.out.println("PASS Java exact parameter-renamed shape and one-operator substitution parity");
 }
}
