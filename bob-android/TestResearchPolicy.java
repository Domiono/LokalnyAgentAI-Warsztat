package pl.localagent.ai;
import java.util.*;
final class TestResearchPolicy{
 public static void main(String[] args){
  for(String t:Arrays.asList("Co to jest fotosynteza?","Jak działa silnik elektryczny?","Powiedz mi coś o Godocie","Kiedy wynaleziono telefon?","Ile kosztuje węgiel?"))if(ResearchPolicy.query(t)==null)throw new AssertionError(t);
  for(String t:Arrays.asList("Napisz bajkę","Ile mam pieniędzy?","Jaki jest mój projekt?","Czy możesz korzystać z internetu?","Co to jest rentmor.pl","Napraw kod","Co to jest token?","Jak działa to hasło?","Gdzie jest mój dom?"))if(ResearchPolicy.query(t)!=null)throw new AssertionError(t);
  List<String> r=ResearchPolicy.rank(Arrays.asList("Niepasujący tekst","Fotosynteza zmienia energię światła","Fotosynteza"),"fotosynteza");if(r.size()!=2||r.contains("Niepasujący tekst"))throw new AssertionError(r);
  System.out.println("PASS: public research routing, local/private exclusions, evidence-only relevance");
 }
}
