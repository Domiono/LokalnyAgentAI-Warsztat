package pl.localagent.ai;
public final class TestProjectSelection049{
 public static void main(String[] args){
  if(!ProjectSelection.label("primary:Documents/Port17",true,false).equals("Projekt: Port17 · Zmień"))throw new AssertionError();
  if(!ProjectSelection.label("primary:Documents/Port17",false,true).equals("Projekt niedostępny · Wybierz ponownie"))throw new AssertionError();
  if(!ProjectSelection.label(null,false,false).equals("Projekt: wybierz folder"))throw new AssertionError();
  if(!ProjectSelection.shortName("primary:Documents/abc\nxyz").equals("abcxyz"))throw new AssertionError();
  if(!ProjectSelection.shortName("1234").equals("wybrany folder"))throw new AssertionError();
  System.out.println("PASS: named project, revoked grant label, chooser label and local display sanitization");
 }
}
