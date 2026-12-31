package pl.localagent.ai;
import java.util.*;
public final class TestGoalConclusion068{
 public static void main(String[] args){
  if(!GoalConclusion068.request("Co z tego wynika?")||!GoalConclusion068.request("Czy widzisz jakiś problem?")||GoalConclusion068.request("Co z tego wynika i popraw pliki"))throw new AssertionError("request");
  List<GoalFlow068.Step> steps=Arrays.asList(new GoalFlow068.Step("csvstructure","Dane.csv","Dane.csv"),new GoalFlow068.Step("json","Config.json","Config.json"),new GoalFlow068.Step("glb","Miasto.glb","Miasto.glb"));
  List<String> reports=Arrays.asList("CSV: separator przecinek; kolumny 2; rekordy danych 2; puste nagłówki 0; powtórzone nagłówki 0; rekordy o innej liczbie kolumn 0.","Config.json: Powtórzone klucze w tych samych obiektach JSON: 1. Odczytniki mogą zachować tylko ostatnią wartość.");
  String result=GoalConclusion068.render(steps,reports);
  if(result.indexOf("Config.json")>result.indexOf("Dane.csv")||!result.contains("powtórzone klucze JSON: 1")||!result.contains("Niepotwierdzone kroki: Miasto.glb (glb)")||!result.contains("Nie czytałem ponownie"))throw new AssertionError(result);
  if(GoalConclusion068.fact("wav","x.wav","WAV PCM 16-bit: 1 kanał(y), 8000 Hz, 0.001 s; próbki 4; szczyt 100.00%; RMS 70.71%; próbki na granicy zakresu 2.").priority!=1)throw new AssertionError("wav");
  if(GoalConclusion068.fact("zip","x.zip","ZIP: 1 wpisów, katalogi 0. Ostrzeżenia: ścieżki ryzykowne 1, powtórzone nazwy bez rozróżnienia wielkości liter 0, szyfrowane 0, dowiązania 0, nieobsługiwane kodowania/metody 0, bardzo duży deklarowany współczynnik kompresji 0.").priority!=3)throw new AssertionError("zip");
  System.out.println("PASS JVM historical report interpretation, prioritization and held suffix");
 }
}
