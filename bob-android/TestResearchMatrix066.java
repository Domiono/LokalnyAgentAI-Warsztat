package pl.localagent.ai;
import java.util.*;
final class TestResearchMatrix066{
 static void check(boolean yes,String message){if(!yes)throw new AssertionError(message);}
 public static void main(String[] args){
  String[] expect={"Inkscape","Krita","licencji","eksportu SVG"};
  for(String q:new String[]{"Porównaj w internecie Inkscape i Krita pod kątem licencji oraz eksportu SVG","Porownaj w internecie Inkscape i Krita pod katem licencji oraz eksportu SVG","Inkscape i Krita pod kątem licencji oraz eksportu SVG","Czym różnią się Inkscape i Krita pod względem licencji i eksportu SVG?"})check(Arrays.equals(ResearchMatrix066.request(q),expect),q);
  check(ResearchMatrix066.request("Czym różni się mój projekt od Krita?").length==0,"private context hold");
  check(ResearchMatrix066.request("Porównaj plik A i plik B pod kątem rozmiaru").length==0,"local project hold");
  check(ResearchMatrix066.request("Porównaj w internecie Inkscape i Krita pod kątem licencji oraz ceny")==null,"established explicit route unaffected");
  check(ResearchMatrix066.request("Porównaj źródła pod kątem licencji")==null,"local evidence review unaffected");
  check(ResearchMatrix066.request("Napisz opis Inkscape i Krita pod kątem licencji")==null,"writing unaffected");
  for(String q:new String[]{"Porównaj publiczne wersje pakietu DemoLib 1.0.0 i 2.0.0 dla Pythona 3.11 w PyPI","Porównaj wersje pakietu DemoLib 1.0.0 i 2.0.0 dla Pythona 3.11 w PyPI","Porównaj publiczne wydania pakietu DemoLib 1.0.0 i 2.0.0 pod kątem Pythona","Porównaj modele A i B"})check(ResearchMatrix066.request(q)==null,"existing specialized route preserved: "+q);
  check(ResearchMatrix066.request("Czym różni się Inkscape od Krita?").length==2,"general comparison no criterion");
  System.out.println("PASS Java natural comparison planner, arbitrary criteria, hold and preserved routes");
 }
}
