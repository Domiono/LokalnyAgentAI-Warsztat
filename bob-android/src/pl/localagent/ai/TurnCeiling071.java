package pl.localagent.ai;
import java.io.IOException;
import java.net.*;
/** Trusted per-message capability reduction. Never authorizes anything.
 * Immutable mode captured at accepted host ingress, explicitly carried by
 * the existing single worker + UI callback. No model or phrase parsing.
 */
final class TurnCeiling071 {
 enum Mode { STANDARD, LOCAL_ONLY }
 enum Effect { PUBLIC_READ, REMOTE, LOCAL_INFERENCE }
 static final String MESSAGE="Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.";
 private static final ThreadLocal<Scope> CURRENT=new ThreadLocal<>();
 static Mode current(){Scope s=CURRENT.get();return s==null?Mode.STANDARD:s.effective;}
 static boolean permits(Effect e){if(e==null)throw new IllegalArgumentException("Nieznany skutek");return current()==Mode.STANDARD||e==Effect.LOCAL_INFERENCE;}
 static final class Blocked extends IOException{Blocked(){super(MESSAGE);}}
 static void require(Effect e)throws Blocked{if(!permits(e))throw new Blocked();}
 static final class Scope implements AutoCloseable {
  private final Scope previous;private final Mode effective;private final Thread owner;private boolean finished;
  Scope(Mode mode){if(mode==null)throw new IllegalArgumentException("Brak zakresu");previous=CURRENT.get();owner=Thread.currentThread();effective=current()==Mode.LOCAL_ONLY||mode==Mode.LOCAL_ONLY?Mode.LOCAL_ONLY:Mode.STANDARD;CURRENT.set(this);}
  public void close(){if(finished||owner!=Thread.currentThread()||CURRENT.get()!=this)throw new IllegalStateException("Zły właściciel zakresu");finished=true;if(previous==null)CURRENT.remove();else CURRENT.set(previous);}
 }
 static Scope enter(Mode mode){return new Scope(mode);}
 static Runnable bind(Runnable run){final Mode captured=current();return ()->{try(Scope ignored=enter(captured)){run.run();}};}
 static boolean localUrl(String value,int port){
  try{URI u=new URI(value);return port>=1&&port<=65535&&"http".equals(u.getScheme())&&"127.0.0.1".equals(u.getHost())&&("127.0.0.1:"+port).equals(u.getRawAuthority())&&port==u.getPort()&&u.getRawQuery()==null&&u.getRawFragment()==null&&java.util.Arrays.asList("/v1/chat/completions","/health","/apply-template","/tokenize").contains(u.getRawPath());}catch(Exception e){return false;}
 }
 static HttpURLConnection modelConnection(String url,boolean local,int port)throws IOException{
  if(current()==Mode.LOCAL_ONLY){
   if(!local||!localUrl(url,port))throw new Blocked();
   require(Effect.LOCAL_INFERENCE);
   HttpURLConnection c=(HttpURLConnection)new URL(url).openConnection(Proxy.NO_PROXY);
   c.setInstanceFollowRedirects(false);return c;
  }
  return (HttpURLConnection)new URL(url).openConnection();
 }
}
