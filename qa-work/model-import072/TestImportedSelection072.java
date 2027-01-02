package pl.localagent.ai;
import android.content.SharedPreferences;
import java.io.*;import java.nio.file.*;import java.util.*;import java.lang.reflect.*;
/** Actual adapter + real filesystem + actual no-model HTTP child, JVM preference proxy only. */
public class TestImportedSelection072{
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 interface Work{void run()throws Exception;}
 static void held(Work f)throws Exception{try{f.run();throw new AssertionError("unexpected selection");}catch(IOException expected){}}
 static class Pref{
  final Map<String,Object> data;boolean failAfterMemory;
  final SharedPreferences prefs;
  Pref(Map<String,Object> map){
   data=new HashMap<>(map);
   prefs=(SharedPreferences)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{SharedPreferences.class},(p,m,a)->{
    switch(m.getName()){
     case "getString":case "getBoolean":return data.getOrDefault(a[0],a[1]);
     case "contains":return data.containsKey(a[0]);
     case "edit":
      final SharedPreferences.Editor[] self={null};Map<String,Object> edit=new HashMap<>();
      self[0]=(SharedPreferences.Editor)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{SharedPreferences.Editor.class},(q,n,b)->{
       switch(n.getName()){
        case "putString":case "putBoolean":edit.put((String)b[0],b[1]);return self[0];
        case "commit":data.putAll(edit);return !failAfterMemory;
        default:throw new UnsupportedOperationException(n.getName());
       }});return self[0];
     default:throw new UnsupportedOperationException(m.getName());
    }});
  }
 }
 static Map<String,Object> initial(){return new HashMap<>(Map.of("selected_model","model.gguf","use7b",false));}
 static SafeModelImport072.Candidate stage(TestSafeModelImport072.Fixture f,StartupCancel066 t)throws Exception{return SafeModelImport072.stage(f.root.toFile(),new ByteArrayInputStream(f.data),f.data.length,TestSafeModelImport072.sha(f.data),()->Files.getFileStore(f.root).getUsableSpace(),t,null);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("import-registry-qa");
  try{
   TestSafeModelImport072.Fixture f=new TestSafeModelImport072.Fixture(root.resolve("ready"));
   Pref p=new Pref(initial());ImportedModelSelection072 sel=new ImportedModelSelection072(f.root.toFile(),p.prefs);sel.preflightNoOrphan();
   String before=sel.current();StartupCancel066 t=new StartupCancel066();SafeModelImport072.Candidate first=stage(f,t);
   TestSafeModelImport072.Health h=new TestSafeModelImport072.Health(f,true,false,false);
   try{need(SafeModelImport072.activate(first,before,sel,h,t),"healthy registry CAS");f.oldIntact();need(p.data.get("selected_model").equals(first.file.getName())&&p.data.get(ImportedModelSelection072.KEY).toString().contains(first.pointer()),"registry/pointer");}finally{need(h.stopAndConfirm(),"test child cleanup");}
   Pref restarted=new Pref(p.data);ImportedModelSelection072.Restore r=ImportedModelSelection072.restore(f.root.toFile(),restarted.prefs);
   need(r.recordUsable&&r.selected.equals(first.file)&&r.importedPointer.equals(first.pointer()),"restart exact selected");
   SafeModelImport072.verifyRegistered(f.root.toFile(),r.importedPointer,new StartupCancel066());
   byte[] mutated=f.data.clone();mutated[60]=1;Files.write(first.file.toPath(),mutated);
   held(()->SafeModelImport072.verifyRegistered(f.root.toFile(),r.importedPointer,new StartupCancel066()));Files.write(first.file.toPath(),f.data);
   ImportedModelSelection072 next=new ImportedModelSelection072(f.root.toFile(),restarted.prefs);next.preflightNoOrphan();String prior=next.current();t=new StartupCancel066();SafeModelImport072.Candidate second=stage(f,t);
   h=new TestSafeModelImport072.Health(f,true,false,false);try{need(SafeModelImport072.activate(second,prior,next,h,t),"second healthy import");f.oldIntact();need(first.file.isFile()&&ImportedModelSelection072.registry((String)restarted.data.get(ImportedModelSelection072.KEY)).size()==2,"previous registered import preserved");}finally{need(h.stopAndConfirm(),"second cleanup");}
   need(!next.discardIfUnreferenced(first)&&!next.discardIfUnreferenced(second),"discard registered/selected");
   System.out.println("PASS adapter exact healthy pointer+registry commit, restart exact path/size/SHA, same-size tamper held, old model + prior custom candidate preserved, registered/selected discard refused");
   TestSafeModelImport072.Fixture stale=new TestSafeModelImport072.Fixture(root.resolve("stale"));Pref sp=new Pref(initial());ImportedModelSelection072 ss=new ImportedModelSelection072(stale.root.toFile(),sp.prefs);String priorS=ss.current();
   t=new StartupCancel066();SafeModelImport072.Candidate sc=stage(stale,t);sp.data.put("use7b",true);
   h=new TestSafeModelImport072.Health(stale,true,false,false);final StartupCancel066 st=t;final TestSafeModelImport072.Health sh=h;held(()->SafeModelImport072.activate(sc,priorS,ss,sh,st));need(!sc.file.exists()&&sh.owner==null,"stale held before spawn, unreferenced exact cleanup");stale.oldIntact();
   TestSafeModelImport072.Fixture uncertain=new TestSafeModelImport072.Fixture(root.resolve("uncertain"));Pref up=new Pref(initial());ImportedModelSelection072 us=new ImportedModelSelection072(uncertain.root.toFile(),up.prefs);String priorU=us.current();Map<String,Object> diskOld=new HashMap<>(up.data);
   t=new StartupCancel066();SafeModelImport072.Candidate uc=stage(uncertain,t);up.failAfterMemory=true;
   h=new TestSafeModelImport072.Health(uncertain,true,false,false);final StartupCancel066 ut=t;final TestSafeModelImport072.Health uh=h;
   held(()->SafeModelImport072.activate(uc,priorU,us,uh,ut));need(uc.file.isFile()&&!uh.owner.isAlive(),"possibly selected candidate deleted");uncertain.oldIntact();
   Pref oldRestart=new Pref(diskOld),newRestart=new Pref(up.data);
   ImportedModelSelection072.Restore oldR=ImportedModelSelection072.restore(uncertain.root.toFile(),oldRestart.prefs),newR=ImportedModelSelection072.restore(uncertain.root.toFile(),newRestart.prefs);
   need(oldR.selected.equals(uncertain.old.toFile())&&oldR.recordUsable&&newR.selected.equals(uc.file)&&newR.recordUsable,"old/new atomic restart state");
   ImportedModelSelection072 pending=new ImportedModelSelection072(uncertain.root.toFile(),oldRestart.prefs);held(pending::preflightNoOrphan);
   need(uc.file.isFile(),"orphan cleanup unexpectedly automatic");
   newRestart.data.remove(ImportedModelSelection072.KEY);ImportedModelSelection072.Restore bad=ImportedModelSelection072.restore(uncertain.root.toFile(),newRestart.prefs);
   need(bad.selected.equals(uc.file)&&!bad.recordUsable,"unknown imported pointer silently fell back");
   ImportedModelSelection072 invalid=new ImportedModelSelection072(uncertain.root.toFile(),newRestart.prefs);need(!invalid.discardIfUnreferenced(uc)&&uc.file.isFile(),"raw-selected uncertain deleted");
   System.out.println("PASS exact stale registry/selection CAS refused and unreferenced cleanup; commit false after memory update retained possible selected file; both old/new restart states safe, orphan blocks repeated import, missing registry never silently falls back");
  }finally{try(java.util.stream.Stream<Path> x=Files.walk(root)){for(Path p:x.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
 }
}
