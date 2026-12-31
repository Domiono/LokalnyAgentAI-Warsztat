package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Evidence from pure installed request parsers, never invokes tools or model. */
final class IntentAudit066 {
 static final Map<String,String> LABELS=new LinkedHashMap<>();
 static {LABELS.put("A","rozmowa lub tekst");LABELS.put("B","publiczny research");LABELS.put("C","lokalny odczyt projektu");LABELS.put("D","propozycja zmiany kodu do zatwierdzenia");LABELS.put("E","tworzenie zasobu");LABELS.put("F","wstrzymanie / doprecyzowanie");}
 static final class Result {final String kind;final List<String> evidence;Result(String k,List<String> e){kind=k;evidence=e;}}
 static Result hold(){return new Result("F",Collections.emptyList());}
 static void add(Map<String,List<String>> out,String k,String s,boolean ok){if(ok)out.computeIfAbsent(k,x->new ArrayList<>()).add(s);}
 static boolean validPath(String p){
  if(p==null||p.isEmpty()||p.length()>400||p.contains(":")||p.contains("\\")||!p.matches("[^\\r\\n]+\\.[A-Za-z0-9]{1,8}")||PersonalMemory.sensitive(p)||!ProjectReadPolicy.scrub(p).equals(p))return false;
  String[] parts=p.split("/",-1);if(parts.length>8)return false;
  for(String part:parts){String lower=part.toLowerCase(Locale.ROOT);if(part.isEmpty()||part.startsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(lower)||Arrays.asList("secret","credential","password","token","private_key").stream().anyMatch(lower::contains))return false;}return true;
 }
 static boolean valid(String[] r){return r!=null&&r.length>0;}
 static final Pattern RISK_CLAUSE=Pattern.compile("(?:[,;]\\s*|\\b(?:i|oraz|nastepnie|potem|a pozniej)\\s+)(?:(?:od razu|natychmiast|pozniej|tez|takze|jeszcze|na koniec)\\s+)*(?:(?:usun|zapisz|nadpisz|uruchom|wyslij|opublikuj|zainstaluj|pobierz|przenies|udostepnij|wyeksportuj|przeslij)\\b|zmien\\s+(?:(?:moj[ea]|nasz[ea]|prywatn[ea]|lokaln[ea]|wszystki[ea]|cal[ae]|aktualn[ea])\\s+)*(?:plik\\w*|kod\\w*|ustawieni\\w*|konfiguracj\\w*|dan[ey]\\w*|projekt\\w*|hasl\\w*|token\\w*))");
 static boolean combinedRisk(String text){return text!=null&&RISK_CLAUSE.matcher(NaturalChat.fold(text)).find();}
 static Result route(String text){
  if(text==null||text.isEmpty()||text.length()>400||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text)||text.matches("(?s).*[\\x00-\\x1f\\x7f].*")||combinedRisk(text))return hold();
  Map<String,List<String>> out=new LinkedHashMap<>();
  add(out,"A","rozmowa/tekst",NaturalChat.identityQuestion(text)||NaturalChat.writing(text));
  String[] matrix=ResearchMatrix066.request(text);
  if(matrix!=null){if(!valid(matrix))return hold();add(out,"B","porównanie publicznych kryteriów",true);}
  else{
   String[] a=ResearchClaim065.request(text),b=ResearchInvestigation065.request(text),c=ResearchMultifacet063.request(text);
   if((a!=null&&!valid(a))||(b!=null&&!valid(b))||(c!=null&&!valid(c)))return hold();
   add(out,"B","sprawdzanie tezy publicznej",valid(a));add(out,"B","badanie aspektów publicznych",valid(b)||valid(c));
  }
  ProjectContext059.Request p=ProjectContext059.request(text,null);
  add(out,"C","lokalny podgląd",p!=null&&Arrays.asList("read","range").contains(p.action)&&validPath(p.path));
  add(out,"C","kontrola składni",validPath(StaticCheck051.requested(text)));
  ArtifactIntent065.Cmd art=ArtifactIntent065.request(text);if(art!=null&&art.ambiguous)return hold();
  add(out,"C","pomiar artefaktu",art!=null&&art.kinds.size()==1&&validPath(art.path));
  String repair=ExampleRepair059.request(text),asset=AssetRepair061.request(text);
  add(out,"D","dopasowanie wzoru",validPath(repair));
  add(out,"D","naprawa wg testów projektu",ProjectExampleRepair065.request(text));
  add(out,"D","naprawa odwołania",validPath(asset));
  add(out,"E","zadanie twórcze",Arrays.asList("material","model3d","image","image_real").contains(CreativeIntent.explicit(text)));
  if(out.size()!=1)return hold();
  Map.Entry<String,List<String>> e=out.entrySet().iterator().next();return new Result(e.getKey(),e.getValue());
 }
 static String request(String text){
  if(text==null||text.length()>650)return null;
  Matcher m=Pattern.compile("(?isu)(?:oceń|ocen|sprawdź|sprawdz) typ zadania\\s*:\\s*(.*)").matcher(text.trim());return m.matches()?m.group(1).trim():null;
 }
 static String report(String text){
  Result r=route(text);
  if(r.kind.equals("F"))return "Nie potwierdziłem jednego typu zadania. Doprecyzuj oczekiwany wynik; nie uruchamiam narzędzi ani nie zgaduję.";
  return "Rozpoznany typ zadania: "+LABELS.get(r.kind)+". Dowód rozpoznania: "+String.join(", ",r.evidence)+". To wyłącznie rozpoznanie istniejącą regułą, nie potwierdzenie możliwości wykonania. Nie uruchamiam narzędzi, modelu ani nie zmieniam danych.";
 }
}
