package pl.localagent.ai;
import java.util.*;
import org.json.*;
final class StartupTriage064{
 static final String HOLD="Nie potwierdziłem jednego punktu startowego. Wybierz folder projektu lub wskaż plik startowy.";
 static String request(String text,JSONObject a){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","").replaceFirst("^(?:bob,? |prosze |pomoz mi |sprawdz(?: dlaczego)? |zobacz(?: dlaczego)? |dlaczego |czemu )+","");
  if(t.matches("(?:moja |moj )?(?:gra|aplikacja|program|projekt) (?:sie nie uruchamia|nie chce sie uruchomic|nie startuje|nie uruchamia sie|zamyka sie przy starcie|wywala sie przy starcie|nie wlacza sie)"))return "start";
  if(a!=null&&a.optString("kind").equals("project_read")&&a.optString("scope").equals("startup_triage064")&&Arrays.asList("co najpierw poprawic","od czego zaczac","co mam teraz zrobic","co teraz poprawic","sprawdz ponownie","czy juz dziala").contains(t))return "follow";return null;
 }
 static String run(String mode,GodotStartup062.Read read,GodotStartup062.Exists exists)throws Exception{return run(mode,read,exists,null);}
 static String run(String mode,GodotStartup062.Read read,GodotStartup062.Exists exists,String[] target)throws Exception{
  List<String> roots=new ArrayList<>();for(String p:new String[]{"project.godot","main.py","app.py","__main__.py"})if(exists.exists(p))roots.add(p);
  if(roots.size()!=1)return HOLD+(roots.isEmpty()?"":" Znalazłem: "+String.join(", ",roots)+".");String entry=roots.get(0),body=read.read(entry);
  for(String l:body.split("\\R",-1))if(!ProjectReadPolicy.scrub(l).equals(l))return HOLD;
  String prefix,report,next;
  if(entry.equals("project.godot")){
   GodotStartup062.Details d=new GodotStartup062.Details();report=GodotStartup062.run(read,exists,d);List<String> plain=new ArrayList<>(),other=new ArrayList<>();for(int i=0;i<d.paths.size();i++)(d.uid.get(i)?other:plain).add(d.paths.get(i));Collections.sort(plain);Collections.sort(other);
   if(!plain.isEmpty()&&target!=null)target[0]=plain.get(0);
   if(!plain.isEmpty())next="Najpierw sprawdź brakującą ścieżkę startową: "+plain.get(0)+". Przywróć zasób lub potwierdź jego nową ścieżkę.";
   else if(!other.isEmpty())next="Najpierw sprawdź UID zasobu: "+other.get(0)+". Nie zakładam, że zasób został usunięty.";
   else next="Nie potwierdziłem brakującej ścieżki startowej. Potrzebuję pierwszego błędu z logu Godot.";
   prefix="Rozpoznałem Godot na podstawie project.godot.";
  }else{
   PythonLexical063.Result c=PythonLexical063.scan(body);prefix="Rozpoznałem Python na podstawie "+entry+".";
   if(c.status.equals("error")){next="Najpierw sprawdź "+entry+", wiersz "+c.line+": "+c.detail+".";report="Wykryłem problem z nawiasami lub napisem. Nie sprawdzałem dalszych importów.";}
   else{Set<String> unknown=new TreeSet<>();report=PythonStartup062.run(entry,read::read,exists::exists,unknown);
    next=unknown.isEmpty()?"Nie potwierdziłem brakującej deklaracji pakietu. Potrzebuję pierwszego błędu z logu Python.":"Najpierw sprawdź deklarację zależności: "+unknown.iterator().next()+". Nie potwierdziłem, że pakiet jest nieobecny na urządzeniu.";
    if(!c.status.equals("ok"))report+="\nKontrola składni ograniczona.";}
  }
  return prefix+"\n"+(mode.equals("start")?report+"\n":"Ponownie odczytałem aktualny projekt.\n")+next+"\nNie uruchomiłem programu i nie zmieniłem plików.";
 }
}
