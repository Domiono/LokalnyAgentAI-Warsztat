package pl.localagent.ai;
import java.io.IOException;
final class TestJsonTools052{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String raw="{\"number\":1.2300e+4,\"str\":\"A  B \\\"quoted\\\"\",\"nested\":[{},[],{\"x\":true}],\"unicode\":\"\\u0041\"}";
  String pretty=JsonFormat052.format(raw,false);check(pretty.contains("\n  "));check(JsonFormat052.compact(pretty).equals(raw));check(JsonFormat052.format(pretty,true).equals(raw+"\n"));
  String a="{\"removed\":true,\"nested\":{\"number\":1,\"a/b\":\"VALUE_ONE\"},\"arr\":[1],\"same\":\"VALUE_ONE\"}";
  String b="{\"added\":null,\"nested\":{\"number\":\"VALUE_TWO\",\"a/b\":{\"x\":2}},\"arr\":[{\"new\":2}],\"same\":\"VALUE_TWO\"}";
  String result=JsonShape052.report(a,b);check(result.contains("usunięte ścieżki 1, nowe 2, zmienione typy 2"));check(result.contains("/nested/a~1b — tekst → obiekt"));check(!result.contains("VALUE_ONE")&&!result.contains("VALUE_TWO")&&!result.contains("/arr/new"));
  check(JsonShape052.report("{\"a\":1e3000}","{\"a\":4}").contains("zmienione typy 0"));
  for(String bad:new String[]{"{\"x\":1,\"\\u0078\":2}","[1,]","{\"x\":NaN}"}){boolean held=false;try{JsonFormat052.format(bad,false);}catch(IOException e){held=true;}check(held);}
  check(JsonFormat052.request("Sformatuj plik config.json").path.equals("config.json"));check(JsonShape052.request("Porównaj strukturę plików a.json i b.json")[0].equals("a.json"));
  System.out.println("PASS: exact token formatting, strict duplicate and invalid guards, structural comparison without values.");
 }
}
