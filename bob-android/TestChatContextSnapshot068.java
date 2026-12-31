package pl.localagent.ai;
import android.os.Debug;
import org.json.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
public final class TestChatContextSnapshot068{
 static void check(boolean value,String what){if(!value)throw new AssertionError(what);}
 static JSONObject row(String role,String content)throws Exception{return new JSONObject().put("role",role).put("content",content);}
 static JSONArray fixture()throws Exception{
  JSONArray h=new JSONArray();
  String pad=String.join("",Collections.nCopies(14,"syntetyczny opis projektu i pomiary. "));
  for(int i=0;i<17;i++){
   h.put(row("user","Sprawdź dane publiczne projektu testowego "+i));
   JSONArray sources=new JSONArray(),urls=new JSONArray();
   for(int j=0;j<3;j++){
    JSONArray excerpts=new JSONArray();String url="https://example.com/fixture-"+i+"-"+j;urls.put(url);
    for(int k=0;k<32;k++)excerpts.put(("Projekt testowy "+i+" źródło "+j+" fragment "+k+" "+pad).substring(0,350));
    sources.put(new JSONObject().put("kind","web").put("url",url).put("excerpts",excerpts).put("citation_indexes",new JSONArray().put(0).put(1)).put("body_indexes",new JSONArray().put(0).put(1).put(2)).put("read_at_epoch_ms",1700000000000L));
   }
   h.put(row("assistant","Potwierdzone syntetyczne fragmenty.").put("anchor",new JSONObject().put("kind","research").put("sources",urls).put("read_sources",sources).put("research_query","projekt testowy")));
  }
  h.put(row("user","Pokaż testowy materiał"));
  h.put(row("assistant","Wynik materiału").put("image",String.join("",Collections.nCopies(64,"a"))+".png").put("archive",String.join("",Collections.nCopies(64,"b"))+".zip").put("anchor",new JSONObject().put("kind","material").put("size",256)));
  h.put(row("user","Przerwana odpowiedź"));
  h.put(row("assistant","Odpowiedź przerwana.").put("anchor",new JSONObject().put("kind",ModelStop059.KIND)));
  h.put(row("user","Napisz opis: podsumuj temat testowy."));
  return h;
 }
 static String payload(JSONArray history)throws Exception{return ChatProtocol.conversation(ModelStop059.context(history)).toString();}
 static long allocated(){String value=Debug.getRuntimeStat("art.gc.bytes-allocated");if(value==null)throw new AssertionError("Android runtime allocation counter unavailable");return Long.parseLong(value);}
 static String measure(JSONArray h,boolean projected,String expected)throws Exception{
  long startBytes=allocated(),start=System.nanoTime();for(int i=0;i<12;i++){
   JSONArray snapshot=projected?ChatContextSnapshot068.take(h):new JSONArray(h.toString());
   check(payload(snapshot).equals(expected),"model payload exact");
  }
  return (allocated()-startBytes)+","+((System.nanoTime()-start)/1000000.0);
 }
 public static void main(String[] args)throws Exception{
  JSONArray h=fixture();String source=h.toString();String expected=payload(new JSONArray(source));JSONArray small=ChatContextSnapshot068.take(h);
  check(payload(small).equals(expected),"unchanged payload");check(!small.toString().contains("excerpts")&&!small.toString().contains("archive"),"metadata excluded");
  check(!expected.contains("syntetyczny opis projektu")&&!expected.contains("Przerwana odpowiedź"),"private/source/cancel context held");
  check(source.equals(h.toString()),"visible history preserved");
  // Explicit context-reset and malformed/missing anchor parity.
  JSONArray edge=new JSONArray().put(row("user","stare")).put(row("assistant","stare dane").put("context_reset",true)).put(row("user","nowe")).put(row("assistant","wynik").put("anchor","invalid")).put(row("user","pytanie"));
  check(payload(new JSONArray(edge.toString())).equals(payload(ChatContextSnapshot068.take(edge))),"reset and malformed anchor payload parity");
  measure(h,false,expected);measure(h,true,expected); // warm both paths
  String old=measure(h,false,expected),fresh=measure(h,true,expected);
  long a=Long.parseLong(old.split(",")[0]),b=Long.parseLong(fresh.split(",")[0]);
  check(a>2*b,"actual ART allocated bytes not reduced by >2x: "+old+" => "+fresh);
  check(source.equals(h.toString()),"source history unchanged after measurement");
  System.out.println("ART original vs projected allocated bytes,elapsed ms for 12 iterations: "+old+" => "+fresh+"; full UTF8="+source.getBytes(StandardCharsets.UTF_8).length+" projected UTF8="+small.toString().getBytes(StandardCharsets.UTF_8).length);
  System.out.println("PASS native context projection: exact model payload including cancellation/reset, actual ART allocations reduced, original history/media references unchanged.");
 }
}
