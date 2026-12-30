package pl.localagent.ai;
import java.io.IOException;
import java.util.regex.*;
/** Exact existing top-level numerical or Boolean scalar edit. */
final class JsonScalar055 {
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)ustaw (?:klucz|parametr) ([A-Za-z][A-Za-z0-9_-]{0,63}) w pliku ([A-Za-z0-9_./-]{1,160}\\.json) na (.+)").matcher(text.trim());
  return m.matches()?new String[]{m.group(1),m.group(2),m.group(3)}:null;
 }
 static int category(String v){
  if(v.equals("true")||v.equals("false"))return 1;
  return v.matches("-?(?:0|[1-9][0-9]*)(?:\\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")?2:0;
 }
 static String repair(String source,String key,String value)throws IOException{
  if(Pattern.compile("(?i)pass|secret|token|key|auth|credential|permission|admin|security|access|login").matcher(key).find())throw new IOException("Klucz chroniony.");
  if(value.length()>64||category(value)==0)throw new IOException("Podaj liczbę lub true/false.");
  JsonFormat052.validate(source);
  StaticCheck051.Json p=new StaticCheck051.Json(source);p.ws();p.require('{');p.ws();
  while(!p.take('}')){
   String k=p.string();p.ws();p.require(':');p.ws();int start=p.i;p.value(1);int end=p.i;
   if(k.equals(key)){
    String old=source.substring(start,end);if(category(old)!=category(value))throw new IOException("Nie zmieniam typu.");
    if(old.equals(value))return source;
    String result=source.substring(0,start)+value+source.substring(end);JsonFormat052.validate(result);return result;
   }
   p.ws();if(p.take('}'))break;p.require(',');p.ws();
  }
  throw new IOException("Brak klucza.");
 }
}
