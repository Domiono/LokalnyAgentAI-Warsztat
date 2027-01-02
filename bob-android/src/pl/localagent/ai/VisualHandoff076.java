package pl.localagent.ai;
import java.net.URI;
import java.util.UUID;
/** Explicit visual navigation receipt. Only the current successfully served
 * and finished public address can be offered for a separate fresh text read.
 * No visual body, browser credentials, or hidden retry are handed to Bob. */
final class VisualHandoff076 {
 static final String EXTRA="visual_return_076";
 static final class Navigation {
  private long generation;private String fetched,ready;private boolean served;
  synchronized long begin(){generation++;clear();return generation;}
  private void clear(){fetched=null;ready=null;served=false;}
  synchronized boolean fetched(long id,String url){if(id!=generation||url==null)return false;fetched=url;ready=null;served=false;return true;}
  synchronized boolean active(long id,String url){return id==generation&&fetched!=null&&fetched.equals(url);}
  synchronized boolean served(long id,String url){if(!active(id,url))return false;served=true;return true;}
  synchronized boolean displayed(long id,String url){if(!served||!active(id,url))return false;ready=url;return true;}
  synchronized boolean fail(long id){if(id!=generation)return false;clear();return true;}
  synchronized boolean renderFailed(long id,String url){if(!active(id,url))return false;clear();return true;}
  synchronized boolean canView(String current){return current!=null&&current.equals(ready)&&current.equals(fetched)&&served;}
  synchronized boolean canReturn(String current){
   if(!canView(current))return false;
   try{URI u=VisualWebPolicy.validate(current);return u.toString().equals(current)&&u.getRawQuery()==null&&u.getRawFragment()==null&&u.getUserInfo()==null;}catch(Exception e){return false;}
  }
  synchronized void close(){generation++;clear();}
 }
 static final class Ticket {
  private String token,owner;
  synchronized boolean pending(){return token!=null;}
  synchronized String issue(String stamp){if(stamp==null||pending())throw new IllegalStateException("Public visual return unavailable");owner=stamp;token=UUID.randomUUID().toString();return token;}
  synchronized boolean accept(String offered,String stamp,boolean allowed){
   if(token==null||!token.equals(offered))return false;
   boolean okay=allowed&&owner.equals(stamp);cancel();return okay;
  }
  synchronized boolean cancel(String offered){if(token==null||!token.equals(offered))return false;cancel();return true;}
  synchronized void cancel(){token=null;owner=null;}
 }
}
