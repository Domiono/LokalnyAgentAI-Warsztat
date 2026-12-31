package pl.localagent.ai;
import java.util.*;
public final class TestObservationGroups069{
 static void check(String q,String[] pairs)throws Exception{
  GoalFlow068.Goal g=ObservationGroups069.interpret(q);
  if(pairs==null){if(g==null||!"hold".equals(g.mode))throw new AssertionError(q+" expected hold");return;}
  if(g==null||!"paired".equals(g.mode)||!"grouped_observations".equals(g.reason))throw new AssertionError(q+" expected grouped");
  List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=pairs.length)throw new AssertionError(q+" skeleton");
  for(int i=0;i<steps.size();i++){GoalFlow068.Step s=steps.get(i);if(!pairs[i].equals(s.kind+" "+s.requested))throw new AssertionError(q+" "+s.kind+" "+s.requested);}
 }
 public static void main(String[] args)throws Exception{
  check("Podaj wymiary Baner.png i jego sumę SHA-256, a z Nagranie.wav liczbę kanałów.",new String[]{"png Baner.png","hash Baner.png","wav Nagranie.wav"});
  check("Podaj wymiary i SHA-256 Baner.png oraz liczbę kanałów Nagranie.wav.",new String[]{"png Baner.png","hash Baner.png","wav Nagranie.wav"});
  check("Sprawdź wymiary Baner.png i jego SHA-256.",new String[]{"png Baner.png","hash Baner.png"});
  check("Podaj SHA-256 Baner.png i rozdzielczość tego pliku.",new String[]{"hash Baner.png","png Baner.png"});
  check("Podaj wymiary Baner.png i SHA-256 Baner.png.",new String[]{"png Baner.png","hash Baner.png"});
  check("Dla Model.glb podaj wymiary siatki, potem jego szacowaną liczbę trójkątów i jego SHA-256.",new String[]{"glb Model.glb","glbmeta Model.glb","hash Model.glb"});
  check("Chciałbym poznać liczbę kolumn Dane.csv i jego SHA-256, a w Config.json liczbę powtórzonych kluczy.",new String[]{"csvstructure Dane.csv","hash Dane.csv","json Config.json"});
  check("Podaj czas trwania Nagranie.wav i jego SHA-256.",new String[]{"wav Nagranie.wav","hash Nagranie.wav"});
  check("Podaj wymiary Baner.png, potem sumę SHA-256 tego obrazu.",new String[]{"png Baner.png","hash Baner.png"});
  check("Podaj wymiary Baner.png i jego SHA-256, a dla Model.glb szerokość i wysokość siatki.",new String[]{"png Baner.png","hash Baner.png","glb Model.glb"});
  check("Najpierw jakie wymiary ma Baner.png i jego SHA-256, potem ile kanałów ma Nagranie.wav",new String[]{"png Baner.png","hash Baner.png","wav Nagranie.wav"});
  check("Podaj wymiary Baner.png i SHA-256 i liczbę kanałów Nagranie.wav.",null);
  check("Podaj wymiary Baner.png i jego ostrość.",null);
  check("Najpierw jakie wymiary ma Baner.png i jego ostrość, potem ile kanałów ma Nagranie.wav",null);
  check("Podaj wymiary Baner.png i jego SHA-256 oraz wyślij.",null);
  check("Podaj wymiary Baner.png i jego SHA-256, potem nadpisz Baner.png.",null);
  check("Podaj wymiary Baner.png i jego SHA-256, ale nie odczytuj.",null);
  check("Podaj wymiary Baner.png i jego SHA-256 oraz jego kolor.",null);
  check("Podaj wymiary i SHA-256 Baner.png i Nagranie.wav.",null);
  if(ObservationGroups069.interpret("Podaj SHA-256 Baner.png i jego SHA-256.")!=null)throw new AssertionError("same metric belongs to existing route");
  System.out.println("PASS Android exact shared-artifact scope 20 cases.");
 }
}
