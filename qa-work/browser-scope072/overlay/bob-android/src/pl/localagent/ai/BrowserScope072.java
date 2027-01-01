package pl.localagent.ai;
import java.io.IOException;
/** Explicit browsing UI ceiling choice. Never initiates a read or closes a valid owner. */
final class BrowserScope072 {
 static TurnCeiling071.Mode opposite(TurnCeiling071.Mode mode){if(mode==null)throw new IllegalArgumentException();return mode==TurnCeiling071.Mode.LOCAL_ONLY?TurnCeiling071.Mode.STANDARD:TurnCeiling071.Mode.LOCAL_ONLY;}
 static String label(TurnCeiling071.Mode mode){return mode==TurnCeiling071.Mode.LOCAL_ONLY?"WWW: lokalnie (bez nowych połączeń)":"WWW: standardowo";}
 static TurnCeiling071.Mode select(TurnCeiling071.Mode current,TurnCeiling071.Mode expected,TurnCeiling071.Mode selected,boolean ready,NativeBrowserReview070 review)throws Exception{
  if(!ready||current==null||expected!=current||selected!=opposite(current))throw new IOException("Nie potwierdzono zmiany zakresu.");
  if(selected==TurnCeiling071.Mode.STANDARD)TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
  if(review!=null)review.scopeChanged072();
  return selected;
 }
}
