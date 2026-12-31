"""Explain only the bounded observations in an already verified local plan."""
import re
from natural_chat import fold
QUESTION=re.compile(r"(?:a )?(?:co (?:z tego|z tych wynikow|z tych pomiarow) wynika|co (?:to|ten wynik|te wyniki) (?:oznacza|znaczy|mowi|mowia)|jak (?:to|te wyniki) (?:rozumiec|interpretowac)|jakie (?:masz |sa )?wnioski|czy (?:jest|widzisz|znalazles) (?:jakis |juz )?(?:problem|blad|bledy|problemy)|czy (?:te )?pliki sa poprawne|czy wszystko (?:jest )?(?:w porzadku|dobrze|ok)|od czego (?:teraz )?zaczac|co (?:teraz )?(?:sprawdzic|poprawic|dalej)|jaka (?:moze byc |jest )?przyczyna(?: problemu)?)")
HOLD="Nie potwierdziłem dokładnego zapisu poprzednich pomiarów. Nie wyciągam wniosków z samej rozmowy; możesz odzyskać raport poleceniem „Wznów plan”."
def request(text):
 return isinstance(text,str) and len(text)<=180 and QUESTION.fullmatch(' '.join(fold(text).split()).rstrip(' .!?')) is not None
def _counts(pattern,report):
 m=re.search(pattern,report)
 return tuple(int(x) for x in m.groups()) if m else None
def interpret(tool,path,report):
 """Return severity, factual observation, conditional meaning; no execution."""
 if tool=='json':
  n=_counts(r'Powtórzone klucze w tych samych obiektach JSON: ([0-9]+)\.',report)
  if n:
   count=n[0];return (2 if count else 0,f"{path}: powtórzone klucze JSON: {count}.", "Odczytnik może nadpisać wcześniejszą wartość; warto najpierw ustalić zamierzoną wartość klucza." if count else "Ten test nie wykrył powtórzonych kluczy; nie sprawdzał reguł aplikacji.")
 if tool=='csvstructure':
  n=_counts(r'puste nagłówki ([0-9]+); powtórzone nagłówki ([0-9]+); rekordy o innej liczbie kolumn ([0-9]+)\.',report)
  if n:
   a,b,c=n;return (2 if any(n) else 0,f"{path}: puste nagłówki {a}, powtórzone {b}, rekordy o innej liczbie kolumn {c}.","Te różnice mogą utrudnić prawidłowy import tabeli; sprawdź nagłówki i układ rekordów." if any(n) else "Układ kolumn nie pokazał tych usterek; nie sprawdzałem poprawności wartości.")
 if tool=='zip':
  n=_counts(r'sciezki ryzykowne ([0-9]+), powtorzone nazwy bez rozroznienia wielkosci liter ([0-9]+), szyfrowane ([0-9]+), dowiazania ([0-9]+), nieobslugiwane kodowania/metody ([0-9]+), bardzo duzy deklarowany wspolczynnik kompresji ([0-9]+)\.',fold(report))
  if n:
   a,b,c,d,e,f=n;return (3 if a or d or f else 2 if any(n) else 0,f"{path}: ryzykowne ścieżki {a}, powtórzone nazwy {b}, szyfrowane {c}, dowiązania {d}, nieobsługiwane metody {e}, duży współczynnik kompresji {f}.","Nie rozpakowuj bez wyjaśnienia ostrzeżeń; potwierdziłem tylko katalog centralny, nie zawartość." if any(n) else "Katalog nie pokazał tych ostrzeżeń, ale nie potwierdziłem bezpieczeństwa zawartości.")
 if tool=='wav':
  n=_counts(r'próbki na granicy zakresu ([0-9]+)\.',report)
  if n:
   count=n[0];return (1 if count else 0,f"{path}: próbki na granicy zakresu: {count}.","To przesłanka do sprawdzenia przesterowania, ale nie dowód słyszalnego trzasku ani jego przyczyny." if count else "Ten pomiar nie wykrył próbek na granicy; nie wyklucza szumu ani innych problemów odsłuchowych.")
 if tool=='png':
  n=_counts(r'^PNG: ([0-9]+) × ([0-9]+) pikseli;',report)
  if n:return (0,f"{path}: nagłówek podaje {n[0]} × {n[1]} pikseli.","Nagłówek nie potwierdza ostrości, poprawności wszystkich pikseli ani faktycznego użycia pamięci GPU.")
 if tool=='glbmeta':
  n=_counts(r'Zewnętrzne odwołania \(ograniczony spis\): ([0-9]+)\.',report)
  if n:return (1 if n[0] else 0,f"{path}: zewnętrzne odwołania (ograniczony spis): {n[0]}.","Warto sprawdzić dostępność odwołań; sam spis nie wykazuje, czy zasoby działają." if n[0] else "Brak zewnętrznych odwołań w odczytanym spisie nie potwierdza wyglądu ani działania modelu.")
 if tool=='glb':
  n=_counts(r'^GLB: potwierdzone wymiary prymitywów ([0-9]+), niepotwierdzone ([0-9]+), rozbieżne lub brak deklaracji min/max ([0-9]+)\.',report)
  if n:return (1 if n[2] else 0,f"{path}: potwierdzone wymiary prymitywów {n[0]}, rozbieżne lub brak deklaracji min/max {n[2]}.","Deklaracja min/max wymaga sprawdzenia względem pozycji; to nie pomiar wymiarów całej sceny." if n[2] else "Potwierdziłem lokalne wymiary prymitywów, nie wymiary całej sceny po transformacjach.")
 if tool=='hash':
  if "\nNIEZGODNA z podaną sumą." in report:return (2,f"{path}: suma SHA-256 nie zgadza się z oczekiwaną.","Plik ma inne bajty niż referencja; sam skrót nie wskazuje przyczyny ani tego, co się zmieniło.")
  if "\nZgodna z podaną sumą." in report:return (0,f"{path}: suma SHA-256 zgadza się z oczekiwaną.","To potwierdza zgodność z referencją, nie działanie programu.")
  return (0,f"{path}: obliczyłem SHA-256 bez podanej sumy referencyjnej.","Bez referencji nie można wnioskować, czy plik się zmienił.")
 return (0,f"{path}: jest ograniczony odczyt narzędzia {tool}.","Nie potwierdzam szerszej interpretacji tego pomiaru.")
def render(steps,reports):
 facts=[interpret(s.kind,s.path,r) for s,r in zip(steps,reports)]
 warnings=sorted((f for f in facts if f[0]>0),key=lambda f:-f[0]);other=[f for f in facts if f[0]==0]
 out=["Z wcześniejszych zapisanych pomiarów wynika:"]
 if warnings:out.append("Najpierw zwróć uwagę na:\n"+"\n".join("• "+f[1]+" "+f[2] for f in warnings))
 if other:out.append("Pozostałe ustalenia:\n"+"\n".join("• "+f[1]+" "+f[2] for f in other))
 if len(reports)<len(steps):out.append("Niepotwierdzone kroki: "+", ".join(s.path+" ("+s.kind+")" for s in steps[len(reports):])+". Nie rozstrzygam ich. Możesz wznowić plan.")
 if not facts:out.append("Nie ma jeszcze potwierdzonych odczytów, więc nie mogę wskazać przyczyny.")
 out.append("To fakty z czasu poprzedniego odczytu i możliwe następstwa, nie pełna diagnoza ani dowód przyczyny. Nie czytałem ponownie plików i niczego nie zmieniłem.")
 return "\n\n".join(out)
