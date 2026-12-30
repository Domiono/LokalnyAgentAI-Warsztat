package pl.localagent.ai;
final class LastEditCheck056{
 static boolean requested(String text){String t=NaturalChat.fold(text.trim()).replaceFirst("(?<![ ?!.])[ ?!.]+$","");return t.matches("czy ostatnia poprawka nadal jest w pliku|sprawdz zapis ostatniej poprawki|sprawdz czy ostatnia poprawka jest nadal zapisana|zweryfikuj ostatni zapis poprawki");}
 static String report(Undo050.Store store,Undo050.Target target,String project){
  try{Undo050.Record r=Undo050.candidate(store,target,project);return "Potwierdziłem: ostatnia zapisana poprawka w pliku "+r.path+" nadal ma dokładnie zapisane bajty. Nie uruchamiałem projektu ani niczego nie zmieniłem.";}
  catch(Exception e){return "Nie potwierdziłem ostatniej zapisanej poprawki. Plik mógł się zmienić, dotyczyć innego projektu albo nie ma zachowanego potwierdzenia pojedynczej zmiany. Niczego nie zmieniłem.";}
 }
}
