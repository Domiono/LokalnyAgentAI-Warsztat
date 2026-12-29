package pl.localagent.ai;
final class TestTextDiff053{
 public static void main(String[] args){
  if(TextDiff053.request("Pokaz roznice tekstowe plikow a.py i b.py")==null)throw new AssertionError("request");
  String r=TextDiff053.report("x=1\napi_key = 'synthetic_a'\ny=2\n","x=1\napi_key = 'synthetic_b'\nnew=3\ny=2\n");
  if(!r.contains("usunięte z A 1; dodane w B 2; wspólne wiersze 2")||!r.contains("+ B:3: new=3")||!r.contains("- A:2: [ukryto")||r.contains("synthetic_"))throw new AssertionError(r);
  StringBuilder huge=new StringBuilder();for(int i=0;i<401;i++)huge.append("x\n");if(!TextDiff053.report(huge.toString(),"").contains("400 wierszy"))throw new AssertionError("limit");
  if(!TextDiff053.report("x\r\n","x\n").contains("usunięte z A 0; dodane w B 0; wspólne wiersze 1"))throw new AssertionError("newline");
  System.out.println("PASS bounded LCS counts, original line numbers, secret scrub, line ending distinction");
 }
}
