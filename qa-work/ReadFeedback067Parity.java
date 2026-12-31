package pl.localagent.ai;
import java.util.*;
public final class ReadFeedback067Parity{
 public static void main(String[] args)throws Exception{
  if(!"accept".equals(ReadFeedback067.request("Ten zapamiętany odczyt był trafny")))throw new AssertionError("accept");
  if(!"reject".equals(ReadFeedback067.request("Odrzuc te zapamietana propozycje")))throw new AssertionError("reject");
  if(!"clear".equals(ReadFeedback067.request("Usuń wybory zapamiętanych odczytów")))throw new AssertionError("clear");
  if(ReadFeedback067.request("Sprawdź dane")!=null)throw new AssertionError("ordinary chat");
  String a=ReadFeedback067.context(IntentRetrieve066.tokens("Ile obrotów w kwartale?"));
  String b=ReadFeedback067.context(IntentRetrieve066.tokens("Policz obroty za kwartał"));
  String c=ReadFeedback067.context(IntentRetrieve066.tokens("Sprawdź obroty kwartału archiwum"));
  if(!a.equals(b)||a.equals(c)||!ReadFeedback067.sha(a))throw new AssertionError("exact context");
  System.out.println("PASS Java choice command and exact lexical context parity");
 }
}
