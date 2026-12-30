package pl.localagent.ai;
import java.text.Normalizer;
import java.util.Locale;
final class RamReadiness052 {
 static boolean command(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceAll("(?<![!?.])[!?.]+$","");
  return t.matches("sprawdz(?:,)? co uruchomi sie na (?:tym|moim) telefonie")||t.matches("(?:sprawdz|pokaz) (?:wolny ram|pamiec ram|dostepnosc modeli|czy modele sie zmieszcza)")||t.matches("ile (?:mam|jest) wolnego ram(?:u)?");
 }
 static String format(long free,ModelProfiles selected,long selectedBytes,boolean running,long bielikBytes,long code4Bytes,long code7Bytes){
  StringBuilder s=new StringBuilder(String.format(Locale.ROOT,"Teraz dostępne: %.2f GB (%.2f GiB) RAM. To odczyt systemu, nie pamięć na dysku.",Math.max(0,free)/1e9,Math.max(0,free)/1073741824.0));
  if(selected!=null){s.append("\nWybrany: ").append(selected.name).append(". ");appendState(s,selected,selectedBytes,free,running,true);}
  if(running)s.append("\nSilnik już pracuje; aktualny wolny RAM nie obejmuje zajętej pamięci modelu. Nie zatrzymuję go. Po zwolnieniu modelu wynik może się zmienić.");
  else s.append("\nSilnik rozmowy nie jest uruchomiony.");
  s.append("\n\nProfile:");for(ModelProfiles p:new ModelProfiles[]{ModelProfiles.BIELIK_SMALL,ModelProfiles.CODE_FOUR,ModelProfiles.SEVEN}){
   long bytes=p==ModelProfiles.BIELIK_SMALL?bielikBytes:p==ModelProfiles.CODE_FOUR?code4Bytes:code7Bytes;
   s.append("\n• ").append(p.name).append(": ");appendState(s,p,bytes,free,running,selected==p);
  }
  return s.append("\nNie pobrałem, nie zmieniłem i nie uruchomiłem żadnego modelu. To szacunek gotowości, nie test odpowiedzi.").toString();
 }
 private static void appendState(StringBuilder s,ModelProfiles p,long bytes,long free,boolean running,boolean current){
  if(bytes<0)s.append("plik niepobrany");
  else if(bytes!=p.size)s.append("rozmiar pliku niezgodny");
  else s.append("plik ma oczekiwany rozmiar (bez ponownej kontroli sumy)");
  s.append(String.format(Locale.ROOT,"; potrzeba szacunkowo %.2f GiB",ModelProfiles.estimatedRam(p.size)/1073741824.0));
  if(running&&current)s.append("; silnik aktywny");
  else if(running)s.append("; sprawdź po zwolnieniu obecnego modelu");
  else if(!ModelProfiles.fitsRam(free,p.size))s.append("; za mało RAM-u teraz");
  else if(bytes==p.size)s.append("; można spróbować uruchomić");
  else s.append("; pamięć wystarcza do próby po pobraniu poprawnego pliku");
  s.append(".");
 }
}
