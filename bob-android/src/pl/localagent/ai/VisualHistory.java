package pl.localagent.ai;
import java.util.ArrayDeque;
/** Bounded navigation history. Fetch failures leave both stacks intact. */
final class VisualHistory {
 enum Mode { NEW, BACK, FORWARD, RELOAD }
 private final ArrayDeque<String> back=new ArrayDeque<>(),forward=new ArrayDeque<>();
 private String current;
 String current(){return current;}
 String back(){return back.peekLast();}
 String forward(){return forward.peekLast();}
 private void push(ArrayDeque<String> q,String value){if(value==null)return;q.addLast(value);while(q.size()>20)q.removeFirst();}
 void commit(String destination,Mode mode){
  if(destination==null)throw new IllegalArgumentException("Missing destination");
  if(mode==Mode.BACK){if(back.isEmpty())return;back.removeLast();push(forward,current);}
  else if(mode==Mode.FORWARD){if(forward.isEmpty())return;forward.removeLast();push(back,current);}
  else if(mode==Mode.NEW&&!destination.equals(current)){push(back,current);forward.clear();}
  current=destination;
 }
}
