package pl.localagent.ai;
import java.util.Arrays;
public final class TestSemanticFileScope068{
 public static void main(String[] args){
  String[][] valid={{"Dźwięk trzeszczy w tym projekcie","audio"},{"Sprawdz nagranie w tym projekcie","audio"},{"Sprawdź strukturę tabeli z tego projektu","table"},{"Jakie wymiary ma obraz z tego folderu?","image"},{"Sprawdź archiwum w bieżącym projekcie","archive"}};
  for(String[] x:valid){if(!x[1].equals(SemanticFileScope068.infer(x[0]))||GoalFlow068.interpret(x[0])==null)throw new AssertionError(x[0]);}
  String[] mixed={"Sprawdź dźwięk w tym projekcie i wyślij na GitHub","Sprawdź zdjęcie w tym projekcie i zmniejsz do połowy","Sprawdź obraz w tym projekcie w internecie","Sprawdź dźwięk w tym projekcie i popraw","Sprawdź obraz z tego folderu i dodaj filtr","Sprawdź obraz w tym projekcie i wrzuć go gdzieś"};
  for(String x:mixed){GoalFlow068.Goal g=GoalFlow068.interpret(x);if(g==null||!g.mode.equals("hold"))throw new AssertionError(x);}
  String[] reject={"Czy warto używać dźwięku w tym projekcie?","Co zrobić żeby zdjęcie w tym projekcie wyglądało naturalnie?","Sprawdź obraz i dźwięk w tym projekcie","Sprawdź nagranie","Sprawdź dwa nagrania z tego projektu"};
  for(String x:reject)if(SemanticFileScope068.infer(x)!=null)throw new AssertionError(x);
  for(String p:Arrays.asList("Prywatne.wav","Private.wav","osobiste_nagranie.wav","dane_osobowe.wav","poufne/Dzwiek.wav","personal_data/zapis.wav"))if(SemanticFileScope068.eligible(p))throw new AssertionError(p);
  if(SemanticFileScope068.eligible("kody_dostepowe.wav")||!SemanticFileScope068.validChoices("audio",Arrays.asList("A.mp3","Dzwiek.wav")))throw new AssertionError("paths");
  System.out.println("PASS JVM host-owned file-family inference and mixed action safety");
 }
}
