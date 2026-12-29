package pl.localagent.ai;
final class TestResearchPreviewTrace {
 public static void main(String[] args){
  ResearchPreviewTrace t=new ResearchPreviewTrace();t.add("A");t.pause();t.add("B");if(!t.current().equals("A")||!t.hasNext())throw new AssertionError();
  t.next();if(!t.current().equals("B")||!t.paused())throw new AssertionError();
  t.add("C");if(!t.current().equals("B"))throw new AssertionError();
  t.resume();if(!t.current().equals("C")||t.paused())throw new AssertionError();
  t.previous();if(!t.current().equals("B")||!t.paused())throw new AssertionError();
  t.add("D");if(t.count()!=3||!t.current().equals("B")||t.index()!=0)throw new AssertionError();
  t.reset();if(t.count()!=0||t.paused()||!t.current().isEmpty())throw new AssertionError();
  System.out.println("PASS: bounded current-work preview history, pause, navigation, resume, eviction and reset");
 }
}
