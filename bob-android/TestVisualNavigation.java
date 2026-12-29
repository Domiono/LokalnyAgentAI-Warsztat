package pl.localagent.ai;
final class TestVisualNavigation {
 static void check(boolean ok,String label){if(!ok)throw new AssertionError(label);}
 public static void main(String[] args)throws Exception{
  VisualHistory h=new VisualHistory();h.commit("A",VisualHistory.Mode.NEW);h.commit("B",VisualHistory.Mode.NEW);
  check("A".equals(h.back())&&h.forward()==null,"initial");
  // Considering a back target but a failed fetch must not alter history.
  check("A".equals(h.back())&&"B".equals(h.current()),"failed fetch unchanged");
  h.commit("A",VisualHistory.Mode.BACK);check("B".equals(h.forward())&&h.back()==null,"back");
  h.commit("B",VisualHistory.Mode.FORWARD);check("A".equals(h.back())&&h.forward()==null,"forward");
  h.commit("B",VisualHistory.Mode.RELOAD);check("A".equals(h.back()),"refresh");
  h.commit("A",VisualHistory.Mode.BACK);h.commit("C",VisualHistory.Mode.NEW);check(h.forward()==null&&"A".equals(h.back()),"branch");
  for(int i=0;i<30;i++)h.commit("x"+i,VisualHistory.Mode.NEW);int n=0;while(h.back()!=null){h.commit(h.back(),VisualHistory.Mode.BACK);n++;}check(n==20,"bounded");
  check("".equals(VisualBrowserCommand.target("otworz przegladarke")),"plain");
  check("".equals(VisualBrowserCommand.target("Otwórz mi własną przeglądarkę Boba.")),"polish");
  check("https://example.org/".equals(VisualBrowserCommand.target("otwórz przeglądarkę example.org")),"with address");
  check("https://www.iana.org/about".equals(VisualBrowserCommand.target("otwórz stronę www.iana.org/about w przeglądarce")),"page");
  check("https://www.iana.org/about".equals(VisualBrowserCommand.target("otworz przegladarke i wejdz na www.iana.org/about")),"staged");
  check(VisualBrowserCommand.target("wyszukaj dokumentację Python w przeglądarce").contains("Python"),"search");
  check(VisualBrowserCommand.target("popraw błąd przeglądarki") == null,"not navigation");
  for(String blocked:new String[]{"otwórz 127.0.0.1 w przeglądarce","otwórz https://user:pass@example.org w przeglądarce","wyszukaj hasło token ghp_secret w przeglądarce"}){
   boolean refused=false;try{VisualBrowserCommand.target(blocked);}catch(Exception e){refused=true;}check(refused,blocked);
  }
  System.out.println("PASS history: back, forward, failed fetch, reload, branch, bound; Polish visual open/search and privacy rejection.");
 }
}
