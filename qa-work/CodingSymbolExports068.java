package pl.localagent.ai;
import java.util.*;
/** Actual JVM check of bounded lexical export surface; full Android route still native CI. */
public class CodingSymbolExports068{
 public static void main(String[] args){
  if(!CodingSymbol068.exports("def daily_price(days):\n    return days * 37\n").equals(Collections.singleton("daily_price")))throw new AssertionError("plain function");
  if(!CodingSymbol068.exports("").isEmpty())throw new AssertionError("empty package");
  for(String s:Arrays.asList("def __getattr__(name):\n    return name\n","def daily_price(days=7):\n    return days\n","def daily_price(days):\n    return days\nprint('side effect')\n","from another import daily_price\n","@decorate\ndef daily_price(days):\n    return days\n","def daily_price(days):\n    return days\ndef daily_price(days):\n    return days\n","    print(1)\n","def daily_price(days):\n","def class(days):\n    return days\n"))if(CodingSymbol068.exports(s)!=null)throw new AssertionError("unexpected proof");
  System.out.println("PASS JVM actual lexical exports: two valid and nine unsupported/ambiguous surfaces held.");
 }
}
