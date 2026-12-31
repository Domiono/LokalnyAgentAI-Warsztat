package pl.localagent.ai;
final class TestResearchPreviewTrace {
 public static void main(String[] args){
  ResearchPreviewTrace t=new ResearchPreviewTrace();t.add("A");t.pause();t.add("B");if(!t.current().equals("A")||!t.hasNext())throw new AssertionError();
  t.next();if(!t.current().equals("B")||!t.paused())throw new AssertionError();
  t.add("C");if(!t.current().equals("B"))throw new AssertionError();
  t.resume();if(!t.current().equals("C")||t.paused())throw new AssertionError();
  t.previous();if(!t.current().equals("B")||!t.paused())throw new AssertionError();
  t.add("https://example.com/d","D");if(t.count()!=4||!t.current().equals("B")||t.index()!=1||!t.currentUrl().isEmpty())throw new AssertionError();
  for(int i=0;i<12;i++)t.add("https://example.com/"+i,"E"+i);if(t.count()!=16||!t.current().equals("B"))throw new AssertionError();
  t.add("https://example.com/last","Last");if(t.count()!=16||!t.current().equals("B")||t.index()!=0)throw new AssertionError();
  t.resume();if(!t.currentUrl().equals("https://example.com/last"))throw new AssertionError();
  t.reset();if(t.count()!=0||t.paused()||!t.current().isEmpty())throw new AssertionError();
  System.out.println("PASS: bounded current-work preview history, pause, navigation, resume, eviction and reset");
 }
}
