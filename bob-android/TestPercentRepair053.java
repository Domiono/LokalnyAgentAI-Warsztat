package pl.localagent.ai;
final class TestPercentRepair053{
 public static void main(String[] args)throws Exception{
  String p="def discounted_price(price, discount):\n    return price * (1 - discount)\n";
  BoundedRepair052.Request r=BoundedRepair052.request("Popraw rabat w pliku price.py żeby 20 oznaczało 20%");
  if(r==null||!"percent".equals(r.kind))throw new AssertionError();String expected=p.replace("1 - discount","1.0 - discount / 100.0");
  if(!BoundedRepair052.prepare(r,p).text.equals(expected))throw new AssertionError();
  for(String bad:new String[]{expected,p.replace("):",") -> int:"),p.replace("discounted_price","total")}){
   boolean denied=false;try{BoundedRepair052.prepare(r,bad);}catch(java.io.IOException e){denied=true;}if(!denied)throw new AssertionError(bad);}
  String gd="extends RefCounted\nfunc discounted_price(price: float, discount: float) -> float:\n\treturn price * (1 - discount)\n";
  BoundedRepair052.Request g=BoundedRepair052.request("Popraw rabat w pliku discount.gd zeby 20 oznaczalo 20%");
  if(!BoundedRepair052.prepare(g,gd).text.equals(gd.replace("1 - discount","1.0 - discount / 100.0")))throw new AssertionError();
  System.out.println("PASS named Python/GDScript percentage conversion, return type and unknown/old patch held");
 }
}
