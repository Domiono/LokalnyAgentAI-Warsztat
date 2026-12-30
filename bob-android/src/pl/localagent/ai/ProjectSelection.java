package pl.localagent.ai;
final class ProjectSelection{
 private ProjectSelection(){}
 static String shortName(String id){
  if(id==null||id.trim().isEmpty())return "wybrany folder";
  String name=id.replace('\\','/');
  while(name.endsWith("/")&&!name.isEmpty())name=name.substring(0,name.length()-1);
  int i=Math.max(name.lastIndexOf('/'),name.lastIndexOf(':'));
  name=name.substring(i+1).replaceAll("[\\p{Cntrl}\\p{Cf}]","").trim();
  if(name.isEmpty()||name.matches("[0-9]+"))return "wybrany folder";
  if(name.length()>64)name=name.substring(0,61)+"…";
  return name;
 }
 static String label(String id,boolean granted,boolean prior){
  return granted?"Projekt: "+shortName(id)+" · Zmień":prior?"Projekt niedostępny · Wybierz ponownie":"Projekt: wybierz folder";
 }
}
