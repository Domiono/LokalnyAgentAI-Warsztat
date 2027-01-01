package pl.localagent.ai;
import android.content.Context;
import java.io.*;import java.util.*;import org.json.*;
/** Optional host-only candidate lifecycle. No model API, writer or automatic build. */
final class ProgramPilot070{
 interface Cancel{boolean stopped();}
 interface Progress{void event(String id,String tool,String status)throws Exception;}
 static final class Scope{
  final String project,request;final long turn,epoch;
  Scope(String p,long t,long e,String r){if(!GoalContract068.hex(p)||!GoalContract068.hex(r)||t<1||e<0)throw new IllegalArgumentException();project=p;turn=t;epoch=e;request=r;}
  boolean same(Scope o){return o!=null&&project.equals(o.project)&&request.equals(o.request)&&turn==o.turn&&epoch==o.epoch;}
 }
 static final class Advisory{
  final String token,graphSha;private Advisory(String t,String g){token=t;graphSha=g;}
 }
 static final class Review{
  final String token,sourceSha,graphSha;final byte[] source;
  private Review(String t,String s,String g,byte[] raw){token=t;sourceSha=s;graphSha=g;source=raw.clone();}
 }
 static final class Kept{
  final byte[] source;final JSONObject anchor;private Kept(byte[] raw,JSONObject a){source=raw.clone();anchor=a;}
 }
 private final boolean enabled;
 private Scope scope;private JSONObject graph;private String advisory,review;private byte[] source;private long issued;
 ProgramPilot070(){this(false);}
 ProgramPilot070(boolean active){enabled=active;}
 private static void need(boolean b)throws IOException{if(!b)throw new IOException(FlowProgram070.BAD);}
 private void require(boolean explicit)throws Exception{need(enabled&&explicit);}
 private static String token(){return UUID.randomUUID().toString()+UUID.randomUUID().toString();}
 synchronized void cancel(){scope=null;graph=null;advisory=null;review=null;source=null;issued=0;}
 synchronized void beforeLegacyTurn(){cancel();}
 private void check(Scope current,long now)throws Exception{need(scope!=null&&scope.same(current)&&now>=issued&&now-issued<=30000);}
 synchronized Advisory prepare(Scope current,JSONObject proposal,boolean explicit,long now)throws Exception{
  require(explicit);need(current!=null&&now>=0);JSONObject checked=new JSONObject(GoalContract068.canonical(proposal));ProgramBackend071.compile(checked);String digest=GoalContract068.digest(checked);
  cancel();graph=checked;scope=current;issued=now;advisory=token();
  return new Advisory(advisory,digest);
 }
 private boolean ownsAdvisory(String token){return advisory!=null&&advisory.equals(token)&&review==null&&source==null;}
 private boolean ownsReview(String token){return review!=null&&review.equals(token)&&source!=null&&advisory==null;}
 synchronized Review select(byte[] template,Scope current,String token,JSONObject expected,boolean explicit,long now,Cancel stopped,Progress progress)throws Exception{
  require(explicit);need(ownsAdvisory(token));
  try{
   check(current,now);need(advisory!=null&&advisory.equals(token)&&review==null&&source==null&&!stopped.stopped()&&GoalContract068.canonical(graph).equals(GoalContract068.canonical(expected)));
   progress.event("create","program_source070","started");need(ownsAdvisory(token)&&!stopped.stopped());byte[] raw=ProgramBackend071.source(template,graph);need(ownsAdvisory(token)&&!stopped.stopped());check(current,now);progress.event("create","program_source070","verified");
   progress.event("verify","program_verify070","started");need(ownsAdvisory(token)&&!stopped.stopped()&&ProgramBackend071.verify(template,raw));check(current,now);progress.event("verify","program_verify070","verified");
   progress.event("review","program_review070","awaiting_approval");need(ownsAdvisory(token)&&!stopped.stopped());check(current,now);
   advisory=null;source=raw.clone();review=token();issued=now;
   return new Review(review,ArtifactPhoto.sha(raw),GoalContract068.digest(graph),raw);
  }catch(Exception e){if(ownsAdvisory(token))cancel();throw e;}
 }
 synchronized Review select(Context ctx,Scope current,String token,JSONObject expected,boolean explicit,long now,Cancel stopped,Progress progress)throws Exception{require(explicit);need(ownsAdvisory(token));return select(ProgramBackend071.read(ctx,graph),current,token,expected,explicit,now,stopped,progress);}
 synchronized Kept keep(byte[] template,Scope current,String token,String sourceSha,boolean explicit,long now)throws Exception{
  require(explicit);need(ownsReview(token));
  try{check(current,now);need(ArtifactPhoto.sha(source).equals(sourceSha)&&ProgramBackend071.verify(template,source));return new Kept(source,ProgramBackend071.anchor(template,source));}finally{if(ownsReview(token))cancel();}
 }
 synchronized Kept keep(Context ctx,Scope current,String token,String sourceSha,boolean explicit,long now)throws Exception{require(explicit);need(ownsReview(token));return keep(ProgramBackend071.read(ctx,graph),current,token,sourceSha,explicit,now);}
}
