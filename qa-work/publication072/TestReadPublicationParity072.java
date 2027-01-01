package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import java.util.concurrent.*;
import org.json.*;import android.content.SharedPreferences;
import static pl.localagent.ai.Portable070.*;
/** Exact same signed active/checkpoint/history, original vs split publication. */
public class TestReadPublicationParity072{
 public static void main(String[] args)throws Exception{
  TestReadPublication072.Fixture f=new TestReadPublication072.Fixture(Paths.get(args[0]));
  Map<String,Object> original=new HashMap<>(f.data),split=new HashMap<>(f.data);
  SharedPreferences oldPrefs=TestFreshCriteria070.prefs(original),newPrefs=TestFreshCriteria070.prefs(split);
  AndroidReadState070 oldState=new AndroidReadState070(oldPrefs,f.scopeAuth,f.runAuth),newState=new AndroidReadState070(newPrefs,f.scopeAuth,f.runAuth);
  JSONArray h=new JSONArray(f.history.toString()),old=oldState.publish(h,f.host,f.scope,f.done);
  ExecutorService worker=Executors.newSingleThreadExecutor();
  try{
   AndroidReadState070.Publication p=worker.submit(()->newState.preparePublication(h,f.host,f.scope,f.done)).get(10,TimeUnit.SECONDS);
   JSONArray next=newState.commitPublication(h,p);
   TestReadPublication072.need(old.toString().equals(next.toString()),"exact original/new authenticated publication differs");
   TestReadPublication072.need(original.equals(split)&&original.get("chat_history").equals(next.toString()),"exact preference parity");
   TestReadPublication072.need(next.getJSONObject(1).getJSONObject("anchor").getString("receipt_sha").equals(digest(f.done))&&f.source.reads.get()==9,"receipt hash or reread");
   // Exact previously published history must not append a second result.
   AndroidReadState070.Publication again=worker.submit(()->newState.preparePublication(next,f.host,f.scope,f.done)).get(10,TimeUnit.SECONDS);
   TestReadPublication072.need(newState.commitPublication(next,again).toString().equals(old.toString())&&f.source.reads.get()==9,"duplicate publication");
   // Foreign/tampered signed snapshot is rejected before new publication.
   Map<String,Object> corrupt=new HashMap<>(f.data);corrupt.put(NativeReadPilot070.CHECKPOINT,"tampered");
   AndroidReadState070 bad=new AndroidReadState070(TestFreshCriteria070.prefs(corrupt),f.scopeAuth,f.runAuth);
   TestReadPublication072.held(()->bad.preparePublication(h,f.host,f.scope,f.done));
   TestReadPublication072.need(corrupt.get("chat_history").equals(h.toString()),"tamper published");
   System.out.println("PASS original vs split exact signed scope/checkpoint/history, identical published bytes/anchor/receipt and full preference map; no replay, 9 exact source reads, tampered proof held");
  }finally{worker.shutdownNow();TestReadPublication072.need(worker.awaitTermination(5,TimeUnit.SECONDS),"worker not reaped");}
 }
}
