package pl.localagent.ai;
import java.io.IOException;
import java.util.concurrent.atomic.AtomicInteger;
/** Process-unique request IDs. Old duplicate SAF result cannot consume a newer picker. */
final class GeometrySafTickets070 {
 static final int LOW=30000,HIGH=39999;
 private static final AtomicInteger NEXT=new AtomicInteger(LOW);
 private int request=-1;private String ticket;
 interface Next{int allocate()throws IOException;}
 private final Next next;
 GeometrySafTickets070(){this(GeometrySafTickets070::processNext);}
 GeometrySafTickets070(Next next){if(next==null)throw new IllegalArgumentException();this.next=next;}
 private static int processNext()throws IOException{int code;do{code=NEXT.get();if(!matches(code))throw new IOException(GeometryReviewState070.HOLD);}while(!NEXT.compareAndSet(code,code+1));return code;}
 static boolean matches(int code){return code>=LOW&&code<=HIGH;}
 synchronized int issue(String exactTicket)throws IOException{
  if(ticket!=null||exactTicket==null||!exactTicket.matches("[a-f0-9]{64}"))throw new IOException(GeometryReviewState070.HOLD);
  int code=next.allocate();if(ticket!=null||!matches(code))throw new IOException(GeometryReviewState070.HOLD);
  request=code;ticket=exactTicket;return request;
 }
 synchronized boolean pending(){return ticket!=null;}
 synchronized String take(int code){if(ticket==null||request!=code)return null;String result=ticket;clear();return result;}
 synchronized void clear(){request=-1;ticket=null;}
}
