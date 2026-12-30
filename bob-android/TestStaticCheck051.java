package pl.localagent.ai;
public final class TestStaticCheck051{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  for(String ok:new String[]{"{}","[]","true","null","-0.25E+12","{\"a\":[true,null,\"\\uabcd\",1]}"," \\n[0,1e-2] ".replace("\\n","\n")})new StaticCheck051.Json(ok).parse();
  for(String bad:new String[]{"{\"x\":01}","{\"x\":NaN}","[1,]","{\"x\":1,}","true trailing","'bad'","1e+","0.","{\"x\":\"\\x\"}","\"bad\nline\"","{x:1}",""}){
   try{new StaticCheck051.Json(bad).parse();throw new AssertionError("accepted "+bad);}catch(java.io.IOException expected){}
  }
  check(StaticCheck051.result("bad.json","{").contains("Błąd składni JSON"));
  check(StaticCheck051.result("a.py","def f(").contains("nie mam pełnego parsera Python"));
  check(StaticCheck051.result("a.gd","extends RefCounted\nfunc angle(a: float,b: float) -> float:\n    return (a+b) % 360\n").contains("Rozpoznany błąd składni"));
  check("bad.json".equals(StaticCheck051.requested("Sprawdź składnię pliku bad.json")));
  check(StaticCheck051.requested("napisz poradnik sprawdź składnię pliku bad.json")==null);
  System.out.println("PASS: strict JSON valid/invalid, bounded syntax source guard, read-only explicit intent.");
 }
}
