package pl.localagent.ai;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.util.*;
/** Ephemeral host authority. UI invocation only, no chat/model tool registration or project writer. */
final class GeometryReviewState070 {
 interface Clock{long ms();}
 static final String HOLD="Model niezatwierdzony lub nieaktualny. Niczego nie zapisano.";
 private final boolean enabled;private final byte[] key;private final Clock clock;
 private long epoch;private String scope,offer,review,export,glbSha;private long until;
 private GeometryTypedPlan070 plan;private Work active;private byte[] glb;
 static void need(boolean b)throws IOException{if(!b)throw new IOException(HOLD);}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte q:b)s.append(String.format(Locale.ROOT,"%02x",q&255));return s.toString();}
 static String sha(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
 private String seal(String purpose,String value)throws Exception{Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));return hex(m.doFinal(("BOB-CsgUI070/1\0"+purpose+"\0"+epoch+"\0"+scope+"\0"+until+"\0"+value).getBytes(StandardCharsets.UTF_8)));}
 private boolean current(String s){return enabled&&s!=null&&s.matches("[a-f0-9]{64}")&&s.equals(scope)&&clock.ms()<=until;}
 private boolean same(String a,String b){return a!=null&&b!=null&&MessageDigest.isEqual(a.getBytes(StandardCharsets.US_ASCII),b.getBytes(StandardCharsets.US_ASCII));}
 GeometryReviewState070(boolean enabled,byte[] privateKey,Clock clock)throws Exception{need(privateKey!=null&&privateKey.length==32&&clock!=null);this.enabled=enabled;key=privateKey.clone();this.clock=clock;}
 static final class Draft{final String token,text;Draft(String a,String b){token=a;text=b;}}
 static final class Work{final long epoch;final String token,source,sourceSha;final GeometryReceiptBridge070 bridge;
  Work(long e,String t,GeometryTypedPlan070 p)throws Exception{epoch=e;token=t;source=p.sourceText();sourceSha=sha(p.source());bridge=p.bridge();}
  boolean verify(byte[] receipt)throws Exception{return bridge.verify(receipt);}void cancel(){bridge.cancel();}
 }
 static final class Review{final String token,sha;private final byte[] bytes;Review(String t,String h,byte[] b){token=t;sha=h;bytes=b.clone();}byte[] previewGlb(){return bytes.clone();}}
 private boolean owns(long owner){return owner==epoch;}
 private void cancelOwned(long owner){if(owns(owner))cancel();}
 private long deadline(long owner,long ms)throws Exception{long result=clock.ms()+ms;need(owns(owner));return result;}
 synchronized Draft offer(GeometryTypedPlan070 p,String currentScope,boolean explicit)throws Exception{
  // Reject malformed offers before touching a current valid review.
  need(enabled&&explicit&&p!=null&&currentScope!=null&&currentScope.matches("[a-f0-9]{64}"));
  String digest=sha(p.source())+":"+sha(p.human.getBytes(StandardCharsets.UTF_8));
  long owner=epoch,newUntil=deadline(owner,30000);cancel();scope=currentScope;plan=p;until=newUntil;
  offer=seal("draft",digest);return new Draft(offer,p.human);
 }
 synchronized Work select(String token,String currentScope,boolean explicit,boolean confirmedIdle)throws Exception{
  // Foreign/stale token never owns cleanup.
  need(same(offer,token)&&plan!=null&&active==null);long owner=epoch;
  try{need(current(currentScope)&&owns(owner)&&explicit&&confirmedIdle&&same(offer,token));
   long newUntil=deadline(owner,20000);offer=null;until=newUntil;Work candidate=new Work(owner,seal("compute",sha(plan.source())),plan);need(owns(owner));active=candidate;return active;
  }catch(Exception e){cancelOwned(owner);throw e;}
 }
 synchronized Review finish(Work task,byte[] exactReceipt,String currentScope)throws Exception{
  need(task!=null&&task==active&&task.epoch==epoch);long owner=epoch;
  try{need(current(currentScope)&&owns(owner)&&task==active);
   byte[] b=task.bridge.consume(exactReceipt);need(b.length>=20&&b.length<=6*1024*1024&&owns(owner));long newUntil=deadline(owner,60000);active=null;plan=null;glb=b.clone();glbSha=sha(glb);until=newUntil;review=seal("review",glbSha);return new Review(review,glbSha,glb);
  }catch(Exception e){cancelOwned(owner);throw e;}
 }
 synchronized String beginExport(String token,String selectedSha,String currentScope,boolean explicit)throws Exception{
  need(same(review,token));long owner=epoch;
  try{need(current(currentScope)&&owns(owner)&&explicit&&same(glbSha,selectedSha)&&glb!=null&&same(glbSha,sha(glb))&&export==null);
   long newUntil=deadline(owner,120000);review=null;until=newUntil;export=seal("one-SAF-save",glbSha);return export;
  }catch(Exception e){cancelOwned(owner);throw e;}
 }
 synchronized byte[] consumeExport(String ticket,String currentScope,boolean explicitPickerResult)throws Exception{
  need(same(export,ticket));long owner=epoch;
  try{need(current(currentScope)&&owns(owner)&&explicitPickerResult&&glb!=null&&same(glbSha,sha(glb)));return glb.clone();}
  finally{cancelOwned(owner);}
 }
 synchronized void discard(String token,String currentScope,boolean explicit)throws Exception{
  need(same(offer,token)||same(review,token)||same(export,token)||active!=null&&same(active.token,token));long owner=epoch;
  try{need(current(currentScope)&&owns(owner)&&explicit);}
  finally{cancelOwned(owner);}
 }
 synchronized boolean pending(String currentScope){return current(currentScope)&&(offer!=null||review!=null||export!=null||active!=null);}
 synchronized void cancel(){epoch++;if(active!=null)active.cancel();scope=offer=review=export=glbSha=null;plan=null;active=null;glb=null;until=0;}
}
