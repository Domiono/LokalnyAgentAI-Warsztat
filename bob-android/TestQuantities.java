package pl.localagent.ai;
import java.util.*;
final class TestQuantities {
 static final List<GroundedEvidence.Source> S=Collections.singletonList(new GroundedEvidence.Source("https://example.org",Arrays.asList("Doba — 47 zł","Kaucja zwrotna — 180 zł","Jedna porcja proszku — 13 zł","Nie oferujemy dowozu")));
 static void check(String question,Integer total,String prior){String r=GroundedMath.rental(S,question,prior);if(total==null?r!=null:r==null||!r.contains("Łącznie przy odbiorze: "+total+" zł"))throw new AssertionError(question+" "+r);}
 public static void main(String[] args) {
  String q="Ile zapłacę za dwie doby z jedną porcją proszku i kaucją?";
  check(q,287,"");check("Ile zapłacę za 2 doby z jedną porcją proszku i kaucją?",287,"");check("Ile za dobę z jedną porcją proszku i kaucją?",240,"");check("a bez proszku?",274,q);
  check("Ile za trzy doby z dwiema porcjami proszku i kaucją?",347,"");check("Ile za doby z jedną porcją proszku i kaucją?",null,"");check("Ile za 2 lub 3 doby z jedną porcją proszku i kaucją?",null,"");check("Ile za 1,5 doby z jedną porcją proszku i kaucją?",null,"");check("Ile za 0 dób z jedną porcją proszku i kaucją?",null,"");check("Ile za 60 dni z jedną porcją proszku i kaucją?",null,"");check("a bez proszku przez 2 dni?",null,q);check("Ile za -2 doby z jedną porcją proszku i kaucją?",null,"");check("Ile za 2 doby z jedną porcją proszku dziennie i kaucją?",null,"");
  List<GroundedEvidence.Source> g=Collections.singletonList(new GroundedEvidence.Source("https://example.org",Arrays.asList("In scenes that are bottlenecked by the GPU (rather than by the CPU), decreasing the resolution scale can improve performance significantly.")));
  String r=GroundedMath.resolution(g,"Czy 75% czy 60% skali rozdzielczości 1920x1080 usunie FPS?");
  if(r==null||!r.contains("1440×810")||!r.contains("1152×648")||!r.contains("64%")||!r.contains("43,75%"))throw new AssertionError(r);
  if(GroundedMath.resolution(g,"Czy 75% z 1920x1080 czy 2560x1440 poprawi FPS?")!=null)throw new AssertionError("ambiguous dimensions");
  System.out.println("PASS: 13 explicit/ambiguous quantity cases, scale comparison, ambiguous dimensions");
 }
}
