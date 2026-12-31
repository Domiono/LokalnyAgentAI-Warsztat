package pl.localagent.ai;
import java.util.*;
public final class TestGoalRevision068 {
 public static void main(String[] args){
  String[] p=GoalRevision068.parse("Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png");
  if(p==null||!"Broken.png".equals(p[0])||!"Obraz2.png".equals(p[1]))throw new AssertionError("exact explicit correction");
  p=GoalRevision068.parse("Nie ten plik, sprawdź Nowe.png");if(p==null||p[0]!=null||!"Nowe.png".equals(p[1]))throw new AssertionError("implicit failed target");
  p=GoalRevision068.parse("Zamiast stare.json sprawdź nowe.json");if(p==null||!"stare.json".equals(p[0])||!"nowe.json".equals(p[1]))throw new AssertionError("reverse correction");
  for(String q:new String[]{"Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png, potem wyślij","Sprawdź Obraz2.png i Inne.png zamiast Broken.png","Nie ten plik, usuń Broken.png"})if(GoalRevision068.parse(q)!=null)throw new AssertionError("mixed or multiple path: "+q);
  for(String q:new String[]{"Nie o to chodziło, zrób to dla Obraz2.png","Miałem na myśli plik Obraz2.png","Chodziło mi o plik Obraz2.png","Nie ten plik, odczytaj Obraz2.png"}){String[] r=GoalRevision068.parse(q);if(r==null||r[0]!=null||!"Obraz2.png".equals(r[1]))throw new AssertionError("ordinary correction "+q);}
  if(!GoalRevision068.looks("Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png, potem wyślij"))throw new AssertionError("unsafe correction not held");
  if(!GoalRevision068.ACCEPT.contains(GoalRevision068.norm("Tak, sprawdź"))||GoalRevision068.ACCEPT.contains(GoalRevision068.norm("Tak, sprawdź i wyślij")))throw new AssertionError("unsafe confirmation");
  System.out.println("PASS JVM actual Polish failed-target correction parser, exact paths, mixed request and confirmation hold; native checkpoint requires runtime");
 }
}
