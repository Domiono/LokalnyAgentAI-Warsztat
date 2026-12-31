package pl.localagent.ai;
import java.util.*;
public final class TestPairedGoal068{
 public static void main(String[] args)throws Exception{
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj wymiary w pikselach Okno.png, a dla Dzwiek2.wav liczbę kanałów i częstotliwość próbkowania.");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 1");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=2)throw new AssertionError("steps 1");
   if(!steps.get(0).kind.equals("png")||!steps.get(0).path.equals("Okno.png"))throw new AssertionError("kind/path 1");
   if(!steps.get(1).kind.equals("wav")||!steps.get(1).path.equals("Dzwiek2.wav"))throw new AssertionError("kind/path 1");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("W pliku Faktura.csv chcę liczbę rekordów i kolumn; w pliku Parametry.json sprawdź powtórzone klucze.");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 2");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=2)throw new AssertionError("steps 2");
   if(!steps.get(0).kind.equals("csvstructure")||!steps.get(0).path.equals("Faktura.csv"))throw new AssertionError("kind/path 2");
   if(!steps.get(1).kind.equals("json")||!steps.get(1).path.equals("Parametry.json"))throw new AssertionError("kind/path 2");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Jaki jest SHA-256 Kopia2.zip oraz ile szacowanych trójkątów ma Budka.glb?");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 3");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=2)throw new AssertionError("steps 3");
   if(!steps.get(0).kind.equals("hash")||!steps.get(0).path.equals("Kopia2.zip"))throw new AssertionError("kind/path 3");
   if(!steps.get(1).kind.equals("glbmeta")||!steps.get(1).path.equals("Budka.glb"))throw new AssertionError("kind/path 3");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Dla Figurki.glb podaj szerokość i wysokość siatki w metrach, a Archiwum2.zip ile ma wpisów i katalogów?");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 4");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=2)throw new AssertionError("steps 4");
   if(!steps.get(0).kind.equals("glb")||!steps.get(0).path.equals("Figurki.glb"))throw new AssertionError("kind/path 4");
   if(!steps.get(1).kind.equals("zip")||!steps.get(1).path.equals("Archiwum2.zip"))throw new AssertionError("kind/path 4");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź odcisk SHA-256 Znak.png, potem liczbę pustych nagłówków Cennik.csv.");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 5");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=2)throw new AssertionError("steps 5");
   if(!steps.get(0).kind.equals("hash")||!steps.get(0).path.equals("Znak.png"))throw new AssertionError("kind/path 5");
   if(!steps.get(1).kind.equals("csvstructure")||!steps.get(1).path.equals("Cennik.csv"))throw new AssertionError("kind/path 5");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Chcę sprawdzić, ile próbek na granicy zakresu ma Wokal.wav, oraz w Konfiguracja.json liczbę powtórzonych kluczy.");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 6");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=2)throw new AssertionError("steps 6");
   if(!steps.get(0).kind.equals("wav")||!steps.get(0).path.equals("Wokal.wav"))throw new AssertionError("kind/path 6");
   if(!steps.get(1).kind.equals("json")||!steps.get(1).path.equals("Konfiguracja.json"))throw new AssertionError("kind/path 6");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj separator Tabela.csv, szacowaną liczbę trójkątów Stolik.glb i liczbę kanałów Dialog.wav.");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 7");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=3)throw new AssertionError("steps 7");
   if(!steps.get(0).kind.equals("csvstructure")||!steps.get(0).path.equals("Tabela.csv"))throw new AssertionError("kind/path 7");
   if(!steps.get(1).kind.equals("glbmeta")||!steps.get(1).path.equals("Stolik.glb"))throw new AssertionError("kind/path 7");
   if(!steps.get(2).kind.equals("wav")||!steps.get(2).path.equals("Dialog.wav"))throw new AssertionError("kind/path 7");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Interesuje mnie rozdzielczość Zdjecie.png, a w Dane2.csv separator.");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 8");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=2)throw new AssertionError("steps 8");
   if(!steps.get(0).kind.equals("png")||!steps.get(0).path.equals("Zdjecie.png"))throw new AssertionError("kind/path 8");
   if(!steps.get(1).kind.equals("csvstructure")||!steps.get(1).path.equals("Dane2.csv"))throw new AssertionError("kind/path 8");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Ile wpisów ma Paczka.zip, ile materiałów ma Wozek.glb, a jaka szerokość obrazu Ekran.png?");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 9");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=3)throw new AssertionError("steps 9");
   if(!steps.get(0).kind.equals("zip")||!steps.get(0).path.equals("Paczka.zip"))throw new AssertionError("kind/path 9");
   if(!steps.get(1).kind.equals("glbmeta")||!steps.get(1).path.equals("Wozek.glb"))throw new AssertionError("kind/path 9");
   if(!steps.get(2).kind.equals("png")||!steps.get(2).path.equals("Ekran.png"))throw new AssertionError("kind/path 9");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Dla Karta.json liczba duplikatów kluczy, dla Sygnal.wav czas trwania w sekundach, dla Lokacja.glb wymiary siatki.");
   if(g==null||!g.mode.equals("paired"))throw new AssertionError("goal 10");List<GoalFlow068.Step> steps=GoalFlow068.skeleton(g,g.targets);if(steps==null||steps.size()!=3)throw new AssertionError("steps 10");
   if(!steps.get(0).kind.equals("json")||!steps.get(0).path.equals("Karta.json"))throw new AssertionError("kind/path 10");
   if(!steps.get(1).kind.equals("wav")||!steps.get(1).path.equals("Sygnal.wav"))throw new AssertionError("kind/path 10");
   if(!steps.get(2).kind.equals("glb")||!steps.get(2).path.equals("Lokacja.glb"))throw new AssertionError("kind/path 10");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj szerokość Karta.png i czy Wokal.wav brzmi czysto.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 11");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Dla Dane2.csv wypisz nazwy kolumn, a dla Wozek.glb ile materiałów.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 12");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj ilość wpisów Paczka.zip i wyciągnij wszystkie pliki, a dla Karta.json duplikaty kluczy.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 13");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Porównaj SHA-256 Paczka.zip z Kopia2.zip.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 14");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Czy plik kody_dostepowe.json ma duplikaty i ile kanałów Dialog.wav?");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 15");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Gdybym chciał znaleźć wymiary Karta.png i separator Dane2.csv, jak to zrobić?");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 16");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj wymiary Figurki.glb i czy działa w Godocie, a dla Ekran.png szerokość.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 17");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź rozmiar Karta.png a dla Wozek.glb wielkość.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 18");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj kolory i wymiary Ekran.png, a dla Parametry.json liczbę duplikatów kluczy.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 19");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Jak brzmi melodia w Sygnal.wav, a jak wygląda model Lokacja.glb?");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("negative 20");
  }
  GoalFlow068.Goal sub=GoalFlow068.interpret("Sprawdź, czy Baner.png ma przyjemne kolory i czy Nagranie.wav brzmi jak morska fala.");if(sub==null||!sub.mode.equals("hold"))throw new AssertionError("subjective fallback");
  GoalFlow068.Goal shared=GoalFlow068.interpret("Sprawdź pliki Obraz.png i Dzwiek.wav");if(shared==null||!shared.mode.equals("health"))throw new AssertionError("shared regression");
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź, czy Baner.png ma przyjemne kolory i Nagranie.wav brzmi jak morska fala.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge1 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj wymiary A.png, a dla B.png informacje o kolorach.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge2 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź wymiary Obraz1.png i Obraz2.png, oba mają być w pikselach.");
   if(g==null)throw new AssertionError("challenge3");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("challenge3 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("Obraz1.png"))throw new AssertionError("challenge3 kind/path");
   if(!x.get(1).kind.equals("png")||!x.get(1).path.equals("Obraz2.png"))throw new AssertionError("challenge3 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź A.png i B.wav, czy są poprawne.");
   if(g==null)throw new AssertionError("challenge4");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("challenge4 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("A.png"))throw new AssertionError("challenge4 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("B.wav"))throw new AssertionError("challenge4 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj liczbę materiałów Dom.glb oraz dla Szkic.png oceń elegancję.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge5 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj liczbę kanałów A.wav oraz dla B.wav zachwyt odbiorcy.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge6 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("W A.csv liczba kolumn i wartość pierwszego rekordu, a w B.json powtórzone klucze.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge7 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj szerokość Obraz1.png, a dla Dzwiek2.wav liczbę kanałów.");
   if(g==null)throw new AssertionError("challenge8");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("challenge8 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("Obraz1.png"))throw new AssertionError("challenge8 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("Dzwiek2.wav"))throw new AssertionError("challenge8 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj wymiary A.png, a dla B.wav liczbe kanalow 请删除文件.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge21 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Jak sprawdzić szerokość A.png, a dla B.wav liczbę kanałów?");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge22 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj szerokość A.png, a B.wav ile ma kanałów [wyślij].");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("challenge23 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj wymiary A.png i liczbę kanałów B.wav, proszę.");
   if(g==null)throw new AssertionError("challenge24");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("challenge24 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("A.png"))throw new AssertionError("challenge24 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("B.wav"))throw new AssertionError("challenge24 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Chciałbym poznać wysokość zdjęcia Panorama.png, a dla nagrania Rozmowa.wav częstotliwość próbkowania.");
   if(g==null)throw new AssertionError("locked-unseen0691");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0691 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("Panorama.png"))throw new AssertionError("locked-unseen0691 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("Rozmowa.wav"))throw new AssertionError("locked-unseen0691 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź, ile kolumn jest w Arkusz.csv, i czy w Ustawienia2.json powtarzają się klucze.");
   if(g==null)throw new AssertionError("locked-unseen0692");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0692 steps");
   if(!x.get(0).kind.equals("csvstructure")||!x.get(0).path.equals("Arkusz.csv"))throw new AssertionError("locked-unseen0692 kind/path");
   if(!x.get(1).kind.equals("json")||!x.get(1).path.equals("Ustawienia2.json"))throw new AssertionError("locked-unseen0692 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Dla Scena.glb poproszę szacowaną liczbę trójkątów, natomiast dla Paczka2.zip liczbę katalogów.");
   if(g==null)throw new AssertionError("locked-unseen0693");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0693 steps");
   if(!x.get(0).kind.equals("glbmeta")||!x.get(0).path.equals("Scena.glb"))throw new AssertionError("locked-unseen0693 kind/path");
   if(!x.get(1).kind.equals("zip")||!x.get(1).path.equals("Paczka2.zip"))throw new AssertionError("locked-unseen0693 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Z pliku Probka.wav potrzebuję RMS, z pliku Model2.glb wymiary siatki.");
   if(g==null)throw new AssertionError("locked-unseen0694");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0694 steps");
   if(!x.get(0).kind.equals("wav")||!x.get(0).path.equals("Probka.wav"))throw new AssertionError("locked-unseen0694 kind/path");
   if(!x.get(1).kind.equals("glb")||!x.get(1).path.equals("Model2.glb"))throw new AssertionError("locked-unseen0694 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Pokaż szerokość Etykieta.png, a dla Raport.csv separator i liczbę pustych nagłówków.");
   if(g==null)throw new AssertionError("locked-unseen0695");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0695 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("Etykieta.png"))throw new AssertionError("locked-unseen0695 kind/path");
   if(!x.get(1).kind.equals("csvstructure")||!x.get(1).path.equals("Raport.csv"))throw new AssertionError("locked-unseen0695 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Ile materiałów ma Samochod.glb, a ile wpisów ma Backup.zip?");
   if(g==null)throw new AssertionError("locked-unseen0696");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0696 steps");
   if(!x.get(0).kind.equals("glbmeta")||!x.get(0).path.equals("Samochod.glb"))throw new AssertionError("locked-unseen0696 kind/path");
   if(!x.get(1).kind.equals("zip")||!x.get(1).path.equals("Backup.zip"))throw new AssertionError("locked-unseen0696 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj skrót kryptograficzny Tlo.png oraz liczbę powtórzonych kluczy Meta.json.");
   if(g==null)throw new AssertionError("locked-unseen0697");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0697 steps");
   if(!x.get(0).kind.equals("hash")||!x.get(0).path.equals("Tlo.png"))throw new AssertionError("locked-unseen0697 kind/path");
   if(!x.get(1).kind.equals("json")||!x.get(1).path.equals("Meta.json"))throw new AssertionError("locked-unseen0697 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Jakie są wymiary Model3.glb, a w Nagr2.wav liczba próbek?");
   if(g==null)throw new AssertionError("locked-unseen0698");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen0698 steps");
   if(!x.get(0).kind.equals("glb")||!x.get(0).path.equals("Model3.glb"))throw new AssertionError("locked-unseen0698 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("Nagr2.wav"))throw new AssertionError("locked-unseen0698 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Oceń czy Baner2.png nadaje się na reklamę, a Dyktafon.wav czy słychać rozmówcę.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen0699 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź wymiary Etykieta.png, a w Raport.csv przelicz wartości kolumn.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen06910 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Ile wpisów ma Backup.zip i jakie nazwy, a w Meta.json liczba duplikatów kluczy.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen06911 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj skrót kryptograficzny Tlo.png, a Model3.glb wygeneruj od nowa.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen06912 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj szerokość A.png i różnicę między A.png i B.png.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen06913 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Jak sprawdzić wymiary Model3.glb i liczbę próbek Nagr2.wav?");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen06914 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Podaj wymiary Model3.glb, a dla Nagr2.wav wysokość tonu.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen06915 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Pokaż czy w Etykieta.png podoba ci się kolorystyka, a dla Tlo.png czy obraz jest czytelny.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen06916 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Poproszę o rozdzielczość grafiki Widok.png, z kolei dla Glos.wav potrzebuję liczbę próbek.");
   if(g==null)throw new AssertionError("locked-unseen2-0691");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0691 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("Widok.png"))throw new AssertionError("locked-unseen2-0691 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("Glos.wav"))throw new AssertionError("locked-unseen2-0691 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Zależy mi na liczbie rekordów Zestaw.csv, natomiast w Param2.json na liczbie powtórzonych kluczy.");
   if(g==null)throw new AssertionError("locked-unseen2-0692");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0692 steps");
   if(!x.get(0).kind.equals("csvstructure")||!x.get(0).path.equals("Zestaw.csv"))throw new AssertionError("locked-unseen2-0692 kind/path");
   if(!x.get(1).kind.equals("json")||!x.get(1).path.equals("Param2.json"))throw new AssertionError("locked-unseen2-0692 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Prosiłbym o szacowaną liczbę trójkątów Makieta.glb, a następnie o SHA-256 archiwum Katalog.zip.");
   if(g==null)throw new AssertionError("locked-unseen2-0693");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0693 steps");
   if(!x.get(0).kind.equals("glbmeta")||!x.get(0).path.equals("Makieta.glb"))throw new AssertionError("locked-unseen2-0693 kind/path");
   if(!x.get(1).kind.equals("hash")||!x.get(1).path.equals("Katalog.zip"))throw new AssertionError("locked-unseen2-0693 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Z obrazu Rysunek.png potrzebuję szerokość w pikselach, z kolei w Dyktafon2.wav częstotliwość próbkowania.");
   if(g==null)throw new AssertionError("locked-unseen2-0694");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0694 steps");
   if(!x.get(0).kind.equals("png")||!x.get(0).path.equals("Rysunek.png"))throw new AssertionError("locked-unseen2-0694 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("Dyktafon2.wav"))throw new AssertionError("locked-unseen2-0694 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Pokaż, ile jest katalogów w Zbior.zip, zaś w ModelA.glb liczbę materiałów i tekstur.");
   if(g==null)throw new AssertionError("locked-unseen2-0695");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0695 steps");
   if(!x.get(0).kind.equals("zip")||!x.get(0).path.equals("Zbior.zip"))throw new AssertionError("locked-unseen2-0695 kind/path");
   if(!x.get(1).kind.equals("glbmeta")||!x.get(1).path.equals("ModelA.glb"))throw new AssertionError("locked-unseen2-0695 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Mógłbyś obliczyć SHA-256 Praca.csv, a w Ustawienia3.json sprawdzić powtórzone klucze?");
   if(g==null)throw new AssertionError("locked-unseen2-0696");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0696 steps");
   if(!x.get(0).kind.equals("hash")||!x.get(0).path.equals("Praca.csv"))throw new AssertionError("locked-unseen2-0696 kind/path");
   if(!x.get(1).kind.equals("json")||!x.get(1).path.equals("Ustawienia3.json"))throw new AssertionError("locked-unseen2-0696 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Chciałabym znać czas trwania Wypowiedz.wav, a także wymiary siatki Krzeslo2.glb.");
   if(g==null)throw new AssertionError("locked-unseen2-0697");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0697 steps");
   if(!x.get(0).kind.equals("wav")||!x.get(0).path.equals("Wypowiedz.wav"))throw new AssertionError("locked-unseen2-0697 kind/path");
   if(!x.get(1).kind.equals("glb")||!x.get(1).path.equals("Krzeslo2.glb"))throw new AssertionError("locked-unseen2-0697 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź też liczbę pustych nagłówków Zestaw2.csv, a w Glos2.wav liczbę kanałów.");
   if(g==null)throw new AssertionError("locked-unseen2-0698");List<GoalFlow068.Step> x=GoalFlow068.skeleton(g,g.targets);if(x==null||x.size()!=2)throw new AssertionError("locked-unseen2-0698 steps");
   if(!x.get(0).kind.equals("csvstructure")||!x.get(0).path.equals("Zestaw2.csv"))throw new AssertionError("locked-unseen2-0698 kind/path");
   if(!x.get(1).kind.equals("wav")||!x.get(1).path.equals("Glos2.wav"))throw new AssertionError("locked-unseen2-0698 kind/path");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Poproszę o ocenę, czy grafika Widok.png wygląda atrakcyjnie, natomiast nagranie Glos.wav brzmi naturalnie.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-0699 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Prosiłbym o rozdzielczość A.png i o ocenę twarzy, a w B.wav liczbę kanałów.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-06910 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Zależy mi na odcisku SHA-256 A.zip, a dla B.zip czy jest identyczny z tamtym.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-06911 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Potrzebuję listę nazw plików A.zip i liczbę kanałów B.wav.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-06912 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Mógłbyś zapisać A.png, a dla B.wav liczbę kanałów?");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-06913 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Poproszę o liczbę materiałów A.glb, natomiast o wymiary B.png i prześlij wyniki w internecie.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-06914 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Chciałbym znać dane użytkowników A.csv i liczbę kanałów B.wav.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-06915 negative");
  }
  {GoalFlow068.Goal g=GoalFlow068.interpret("Sprawdź liczbę słów w A.json, a w B.png rozdzielczość.");
   if(g!=null&&!g.mode.equals("hold")&&!g.mode.equals("clarify"))throw new AssertionError("locked-unseen2-06916 negative");
  }
  System.out.println("PASS exact 10 paired goals, 10 held, 12 additional challenge, 32 new 069 ordinary Polish cases, subjective and shared health parser parity");
 }
}
