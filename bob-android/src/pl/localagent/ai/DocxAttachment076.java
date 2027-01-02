package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.concurrent.atomic.*;
import java.util.concurrent.Executor;
import java.util.function.*;
import org.json.*;

/** Volatile reviewed single selected document. Host lifecycle owns immutable scope
 * and picker callback. No model, persistent storage, file path or UI dependency. */
final class DocxAttachment076 {
 static final int CAP=4*1024*1024;
 static final String HOLD="Nie potwierdziłem tej sesji lub wybranego DOCX. Wybierz dokument ponownie.";
 static void need(boolean b)throws IOException{if(!b)throw new IOException(HOLD);}
 static boolean hex(String s){return s!=null&&s.matches("[0-9a-f]{64}");}
 static String random(){return UUID.randomUUID().toString().replace("-","")+UUID.randomUUID().toString().replace("-","");}
 static boolean token(String a,String b){return a!=null&&b!=null&&MessageDigest.isEqual(a.getBytes(StandardCharsets.US_ASCII),b.getBytes(StandardCharsets.US_ASCII));}
 static boolean name(String s){
  if(s==null||s.length()<6||s.length()>200||!s.equals(s.trim())||!s.toLowerCase(Locale.ROOT).endsWith(".docx")||s.startsWith(".")||s.contains("/")||s.contains("\\")||s.contains(":"))return false;
  String low=s.toLowerCase(Locale.ROOT);if(low.contains("secret")||low.contains("password")||low.contains("credential")||low.contains("private_key")||low.contains("token"))return false;
  for(int i=0;i<s.length();i++){char c=s.charAt(i);if(Character.isISOControl(c)||Character.getType(c)==Character.FORMAT||Character.isSurrogate(c))return false;}return true;
 }
 static boolean question(String s){if(s==null||s.length()<1||s.length()>2000||s.trim().isEmpty())return false;for(int i=0;i<s.length();i++){char c=s.charAt(i);if(Character.isISOControl(c)&&c!='\n'&&c!='\t')return false;if(Character.isHighSurrogate(c)){if(++i>=s.length()||!Character.isLowSurrogate(s.charAt(i)))return false;}else if(Character.isLowSurrogate(c))return false;}return true;}
 static final class Scope {
  final String activity,project,history,peerEpoch;final long generation;final boolean ready;
  Scope(String activity,String project,String history,String peerEpoch,long generation,boolean ready)throws IOException{
   need(hex(activity)&&hex(project)&&hex(history)&&hex(peerEpoch)&&generation>=0);
   this.activity=activity;this.project=project;this.history=history;this.peerEpoch=peerEpoch;this.generation=generation;this.ready=ready;
  }
  String stamp(){return activity+project+history+peerEpoch+":"+generation+":"+ready;}
  boolean same(Scope s){return s!=null&&ready&&s.ready&&stamp().equals(s.stamp());}
 }
 interface Source {
  String identity();String name();long size();
  boolean granted()throws Exception;
  byte[] read(Cancellation stopped)throws Exception;
 }
 interface Cancellation extends BooleanSupplier {AutoCloseable onCancel(Runnable callback)throws Exception;}
 static final class Picker {
  private final DocxAttachment076 owner;final String token;private final Scope scope;private final long until;
  private Picker(DocxAttachment076 o,Scope s,long u){owner=o;scope=s;until=u;token=random();}
 }
 static final class Work {
  private final DocxAttachment076 owner;private final Scope scope;private final Source source;
  private final AtomicBoolean stopped=new AtomicBoolean(),started=new AtomicBoolean();private final AtomicReference<Runnable> hook=new AtomicReference<>();private final long until;
  private Work(DocxAttachment076 o,Scope s,Source x,long u){owner=o;scope=s;source=x;until=u;}
 }
 static final class Proof {
  private final Work work;private final String receipt,seal;
  private Proof(Work w,String r,String h){work=w;receipt=r;seal=h;}
 }
 private final Supplier<Scope> current;private final LongSupplier clock;private final Executor cancelExecutor;
 private Picker picker;private Work running;private Scope scope;private Source source;
 private String token,phase,receipt,seal;private long until;private int questions;
 DocxAttachment076(Supplier<Scope> c,LongSupplier elapsed,Executor cancelExecutor){if(c==null||elapsed==null||cancelExecutor==null)throw new IllegalArgumentException();current=c;clock=elapsed;this.cancelExecutor=cancelExecutor;}
 private boolean current(Scope s){try{return s!=null&&s.same(current.get());}catch(RuntimeException e){return false;}}
 private boolean grant(Source x){try{return x!=null&&x.granted();}catch(Exception e){return false;}}
 private void dispatchCancel(Runnable hook){if(hook!=null)try{cancelExecutor.execute(hook);}catch(RuntimeException ignored){/* stop flag still forbids publication */}}
 private void clear(){if(running!=null){running.stopped.set(true);dispatchCancel(running.hook.getAndSet(null));}running=null;picker=null;scope=null;source=null;token=null;phase=null;receipt=null;seal=null;until=0;questions=0;}
 synchronized void retire(){clear();}
 private String rotate(String p,long ttl){phase=p;token=random();until=clock.getAsLong()+ttl;return token;}
 synchronized Picker beginPicker(boolean explicit)throws IOException{
  Scope s=current.get();need(explicit&&s!=null&&s.ready&&running==null);
  if(scope!=null&&!current(scope))clear();picker=new Picker(this,s,clock.getAsLong()+120000);return picker;
 }
 /** Matching cancelled result only retires that picker; old callback cannot clear newer. */
 synchronized boolean cancelPicker(Picker p){if(p!=null&&p==picker&&p.owner==this){picker=null;return true;}return false;}
 synchronized void checkPicker(Picker p)throws IOException{need(p!=null&&p==picker&&p.owner==this&&clock.getAsLong()<=p.until&&current(p.scope));}
 synchronized JSONObject selected(Picker p,Source x)throws Exception{
  checkPicker(p);
  need(x!=null&&name(x.name())&&x.identity()!=null&&x.identity().length()<=2048&&x.size()>0&&x.size()<=CAP&&x.granted()&&current(p.scope));
  clear();scope=p.scope;source=x;rotate("offered",60000);
  return new JSONObject().put("phase",phase).put("token",token).put("selected_name",source.name()).put("size",source.size()).put("source_kind","saf_snapshot").put("did_read",false).put("persisted",false);
 }
 private void checked(String t,String p)throws Exception{
  need(picker==null&&token(t,token)&&Objects.equals(p,phase));
  if(!current(scope)||clock.getAsLong()>until||!grant(source)){clear();throw new IOException(HOLD);}
 }
 synchronized Work beginRead(String t,boolean explicit)throws Exception{
  need(explicit);checked(t,"offered");token=null;phase="reading";running=new Work(this,scope,source,clock.getAsLong()+60000);return running;
 }
 private boolean stop(Work w){return w==null||w.owner!=this||w.stopped.get()||Thread.currentThread().isInterrupted()||clock.getAsLong()>w.until||!current(w.scope);}
 static String seal(Scope s,Source x,String r)throws Exception{
  ByteArrayOutputStream out=new ByteArrayOutputStream();try(DataOutputStream data=new DataOutputStream(out)){
   for(String v:Arrays.asList(s.stamp(),x.identity(),x.name(),Long.toString(x.size()),r)){byte[] b=v.getBytes(StandardCharsets.UTF_8);data.writeInt(b.length);data.write(b);}
  }return Portable070.digestBytes(out.toByteArray());
 }
 Proof read(Work w)throws Exception{
  need(!stop(w)&&w.started.compareAndSet(false,true)&&w.source.granted());byte[] raw=null;
  try(TurnCeiling071.Scope local=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){
   raw=w.source.read(new Cancellation(){
    public boolean getAsBoolean(){return stop(w);}
    public AutoCloseable onCancel(Runnable callback)throws Exception{
     need(callback!=null&&w.hook.compareAndSet(null,callback));
     if(stop(w)&&w.hook.compareAndSet(callback,null))dispatchCancel(callback);
     return ()->w.hook.compareAndSet(callback,null);
    }
   });need(!stop(w)&&raw!=null&&raw.length==w.source.size()&&raw.length<=CAP&&w.source.granted());
   String sha=Portable070.digestBytes(raw);JSONObject r=LocalDocx076.parse(raw);need(sha.equals(r.getString("source_sha"))&&!stop(w)&&w.source.granted());
   String exact=r.toString();return new Proof(w,exact,seal(w.scope,w.source,exact));
  }finally{if(raw!=null)Arrays.fill(raw,(byte)0);}
 }
 synchronized JSONObject finish(Work w,Proof proof)throws Exception{
  need(running==w&&w!=null&&proof!=null&&proof.work==w&&w.owner==this);
  if(stop(w)||!grant(w.source)||!proof.seal.equals(seal(w.scope,w.source,proof.receipt))){clear();throw new IOException(HOLD);}
  running=null;receipt=proof.receipt;seal=proof.seal;rotate("preview",60000);return view(true);
 }
 synchronized boolean fail(Work w){if(w!=null&&w==running){clear();return true;}return false;}
 private JSONObject view(boolean fresh)throws Exception{
  return new JSONObject().put("phase",phase).put("token",token).put("selected_name",source.name()).put("source_kind","saf_snapshot").put("review_sha",seal).put("receipt",new JSONObject(receipt)).put("did_read",fresh).put("persisted",false).put("notice","Wybrane bajty dokumentu; zachowany odczyt, nie aktualny stan pliku. Wybierz ponownie, aby sprawdzić zmiany.");
 }
 private void receiptExact()throws Exception{if(receipt==null||!seal.equals(seal(scope,source,receipt))){clear();throw new IOException(HOLD);}}
 synchronized JSONObject accept(String t,String expected,boolean explicit)throws Exception{
  need(explicit);checked(t,"preview");need(token(expected,seal));receiptExact();rotate("accepted",300000);return view(false);
 }
 synchronized JSONObject bindQuestion(String t,String q,boolean explicit)throws Exception{
  need(explicit&&question(q));checked(t,"accepted");need(questions<8);receiptExact();questions++;rotate("accepted",300000);
  return view(false).put("question",q).put("question_number",questions).put("semantic_answer",JSONObject.NULL).put("dispatched",false).put("notice","Pytanie dotyczy zachowanych bajtów, nie aktualnej wersji na dysku. Nie potwierdzono odpowiedzi modelu.");
 }
 synchronized boolean discard(String t,boolean explicit)throws Exception{
  need(explicit&&token(t,token));clear();return true;
 }
 synchronized boolean cancelRead(Work w,boolean explicit){if(explicit&&w!=null&&w==running){clear();return true;}return false;}
 synchronized String status(){if(phase!=null&&(!current(scope)||!grant(source)||clock.getAsLong()>until&&running==null))clear();return phase==null?"idle":phase;}
}
