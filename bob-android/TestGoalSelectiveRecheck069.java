package pl.localagent.ai;
import java.util.*;
public final class TestGoalSelectiveRecheck069{
 public static void main(String[] args)throws Exception{
  String[] good={"Sprawdź ponownie tylko pliki, w których wykryłeś problemy","Powtórz tylko pomiary Dane.csv","Zweryfikuj jeszcze raz jedynie Obraz.png","Sprawdz ponownie tylko Dane.csv i Config.json","Powtórz tylko ostrzeżenia","Powtórz tylko pliki z błędami","Powtórz odczyty tylko Config.json"};
  for(String q:good)if(GoalSelectiveRecheck069.parse(q)==null)throw new AssertionError(q);
  for(String q:Arrays.asList("Sprawdź ponownie tylko Dane.csv i wyślij","Sprawdź ponownie tylko ../Config.json","Sprawdź ponownie tylko hasla.json"))if(!GoalSelectiveRecheck069.looks(q)||GoalSelectiveRecheck069.parse(q)!=null)throw new AssertionError(q);
  List<GoalFlow068.Step> steps=Arrays.asList(new GoalFlow068.Step("csvstructure","Dane.csv","Dane.csv"),new GoalFlow068.Step("json","Config.json","Config.json"),new GoalFlow068.Step("hash","Config.json","Config.json"));
  List<String> reports=Arrays.asList("CSV: separator przecinek; kolumny 2; rekordy danych 2; puste nagłówki 0; powtórzone nagłówki 0; rekordy o innej liczbie kolumn 0.","Config.json: Powtórzone klucze w tych samych obiektach JSON: 1.","SHA-256 (10 B): aa");
  GoalFlow068.Evidence e=new GoalFlow068.Evidence(steps,reports);
  if(!Arrays.asList(1,2).equals(GoalSelectiveRecheck069.indices(GoalSelectiveRecheck069.parse(good[0]),e)))throw new AssertionError("warning file scope");
  if(!Arrays.asList(1).equals(GoalSelectiveRecheck069.indices(GoalSelectiveRecheck069.parse(good[4]),e)))throw new AssertionError("warning step scope");
  if(!Arrays.asList(0).equals(GoalSelectiveRecheck069.indices(GoalSelectiveRecheck069.parse(good[1]),e)))throw new AssertionError("exact selected scope");
  if(GoalSelectiveRecheck069.indices(GoalSelectiveRecheck069.parse(good[2]),e)!=null)throw new AssertionError("unknown selected scope");
  if(GoalSelectiveRecheck069.indices(GoalSelectiveRecheck069.parse(good[0]),new GoalFlow068.Evidence(steps,reports.subList(0,2)))!=null)throw new AssertionError("unfinished full plan");
  System.out.println("PASS Android 10 natural selective recheck parses and 5 scope assertions");
 }
}
