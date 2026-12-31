package pl.localagent.ai;
import java.util.*;
final class TestSectionEvidence066{
 static void check(boolean yes,String message){if(!yes)throw new AssertionError(message);}
 public static void main(String[] args){
  String body="Filtracja dynamiczna odbywa się w osobnym etapie obliczeń.",query="Silnik Gamma filtracja dynamiczna";
  VisibleEvidence.Extraction e=VisibleEvidence.detailed("<main><section><h2>Silnik Gamma</h2><p>"+body+"</p></section></main>");
  check(e.sections066.size()==1,"one direct context");String[] chosen=SectionEvidence066.choose(e.sections066,query,e.rows);check(chosen!=null&&chosen[0].equals("Silnik Gamma")&&chosen[1].equals(body),"exact contextual passage");
  for(String html:new String[]{"<title>Silnik Gamma</title><p>"+body+"</p>","<main><section><h2>Silnik Gamma</h2></section><section><p>"+body+"</p></section></main>","<main><h2>Silnik Gamma</h2><div>Other subject</div><p>"+body+"</p></main>","<nav><h2>Silnik Gamma</h2><p>"+body+"</p></nav><main><p>Other text available outside navigation.</p></main>","<main><h2 hidden>Silnik Gamma</h2><p>"+body+"</p></main>"}){
   VisibleEvidence.Extraction n=VisibleEvidence.detailed(html);check(SectionEvidence066.choose(n.sections066,query,n.rows)==null,"detached/hidden context refused: "+html);
  }
  System.out.println("PASS Java actual visible HTML parser section context, detached/title/navigation/hidden false matches held");
 }
}
