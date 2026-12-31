package pl.localagent.ai;
import java.util.*;
public final class TestGoalAcceptance069{
 public static void main(String[] args)throws Exception{
  String[] good={
   "Czy według tych wyników Obraz.png ma co najmniej 320 x 200 i Dzwiek.wav ma dokładnie 2 kanały?",
   "Czy na podstawie tych pomiarów Dzwiek.wav ma co najmniej 8000 Hz, a Obraz2.png ma 320 na 200?",
   "Porównaj te wyniki z wymaganiami: Obraz.png ma maksymalnie 200 x 320, a Dzwiek.wav ma mniej niż 2 kanały",
   "Czy te wyniki spełniają warunki: Config.json nie ma powtórzonych kluczy, a Dane.csv ma co najmniej 2 kolumny?",
   "Oceń, czy na podstawie zapisanych odczytów Dane.csv ma więcej niż 1 rekord, a Obraz.png ma 320 x 200",
   "Czy wedlug tych wynikow Obraz.png ma co najmniej 320 x 200 i Dzwiek.wav ma dokladnie 2 kanaly?"};
  for(String q:good)if(GoalAcceptance069.parse(q)==null||GoalAcceptance069.parse(q).size()!=2)throw new AssertionError(q);
  String[] bad={
   "Czy według tych wyników Obraz.png ma 320 x 200, ale usuń Config.json",
   "Czy według tych wyników Obraz.png ma 320 x 200; zapisz",
   "Czy według tych wyników Obraz.png ma 320 x 200 i Dzwiek.wav ma 2 kanały oraz wyślij",
   "Czy według tych wyników Obraz.png ma 0 x 200",
   "Czy według tych wyników ../Obraz.png ma 320 x 200",
   "Czy według tych wyników Obraz.png ma 2 kanały",
   "Czy według tych wyników Obraz.png ma 320 x 200 i Obraz.png ma 100 x 100",
   "Czy według tych wyników Obraz.png ma 320 x 200 i hasla.json ma 0 powtórzonych kluczy"};
  for(String q:bad)if(!GoalAcceptance069.looks(q)||GoalAcceptance069.parse(q)!=null)throw new AssertionError(q);
  List<GoalFlow068.Step> steps=Arrays.asList(new GoalFlow068.Step("png","Obraz.png","Obraz.png"),new GoalFlow068.Step("wav","Dzwiek.wav","Dzwiek.wav"));
  List<String> reports=Arrays.asList("PNG: 320 × 200 pikseli; głębia 8 bit;","WAV PCM 16-bit: 1 kanał(y), 8000 Hz, 0.001 s;");
  String r=GoalAcceptance069.render(GoalAcceptance069.parse(good[0]),steps,reports);
  if(!r.contains("spełnione 1, niespełnione 1, niepotwierdzone 0"))throw new AssertionError(r);
  r=GoalAcceptance069.render(GoalAcceptance069.parse(good[0]),steps,reports.subList(0,1));
  if(!r.contains("spełnione 1, niespełnione 0, niepotwierdzone 1"))throw new AssertionError(r);
  List<GoalFlow068.Step> json=Arrays.asList(new GoalFlow068.Step("json","Config.json","Config.json"),new GoalFlow068.Step("csvstructure","Dane.csv","Dane.csv"));
  r=GoalAcceptance069.render(GoalAcceptance069.parse(good[3]),json,Arrays.asList("Config.json: Powtórzone klucze w tych samych obiektach JSON: 1.","CSV: separator przecinek; kolumny 2; rekordy danych 2;"));
  if(!r.contains("powtórzone klucze = 0: NIESPEŁNIONE (odczyt: 1)")||!r.contains("kolumny >= 2: SPEŁNIONE"))throw new AssertionError(r);
  System.out.println("PASS Android exact historical criteria 14 parser+3 evidence cases");
 }
}
