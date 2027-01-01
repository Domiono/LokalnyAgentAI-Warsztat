package pl.localagent.ai;
/** QA JVM exact inherited lower cutoff; proves new provider reaches no lower entry in local-only. */
final class ProviderLowerCutProbe071 {
 interface Op{void run()throws Exception;}static void hold(Op f)throws Exception{try{f.run();throw new AssertionError("Expected HOLD");}catch(Exception expected){}}
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String q="Publiczny artykul testowy";android.util.Log.records.clear();try(TurnCeiling071.Scope local=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){hold(()->PublicSearch.general(q));hold(()->PublicSearch.search(q));hold(()->PublicSearch.specialized("wiki",q));hold(()->PublicSearchTransport071.fetch("general",q));hold(()->PublicSearchTransport071.fetch("github",q));}check(android.util.Log.records.isEmpty());
  hold(()->PublicSearch.general(q));check(android.util.Log.records.size()==1&&android.util.Log.records.get(0).equals("BobCeiling071 QA_PUBLIC_ENTER"));android.util.Log.records.clear();hold(()->PublicSearch.search(q));check(android.util.Log.records.size()==2&&android.util.Log.records.stream().allMatch(s->s.equals("BobCeiling071 QA_PUBLIC_ENTER")));android.util.Log.records.clear();hold(()->PublicSearchTransport071.fetch("github",q));check(android.util.Log.records.size()==1&&android.util.Log.records.get(0).equals("BobCeiling071 QA_PUBLIC_ENTER"));System.out.println("PASS inherited lower public cut covers new exact provider, local-only zero lower entries, standard explicit requests reach expected cut only.");
 }
}
