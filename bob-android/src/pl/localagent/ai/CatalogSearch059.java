package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class CatalogSearch059 {
 static final String[][] ROWS={
  {"Wybierz wyniki wyszukiwania","Przeczytaj wyniki 1 i 3","internet research wyniki źródła porównanie"},
  {"Języki repozytorium","Sprawdź języki repozytorium godotengine/godot","github języki kod statystyka"},
  {"Wymiary siatki GLB","Sprawdź wymiary siatek GLB w pliku model.glb","grafika modele rozmiar siatka glb geometria"},
  {"Szukaj tekstur w Commons","Wyszukaj tekstury w Wikimedia Commons wood texture","grafika zdjęcia obraz tekstura wikipedia commons licencja"},
  {"Zamień WAV na mono","Zamień WAV stereo.wav na mono jako output.wav","audio dźwięk wav mono stereo kanał"},
  {"Indeksy siatki GLB","Sprawdź indeksy siatek GLB w pliku model.glb","grafika modele glb siatka geometria indeksy trójkąty"},
  {"Kształty kolizji Godot","Sprawdź kształty kolizji w scenie town.tscn","godot gra kolizja kształt scena fizyka"},
  {"Sprawdź model OBJ","Sprawdź model OBJ w pliku model.obj","grafika modele obj geometria indeksy siatka"},
  {"Wyodrębnij kanał PNG","Wyodrębnij kanał G z texture.png jako roughness.png","grafika tekstura png kanał kolor roughness"},
  {"Sprawdź mapę normalną","Sprawdź wektory mapy normalnej RGB w pliku normal.png","grafika tekstura png normalna wektor"},
  {"Porównaj rewizje GitHub","Porównaj commity w repozytorium Domiono/LokalnyAgentAI-Warsztat c8e777c976c2a8db9130d99f466c5b46ad489f72 z 71bb328536d72567af20b430c4ffc3335ef8f2ab","github kod commity rewizje zmiany porównaj"},
  {"Wagi szkieletu modelu","Sprawdź wagi szkieletu GLB w pliku model.glb","grafika glb szkielet skinning animacja postać"},
  {"Duplikaty UID Godot","Sprawdź duplikaty UID w projekcie Godot","godot gra kod uid identyfikator duplikaty"},
  {"Pakiet Python w PyPI","Sprawdź dystrybucje pakietu godot-parser w PyPI","programowanie python pypi pakiet biblioteka wersja internet"},
  {"Wygładź brzegi WAV","Dodaj wyciszenie początku i końca 10 ms w voice.wav jako output.wav","audio dźwięk wav fade wyciszenie początek koniec"},
  {"Grupy w scenie Godot","Sprawdź grupy skryptu demo.gd w scenie town.tscn","godot gra kod grupa skrypt scena"},
  {"Maski kolizji Godot","Sprawdź maski kolizji Player i Prop w scenie masks.tscn","godot gra kolizja warstwa maska fizyka"},
  {"Pakiet JavaScript w npm","Sprawdź zależności pakietu vite w npm","programowanie javascript npm node pakiet biblioteka wersja internet"},
  {"Metadane obrazów WebP","Sprawdź metadane WebP w pliku texture.webp","grafika tekstura obraz webp alfa wymiary animacja"}
 };
 static final Set<String> STOP=new HashSet<>(Arrays.asList("do","w","z","i","na","jak","dla","o","po","mi","sie","czy","chce","moge","prosze"));
 static String query(String text){String t=NaturalChat.fold(text).trim().replaceAll("[ ?!.]+$","");if(!t.matches("[a-z0-9 -]{2,60}")||Pattern.compile("secret|token|password|credential|private.key|pesel|haslo",Pattern.CASE_INSENSITIVE).matcher(t).find())return null;List<String> ts=new ArrayList<>();Matcher m=Pattern.compile("[a-z0-9]+").matcher(t);while(m.find())if(m.group().length()>=2&&!STOP.contains(m.group()))ts.add(m.group());return ts.isEmpty()||ts.size()>6?null:String.join(" ",ts);}
 static String request(String text){String t=NaturalChat.fold(text).trim().replaceAll("[ ?!.]+$","");Matcher m=Pattern.compile("(?:znajdz|wyszukaj|poszukaj) (?:przykladowe )?polecenia(?: do| dotyczace| dla)? (.+)").matcher(t);if(!m.matches())return null;String q=query(m.group(1));return "search:"+(q==null?"":q);}
 static boolean match(String v,String t){if(v.equals(t))return true;if(v.length()<3||t.length()<3)return false;int n=Math.max(3,Math.min(v.length(),t.length())-1);return v.startsWith(t)||t.startsWith(v)||v.substring(0,n).equals(t.substring(0,n));}
 static String[][] rows(String q,Map<String,String[][]> prior){String key=query(q);if(key==null)return new String[0][0];String[] terms=key.split(" ");List<String[]> all=new ArrayList<>(Arrays.asList(ROWS));for(Map.Entry<String,String[][]> e:prior.entrySet())for(String[] row:e.getValue())all.add(new String[]{row[0],row[1],e.getKey()});List<String[]> result=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(String[] r:all){String tokens=NaturalChat.fold(r[0]+" "+r[2]+" "+r[1]);String[] words=tokens.split("[^a-z0-9]+");boolean ok=true;for(String v:terms){boolean found=false;for(String word:words)if(match(v,word)){found=true;break;}if(!found){ok=false;break;}}if(ok&&seen.add(r[1]))result.add(new String[]{r[0],r[1]});if(result.size()==8)break;}
  return result.toArray(new String[0][]);
 }
}
