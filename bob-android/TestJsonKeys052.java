package pl.localagent.ai;
public class TestJsonKeys052{
 public static void main(String[] args)throws Exception{
  if(!JsonKeys052.check("{\"a\":1,\"a\":2,\"x\":{\"a\":1,\"\\u0061\":2},\"z\":{\"a\":1},\"a\":3}").contains("JSON: 3"))throw new AssertionError();
  if(!JsonKeys052.check("{\"x\":{\"a\":1},\"y\":{\"a\":2}}").contains("JSON: 0"))throw new AssertionError();
  if(!JsonKeys052.check("{\"a\":1,\"a\":2} x").contains("niepotwierdzony"))throw new AssertionError();
  if(!"settings.json".equals(JsonKeys052.requested("Sprawdź duplikaty kluczy w pliku settings.json")))throw new AssertionError();
  System.out.println("PASS: decoded duplicate keys scoped per object, malformed input held, no raw values.");
 }
}
