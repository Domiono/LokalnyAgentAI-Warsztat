package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import android.util.AtomicFile;
import org.json.*;
/** Native app_process synthetic task: actual existing CSV adapter and durable storage. */
public final class TestGoalRunner068{
 static final String TEXT="Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv, następnie w pliku Trzeci.csv";
 static final String PROJECT=String.join("",Collections.nCopies(64,"b"));
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static class Store implements GoalRunner068.Store{
  final AtomicFile file;Store(File f){file=new AtomicFile(f);}
  public String load()throws Exception{if(!file.getBaseFile().isFile())return null;return new String(file.readFully(),StandardCharsets.UTF_8);}
  public void save(String s)throws Exception{FileOutputStream stream=file.startWrite();try{stream.write(s.getBytes(StandardCharsets.UTF_8));file.finishWrite(stream);}catch(Exception e){file.failWrite(stream);throw e;}}
  public void clear(){file.delete();}
 }
 static String read(File f)throws Exception{try(FileInputStream in=new FileInputStream(f);ByteArrayOutputStream buf=new ByteArrayOutputStream()){byte[] raw=new byte[4096];int n;while((n=in.read(raw))!=-1)buf.write(raw,0,n);return new String(buf.toByteArray(),StandardCharsets.UTF_8);}}
 static void write(File f,String text)throws Exception{try(FileOutputStream s=new FileOutputStream(f)){s.write(text.getBytes(StandardCharsets.UTF_8));s.getFD().sync();}}
 static void record(File root,int n){try(FileOutputStream s=new FileOutputStream(new File(root,"dispatch.txt"),true)){s.write((n+"\n").getBytes(StandardCharsets.UTF_8));s.getFD().sync();}catch(Exception e){throw new RuntimeException(e);}}
 static boolean crashAfterRead=false;
 static JSONObject run(File root,Store store,NaturalReadPlan066.Plan plan,boolean resume,GoalRunner068.Cancel cancel,GoalRunner068.Progress progress,long budget,GoalRunner068.Clock clock)throws Exception{
  return GoalReadRunner068.run(TEXT,PROJECT,plan,store,(kind,args)->{check(kind.equals("csv"),"existing CSV only");check(Arrays.asList("Dane.csv","Drugi.csv","Trzeci.csv").contains(args[0]),"approved fixture");String result=CsvStats054.report(read(new File(root,args[0])),args[1]);if(crashAfterRead&&args[0].equals("Drugi.csv")){System.out.println("NATIVE ACTUAL READ COMPLETE BEFORE ABRUPT EXIT");System.out.flush();System.exit(73);}return result;},()->true,resume,cancel,progress,budget,clock);
 }
 static void goalFlowCompletion(File root,String mode)throws Exception{
  final String text="Chcę sprawdzić strukturę obu plików Dane.csv i Drugi.csv.";
  boolean crash=mode.equals("goal-crash-done");Store checkpoint=new Store(new File(root,"goal-checkpoint.json")){
   @Override public void save(String value)throws Exception{super.save(value);if(crash&&"done".equals(new JSONObject(value).optString("phase"))){System.out.println("NATIVE FINAL CHECKPOINT COMMITTED BEFORE UI");System.out.flush();System.exit(74);}}
  };
  Store sc=new Store(new File(root,"goal-scope.json"));GoalFlow068.ScopeStore scope=new GoalFlow068.ScopeStore(){public String load()throws Exception{return sc.load();}public void save(String v)throws Exception{sc.save(v);}public void clear(){sc.clear();}};
  if(crash){write(new File(root,"Dane.csv"),"Nazwa,Cena\na,3\n");write(new File(root,"Drugi.csv"),"Nazwa,Cena\na,5\n");write(new File(root,"goal-history.json"),new JSONArray().put(new JSONObject().put("role","user").put("content",text)).toString());}
  JSONArray history=new JSONArray(read(new File(root,"goal-history.json")));String old=checkpoint.load();
  if(!crash){check(old!=null&&"done".equals(new JSONObject(old).optString("phase")),"final atomic checkpoint");write(new File(root,"Dane.csv"),"changed after prior observation");}
  GoalFlow068.Action action=GoalFlow068.request(history,null,crash?text:"Wznów plan",PROJECT,scope);check(action!=null,"actual goal router");
  GoalFlow068.Host host=new GoalFlow068.Host(PROJECT,path->new GoalFlow068.Resolution(new File(root,path).isFile()?path:null,null),(kind,args)->{check(crash,"completed replay must not read");check(kind.equals("csvstructure"),"existing structure tool");return CsvCheck053.report(read(new File(root,args[0])));},()->true,checkpoint,scope,()->false,(i,n)->check(crash,"completed replay must not dispatch"));
  if(!crash){GoalFlow068.Action status=GoalFlow068.request(history,null,"I jak idzie?",PROJECT,scope);check(status!=null,"recover status route");TextWorkshop065.Result savedStatus=GoalFlow068.run(history,status,host);check(savedStatus.text.contains("Odczytałem zapis postępu")&&savedStatus.text.contains("2/2 kroków"),savedStatus.text);check(old.equals(checkpoint.load()),"status no writes");}
  TextWorkshop065.Result answer=GoalFlow068.run(history,action,host);check(!crash,"expected process exit");check(answer.text.contains("Odzyskałem zapisane wyniki")&&answer.text.contains("Nie powtarzałem żadnego kroku")&&answer.text.contains("2/2 ma odczyt"),answer.text);check(old.equals(checkpoint.load()),"no consumed attempt or checkpoint rewrite");check(read(new File(root,"Dane.csv")).equals("changed after prior observation"),"source unchanged");System.out.println("PASS native goal flow: completed checkpoint recovered after abrupt process exit before UI, historical results without reads/attempts");
 }
 public static void main(String[] args)throws Exception{
  check(args.length==2,"mode+synthetic root");File root=new File(args[1]);check(root.getAbsolutePath().startsWith("/data/local/tmp/bob-goal068-"),"disposable only");root.mkdirs();if(args[0].startsWith("goal-")){goalFlowCompletion(root,args[0]);return;}Store store=new Store(new File(root,"checkpoint.json"));NaturalReadPlan066.Plan plan=NaturalReadPlan066.prepare(NaturalReadPlan066.request(TEXT));check(plan.error==null&&plan.steps.size()==3,"actual parser");
  if(args[0].equals("crash")){
   write(new File(root,"Dane.csv"),"Nazwa,Cena\na,3\n");write(new File(root,"Drugi.csv"),"Nazwa,Cena\na,5\n");write(new File(root,"Trzeci.csv"),"Nazwa,Cena\na,7\n");
   write(new File(root,"history.json"),new JSONArray().put(new JSONObject().put("role","user").put("content",TEXT)).toString());
   crashAfterRead=true;run(root,store,plan,false,()->false,(i,n)->record(root,i),30000,()->System.nanoTime()/1000000);throw new AssertionError("must exit");
  }
  if(args[0].equals("resume")){
   JSONObject old=GoalRunner068.load(store);check("running".equals(old.optString("phase"))&&old.optInt("next")==1&&"s2".equals(old.optString("inflight")),"durable prefix");
   check(TEXT.equals(GoalReadRunner068.recover(new JSONArray(read(new File(root,"history.json"))),PROJECT,store)),"rebuild exact existing goal");
   check(GoalReadRunner068.recover(new JSONArray(read(new File(root,"history.json"))),String.join("",Collections.nCopies(64,"a")),store)==null,"wrong project holds");
   write(new File(root,"Dane.csv"),"Nazwa,Cena\na,999\n");
   JSONObject done=run(root,store,plan,true,()->false,(i,n)->record(root,i),30000,()->System.nanoTime()/1000000);check("done".equals(done.optString("phase"))&&done.optInt("next")==3,"done");
   String result=GoalReadRunner068.render(done);check(result.contains("Suma: 3")&&result.contains("Suma: 5")&&result.contains("Suma: 7")&&!result.contains("999"),"verified historical result not reread");check(read(new File(root,"dispatch.txt")).equals("1\n2\n2\n3\n"),"exact resumed suffix");check(read(new File(root,"Dane.csv")).contains("999"),"source unchanged by runner");
   String completedRaw=store.load();JSONObject replay=GoalReadRunner068.run(TEXT,PROJECT,plan,store,(k,a)->{throw new AssertionError("must not read");},()->true,true,()->false,(i,n)->{throw new AssertionError("must not dispatch");},30000,()->System.nanoTime()/1000000);check(completedRaw.equals(store.load())&&replay.optInt("next")==3,"done replay without attempt or change");
   Store other=new Store(new File(root,"cancel.json"));final int[] seen={0};JSONObject cancelled=run(root,other,plan,false,()->seen[0]>0,(i,n)->seen[0]++,30000,()->System.nanoTime()/1000000);check(cancelled.optInt("next")==0&&"paused".equals(cancelled.optString("phase")),"cancel before dispatch");
   long start=System.nanoTime();for(int i=0;i<20;i++)run(root,store,plan,false,()->false,(a,b)->{},30000,()->System.nanoTime()/1000000);
   double millis=(System.nanoTime()-start)/1e6/20;System.out.println("PASS native existing CSV runner: abrupt exit, exact suffix resume, unchanged files, cancel before tool; 20 actual three-step AtomicFile runs mean "+millis+"ms, checkpoint chars "+store.load().length()+", no model");
   return;
  }throw new AssertionError("mode");
 }
}
