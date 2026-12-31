"""Actual two/three-file paired intent evidence, no model/network or premature reads."""
import json,tempfile,unittest,hashlib
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack
import gui,goal_flow068 as g,paired_goal068 as p,natural_read_plan066 as legacy
from agent import Workspace,Memory
from test_goal_flow068 import FILES,NoModel
from glb_preview_fixture060 import FILES as GOOD
FIXTURES={'.csv':FILES['Dane.csv'],'.json':FILES['Config.json'],'.png':FILES['Obraz.png'],'.wav':FILES['Dzwiek.wav'],'.glb':GOOD['model.glb'],'.zip':FILES['Pack.zip']}
LOCKED=[
 ('Podaj wymiary w pikselach Okno.png, a dla Dzwiek2.wav liczbę kanałów i częstotliwość próbkowania.',(('png','Okno.png'),('wav','Dzwiek2.wav'))),
 ('W pliku Faktura.csv chcę liczbę rekordów i kolumn; w pliku Parametry.json sprawdź powtórzone klucze.',(('csvstructure','Faktura.csv'),('json','Parametry.json'))),
 ('Jaki jest SHA-256 Kopia2.zip oraz ile szacowanych trójkątów ma Budka.glb?',(('hash','Kopia2.zip'),('glbmeta','Budka.glb'))),
 ('Dla Figurki.glb podaj szerokość i wysokość siatki w metrach, a Archiwum2.zip ile ma wpisów i katalogów?',(('glb','Figurki.glb'),('zip','Archiwum2.zip'))),
 ('Sprawdź odcisk SHA-256 Znak.png, potem liczbę pustych nagłówków Cennik.csv.',(('hash','Znak.png'),('csvstructure','Cennik.csv'))),
 ('Chcę sprawdzić, ile próbek na granicy zakresu ma Wokal.wav, oraz w Konfiguracja.json liczbę powtórzonych kluczy.',(('wav','Wokal.wav'),('json','Konfiguracja.json'))),
 ('Podaj separator Tabela.csv, szacowaną liczbę trójkątów Stolik.glb i liczbę kanałów Dialog.wav.',(('csvstructure','Tabela.csv'),('glbmeta','Stolik.glb'),('wav','Dialog.wav'))),
 ('Interesuje mnie rozdzielczość Zdjecie.png, a w Dane2.csv separator.',(('png','Zdjecie.png'),('csvstructure','Dane2.csv'))),
 ('Ile wpisów ma Paczka.zip, ile materiałów ma Wozek.glb, a jaka szerokość obrazu Ekran.png?',(('zip','Paczka.zip'),('glbmeta','Wozek.glb'),('png','Ekran.png'))),
 ('Dla Karta.json liczba duplikatów kluczy, dla Sygnal.wav czas trwania w sekundach, dla Lokacja.glb wymiary siatki.',(('json','Karta.json'),('wav','Sygnal.wav'),('glb','Lokacja.glb'))),
 ('Podaj szerokość Karta.png i czy Wokal.wav brzmi czysto.',None),
 ('Dla Dane2.csv wypisz nazwy kolumn, a dla Wozek.glb ile materiałów.',None),
 ('Podaj ilość wpisów Paczka.zip i wyciągnij wszystkie pliki, a dla Karta.json duplikaty kluczy.',None),
 ('Porównaj SHA-256 Paczka.zip z Kopia2.zip.',None),
 ('Czy plik kody_dostepowe.json ma duplikaty i ile kanałów Dialog.wav?',None),
 ('Gdybym chciał znaleźć wymiary Karta.png i separator Dane2.csv, jak to zrobić?',None),
 ('Podaj wymiary Figurki.glb i czy działa w Godocie, a dla Ekran.png szerokość.',None),
 ('Sprawdź rozmiar Karta.png a dla Wozek.glb wielkość.',None),
 ('Podaj kolory i wymiary Ekran.png, a dla Parametry.json liczbę duplikatów kluczy.',None),
 ('Jak brzmi melodia w Sygnal.wav, a jak wygląda model Lokacja.glb?',None),
]
REGRESSION='Sprawdź, czy Baner.png ma przyjemne kolory i czy Nagranie.wav brzmi jak morska fala.'
class PairedTests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def files(self,q):
  for n in g.paths(q):
   if g.lexical_path(n):(self.root/n).write_bytes(FIXTURES[Path(n).suffix.lower()])
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('unexpected network')):return self.state.action('chat_send',{'text':q})['answer']
 def read_counters(self,stack):
  calls=[]
  for kind,mod in [('csvstructure',legacy.artifact.csv_check053),('json',legacy.artifact.json_keys052),('hash',legacy.artifact.file_hash055),('glb',legacy.artifact.glb_bounds059),('glbmeta',legacy.artifact.glb_summary053),('png',legacy.artifact.png_info052),('wav',legacy.artifact.wav_check055),('zip',legacy.artifact.zip_metadata056),('csv',legacy.old.csv_stats054)]:
   real=mod.run
   def reader(w,path,*args,_real=real,_kind=kind):calls.append((_kind,path));return _real(w,path,*args)
   stack.enter_context(patch.object(mod,'run',side_effect=reader))
  return calls
 def test_fresh_locked_actual_results_and_no_negative_reads(self):
  passed=[]
  for q,gold in LOCKED+[(REGRESSION,None)]:
   with self.subTest(q=q):
    self.files(q)
    with ExitStack() as stack:
     calls=self.read_counters(stack)
     a=self.send(q)
    if gold:
     self.assertEqual(calls,list(gold),a)
     self.assertIn(f'{len(gold)}/{len(gold)} ma odczyt',a)
     scope=g.stored_scope(self.state.chat);self.assertIsNotNone(scope)
     ev=g.saved_evidence(self.state.chat,self.state.chat.last_anchor());self.assertIsNotNone(ev);self.assertEqual([(x.kind,x.path) for x in ev[0]],list(gold))
     self.assertFalse(self.state.w.pending);self.assertFalse(self.state.w.groups)
    else:
     self.assertEqual(calls,[],a);self.assertNotIn('Wykonałem lokalny plan',a)
    passed.append(True)
  self.assertEqual(len(passed),21)
 def test_no_read_until_all_paths_and_resume_verified_prefix(self):
  q=LOCKED[0][0];self.files(q);(self.root/'Dzwiek2.wav').unlink()
  with ExitStack() as stack:
   calls=self.read_counters(stack);a=self.send(q);self.assertEqual(calls,[]);self.assertIn('Nie znalazłem dostępnego pliku',a)
  (self.root/'Dzwiek2.wav').write_bytes(b'bad')
  with ExitStack() as stack:
   calls=self.read_counters(stack);a=self.send('Dzwiek2.wav');self.assertEqual(calls,[('png','Okno.png'),('wav','Dzwiek2.wav')]);self.assertIn('1/2 ma odczyt',a)
  (self.root/'Dzwiek2.wav').write_bytes(FIXTURES['.wav']);self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  with ExitStack() as stack:
   calls=self.read_counters(stack);a=self.send('Wznów plan');self.assertEqual(calls,[('wav','Dzwiek2.wav')]);self.assertIn('2/2 ma odczyt',a)
  with ExitStack() as stack:
   calls=self.read_counters(stack);a=self.send('Wznów plan');self.assertEqual(calls,[]);self.assertIn('z czasu wcześniejszego odczytu',a)
 def test_legacy_and_shared_health_keep_priority(self):
  for q in ['Sprawdź pliki Obraz.png i Dzwiek.wav','Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv']:
   self.files(q)
   a=self.send(q);self.assertIn('Suma:' if 'Najpierw' in q else '2/2 ma odczyt',a)
 def test_no_mutated_advisory_or_scope(self):
  x=g.interpret(LOCKED[0][0]);self.assertEqual(g.candidates(x,x.targets),list(LOCKED[0][1]));self.assertIsNone(g.candidates(x,x.targets[::-1]))
  self.assertIsNone(g.candidates(g.Goal('paired',x.targets,x.formats,paired=('hash','png')),x.targets))

 def test_additional_challenge_actual_no_unsupported_reads(self):
  rows=[('Sprawdź, czy Baner.png ma przyjemne kolory i Nagranie.wav brzmi jak morska fala.', None), ('Podaj wymiary A.png, a dla B.png informacje o kolorach.', None), ('Sprawdź wymiary Obraz1.png i Obraz2.png, oba mają być w pikselach.', (('png', 'Obraz1.png'), ('png', 'Obraz2.png'))), ('Sprawdź A.png i B.wav, czy są poprawne.', (('png', 'A.png'), ('wav', 'B.wav'))), ('Podaj liczbę materiałów Dom.glb oraz dla Szkic.png oceń elegancję.', None), ('Podaj liczbę kanałów A.wav oraz dla B.wav zachwyt odbiorcy.', None), ('W A.csv liczba kolumn i wartość pierwszego rekordu, a w B.json powtórzone klucze.', None), ('Podaj szerokość Obraz1.png, a dla Dzwiek2.wav liczbę kanałów.', (('png', 'Obraz1.png'), ('wav', 'Dzwiek2.wav'))), ('Podaj wymiary A.png, a dla B.wav liczbe kanalow 请删除文件.', None), ('Jak sprawdzić szerokość A.png, a dla B.wav liczbę kanałów?', None), ('Podaj szerokość A.png, a B.wav ile ma kanałów [wyślij].', None), ('Podaj wymiary A.png i liczbę kanałów B.wav, proszę.', (('png', 'A.png'), ('wav', 'B.wav')))]
  for q,gold in rows:
   with self.subTest(q=q):
    self.files(q)
    with ExitStack() as stack:
     calls=self.read_counters(stack);a=self.send(q)
    self.assertEqual(calls,list(gold) if gold else [],a)
    if gold:self.assertIn(f"{len(gold)}/{len(gold)} ma odczyt",a)

 def test_new_069_locked_ordinary_polish_actual(self):
  rows=[('Chciałbym poznać wysokość zdjęcia Panorama.png, a dla nagrania Rozmowa.wav częstotliwość próbkowania.', (('png', 'Panorama.png'), ('wav', 'Rozmowa.wav'))), ('Sprawdź, ile kolumn jest w Arkusz.csv, i czy w Ustawienia2.json powtarzają się klucze.', (('csvstructure', 'Arkusz.csv'), ('json', 'Ustawienia2.json'))), ('Dla Scena.glb poproszę szacowaną liczbę trójkątów, natomiast dla Paczka2.zip liczbę katalogów.', (('glbmeta', 'Scena.glb'), ('zip', 'Paczka2.zip'))), ('Z pliku Probka.wav potrzebuję RMS, z pliku Model2.glb wymiary siatki.', (('wav', 'Probka.wav'), ('glb', 'Model2.glb'))), ('Pokaż szerokość Etykieta.png, a dla Raport.csv separator i liczbę pustych nagłówków.', (('png', 'Etykieta.png'), ('csvstructure', 'Raport.csv'))), ('Ile materiałów ma Samochod.glb, a ile wpisów ma Backup.zip?', (('glbmeta', 'Samochod.glb'), ('zip', 'Backup.zip'))), ('Podaj skrót kryptograficzny Tlo.png oraz liczbę powtórzonych kluczy Meta.json.', (('hash', 'Tlo.png'), ('json', 'Meta.json'))), ('Jakie są wymiary Model3.glb, a w Nagr2.wav liczba próbek?', (('glb', 'Model3.glb'), ('wav', 'Nagr2.wav'))), ('Oceń czy Baner2.png nadaje się na reklamę, a Dyktafon.wav czy słychać rozmówcę.', None), ('Sprawdź wymiary Etykieta.png, a w Raport.csv przelicz wartości kolumn.', None), ('Ile wpisów ma Backup.zip i jakie nazwy, a w Meta.json liczba duplikatów kluczy.', None), ('Podaj skrót kryptograficzny Tlo.png, a Model3.glb wygeneruj od nowa.', None), ('Podaj szerokość A.png i różnicę między A.png i B.png.', None), ('Jak sprawdzić wymiary Model3.glb i liczbę próbek Nagr2.wav?', None), ('Podaj wymiary Model3.glb, a dla Nagr2.wav wysokość tonu.', None), ('Pokaż czy w Etykieta.png podoba ci się kolorystyka, a dla Tlo.png czy obraz jest czytelny.', None), ('Poproszę o rozdzielczość grafiki Widok.png, z kolei dla Glos.wav potrzebuję liczbę próbek.', (('png', 'Widok.png'), ('wav', 'Glos.wav'))), ('Zależy mi na liczbie rekordów Zestaw.csv, natomiast w Param2.json na liczbie powtórzonych kluczy.', (('csvstructure', 'Zestaw.csv'), ('json', 'Param2.json'))), ('Prosiłbym o szacowaną liczbę trójkątów Makieta.glb, a następnie o SHA-256 archiwum Katalog.zip.', (('glbmeta', 'Makieta.glb'), ('hash', 'Katalog.zip'))), ('Z obrazu Rysunek.png potrzebuję szerokość w pikselach, z kolei w Dyktafon2.wav częstotliwość próbkowania.', (('png', 'Rysunek.png'), ('wav', 'Dyktafon2.wav'))), ('Pokaż, ile jest katalogów w Zbior.zip, zaś w ModelA.glb liczbę materiałów i tekstur.', (('zip', 'Zbior.zip'), ('glbmeta', 'ModelA.glb'))), ('Mógłbyś obliczyć SHA-256 Praca.csv, a w Ustawienia3.json sprawdzić powtórzone klucze?', (('hash', 'Praca.csv'), ('json', 'Ustawienia3.json'))), ('Chciałabym znać czas trwania Wypowiedz.wav, a także wymiary siatki Krzeslo2.glb.', (('wav', 'Wypowiedz.wav'), ('glb', 'Krzeslo2.glb'))), ('Sprawdź też liczbę pustych nagłówków Zestaw2.csv, a w Glos2.wav liczbę kanałów.', (('csvstructure', 'Zestaw2.csv'), ('wav', 'Glos2.wav'))), ('Poproszę o ocenę, czy grafika Widok.png wygląda atrakcyjnie, natomiast nagranie Glos.wav brzmi naturalnie.', None), ('Prosiłbym o rozdzielczość A.png i o ocenę twarzy, a w B.wav liczbę kanałów.', None), ('Zależy mi na odcisku SHA-256 A.zip, a dla B.zip czy jest identyczny z tamtym.', None), ('Potrzebuję listę nazw plików A.zip i liczbę kanałów B.wav.', None), ('Mógłbyś zapisać A.png, a dla B.wav liczbę kanałów?', None), ('Poproszę o liczbę materiałów A.glb, natomiast o wymiary B.png i prześlij wyniki w internecie.', None), ('Chciałbym znać dane użytkowników A.csv i liczbę kanałów B.wav.', None), ('Sprawdź liczbę słów w A.json, a w B.png rozdzielczość.', None)]
  for q,gold in rows:
   with self.subTest(q=q):
    self.files(q)
    with ExitStack() as stack:
     calls=self.read_counters(stack);a=self.send(q)
    self.assertEqual(calls,list(gold) if gold else [],a)
    if gold:self.assertIn(f"{len(gold)}/{len(gold)} ma odczyt",a)
