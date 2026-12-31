package pl.localagent.ai;
/** Actual JVM follow-up grammar/approval parity, not Android bitmap or SAF. */
public final class TestDerivedFollowParser068{
 public static void main(String[] args){
  for(String q:new String[]{"Teraz zejdź do połowy rozmiaru","Zmniejsz go o połowę","Jeszcze przeskaluj do połowy rozmiaru"}){DerivedFollow068.Follow f=DerivedFollow068.parse(q);if(f==null||!f.half||f.output!=null)throw new AssertionError("relative goal failed "+q);}
  DerivedFollow068.Follow named=DerivedFollow068.parse("Teraz zmniejsz go do 64 px i zapisz jako Mini2.png");if(named==null||named.half||named.size!=64||!"Mini2.png".equals(named.output))throw new AssertionError("explicit case/path");
  for(String q:new String[]{"Teraz zejdź do połowy rozmiaru i wyślij na GitHub","Teraz zmniejsz do 64 px jako grafika.png i zaszyfruj","Teraz zejdź do połowy rozmiaru w bajtach","Teraz zmniejsz do 64 px jako ../mini.png"})if(DerivedFollow068.parse(q)!=null)throw new AssertionError("mixed/unsafe accepted "+q);
  if(!"mini_64px.png".equals(DerivedFollow068.approval("Tak","mini_64px.png"))||!"Inna.png".equals(DerivedFollow068.approval("tak, zapisz jako Inna.png","mini_64px.png"))||DerivedFollow068.approval("tak, wyślij na GitHub","mini_64px.png")!=null)throw new AssertionError("approval scope");
  System.out.println("PASS actual JVM contextual half/absolute resize and explicit confirmation boundaries; not native SAF proof");
 }
}
