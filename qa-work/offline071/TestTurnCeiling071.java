package pl.localagent.ai;
import java.net.*;
import java.util.concurrent.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import com.sun.net.httpserver.HttpServer;
final class TestTurnCeiling071 {
 static void check(boolean b){if(!b)throw new AssertionError();}
 interface Op{void run()throws Exception;}
 static void deny(Op op)throws Exception{try{op.run();throw new AssertionError("not denied");}catch(TurnCeiling071.Blocked expected){}}
 public static void main(String[] args)throws Exception{
  check(TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ));
  ExecutorService worker=Executors.newSingleThreadExecutor();
  final java.util.concurrent.atomic.AtomicInteger reads=new java.util.concurrent.atomic.AtomicInteger();
  HttpServer server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
  server.createContext("/v1/chat/completions",e->{reads.incrementAndGet();byte[] b="synthetic local response".getBytes(StandardCharsets.UTF_8);e.sendResponseHeaders(200,b.length);e.getResponseBody().write(b);e.close();});
  server.createContext("/health",e->{reads.incrementAndGet();e.getResponseHeaders().set("Location","https://www.iana.org/about");e.sendResponseHeaders(307,-1);e.close();});server.start();
  int port=server.getAddress().getPort();
  try{
   Runnable oldCallback;
   try(TurnCeiling071.Scope s=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){
    deny(()->PublicWeb.checkCooldown("www.iana.org"));
    deny(()->PublicWeb.readPage("https://www.iana.org/about"));
    deny(()->PublicSearch.search("porcelana"));
    deny(()->PublicSearch.specialized("wiki","termika"));
    deny(()->new GitHubControl.Http("github_pat_SYNTHETIC_OFFLINE_TEST").call("GET","/repos/synthetic/project",null));
    deny(()->new GitHubControl.Http("github_pat_SYNTHETIC_OFFLINE_TEST").artifactZip("/repos/synthetic/project/actions/artifacts/123/zip"));
    deny(()->TurnCeiling071.modelConnection("https://www.iana.org/about",false,port));
    deny(()->TurnCeiling071.modelConnection("http://localhost:"+port+"/v1/chat/completions",true,port));
    String base="http://127.0.0.1:"+port;
    HttpURLConnection c=TurnCeiling071.modelConnection(base+"/v1/chat/completions",true,port);
    check(c.getResponseCode()==200&&reads.get()==1);c.disconnect();
    c=TurnCeiling071.modelConnection(base+"/health",true,port);
    check(c.getResponseCode()==307&&reads.get()==2&&!c.getInstanceFollowRedirects());c.disconnect();
    check(TurnCeiling071.localUrl(base+"/tokenize",port)&&TurnCeiling071.localUrl(base+"/apply-template",port));
    check(!TurnCeiling071.localUrl(base+"/tokenize?x=3",port));
    try(TurnCeiling071.Scope nested=TurnCeiling071.enter(TurnCeiling071.Mode.STANDARD)){check(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ));}
    // Real worker handoff, then real bound callback posted from that worker.
    java.util.concurrent.atomic.AtomicReference<Runnable> cb=new java.util.concurrent.atomic.AtomicReference<>();
    worker.submit(TurnCeiling071.bind(()->{
      check(!TurnCeiling071.permits(TurnCeiling071.Effect.REMOTE));
      cb.set(TurnCeiling071.bind(()->check(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ))));
    })).get(5,TimeUnit.SECONDS);
    oldCallback=cb.get();
   }
   check(TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ));
   // An older scoped callback never gains authority when a new message is standard.
   oldCallback.run();check(TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ));
   worker.submit(()->check(TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ))).get(5,TimeUnit.SECONDS);
   // Failed worker still restores scope; no stale denial on fresh explicit turn.
   Runnable bad;try(TurnCeiling071.Scope ignored=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){bad=TurnCeiling071.bind(()->{throw new RuntimeException("synthetic");});}
   try{worker.submit(bad).get(5,TimeUnit.SECONDS);throw new AssertionError();}catch(ExecutionException expected){}
   worker.submit(()->check(TurnCeiling071.current()==TurnCeiling071.Mode.STANDARD)).get(5,TimeUnit.SECONDS);
   System.out.println("PASS JVM actual blocked public/providers/remote, 2 literal loopback HTTP calls, redirect not followed, immutable worker + callback and exception cleanup; no public network");
  }finally{server.stop(0);worker.shutdownNow();}
 }
}
