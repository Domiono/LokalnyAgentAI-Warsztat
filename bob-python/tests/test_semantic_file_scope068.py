"""Actual chat entry: unknown extension, bounded metadata, real evidence."""
import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,goal_flow068 as g,semantic_file_scope068 as sem,natural_read_plan066 as legacy
from agent import Workspace,Memory
from measurement_follow_fixture067 import FILES
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class SemanticFileScope(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def add(self,name,data):p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return p
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("no network")):return self.state.action("chat_send",{"text":q})["answer"]
 def test_unseen_goals(self):
  for name,fixture,q,proof in [('Folder/A.wav','Dzwiek.wav','Dźwięk trzeszczy w tym projekcie','próbki 4'),('Arkusz.csv','Dane.csv','Sprawdź strukturę tabeli z tego projektu','CSV'),('Ilustracja.png','Obraz.png','Jakie wymiary ma obraz z tego folderu?','PNG'),('Paczka.zip','Pack.zip','Sprawdź archiwum w bieżącym projekcie','ZIP')]:
   with self.subTest(q=q):
    f=self.add(name,FILES[fixture])
    with patch.object(legacy,'step_report',wraps=legacy.step_report) as read:
     answer=self.send(q);self.assertIn('1/1 ma odczyt',answer);self.assertIn(proof,answer);self.assertIn(name,answer);self.assertEqual(read.call_count,1)
    self.assertEqual(f.read_bytes(),FILES[fixture])
 def test_unsupported_choice_and_actual_supported_file(self):
  a=self.add('a.mp3',b'not an authorized content read');b=self.add('b.wav',FILES['Dzwiek.wav'])
  with patch.object(legacy,'step_report',side_effect=AssertionError('premature read')):
   answer=self.send('Dźwięk trzeszczy w tym projekcie');self.assertIn('1. a.mp3',answer);self.assertIn('2. b.wav',answer);self.assertIn('Niczego jeszcze nie odczytałem',answer)
   self.assertIn('nie odczytałem treści',self.send('1'))
  with patch.object(legacy,'step_report',wraps=legacy.step_report) as read:
   answer=self.send('2');self.assertIn('1/1 ma odczyt',answer);self.assertIn('b.wav',answer);self.assertEqual(read.call_count,1)
  self.assertEqual(b.read_bytes(),FILES['Dzwiek.wav'])
 def test_drift_no_read(self):
  self.add('a.wav',FILES['Dzwiek.wav']);self.add('b.wav',FILES['Dzwiek2.wav'])
  with patch.object(legacy,'step_report',side_effect=AssertionError('premature read')):
   self.assertIn('Który sprawdzić',self.send('Sprawdź nagranie w tym projekcie'))
   self.add('c.wav',FILES['Dzwiek.wav'])
   self.assertNotIn('ma odczyt',self.send('2'))
 def test_private_unsupported_and_limit(self):
  for name in ('kody_dostepowe.wav','Prywatne.wav','Private.wav','osobiste_nagranie.wav','dane_osobowe.wav','poufne/Dzwiek.wav','personal_data/zapis.wav'):
   self.assertFalse(sem.eligible_name(name));self.add(name,b'forbidden')
  self.add('a.mp3',b'unsupported')
  with patch.object(legacy,'step_report',side_effect=AssertionError('premature read')):
   self.assertIn('żaden format',self.send('Sprawdź dźwięk w tym projekcie'))
   for i in range(11):self.add(f'{i}.wav',b'unsupported count')
   self.assertIn('Nie potwierdziłem kompletnej',self.send('Sprawdź dźwięk w tym projekcie'))
 def test_no_mixed_or_network(self):
  self.add('a.wav',FILES['Dzwiek.wav'])
  with patch.object(sem,'scan',side_effect=AssertionError('no inventory')),patch.object(legacy,'step_report',side_effect=AssertionError('no read')):
   for q in ('Sprawdź dźwięk w tym projekcie i wyślij na GitHub','Sprawdź zdjęcie w tym projekcie i zmniejsz do połowy','Sprawdź obraz w tym projekcie w internecie','Sprawdź dźwięk w tym projekcie i popraw','Sprawdź obraz z tego folderu i dodaj filtr','Sprawdź obraz w tym projekcie i wrzuć go gdzieś'):
    self.assertIn('Nie rozpocząłem planu',self.send(q),q)
  for text in ['Czy warto używać dźwięku w tym projekcie?','Co zrobić żeby zdjęcie w tym projekcie wyglądało naturalnie?','Sprawdź obraz i dźwięk w tym projekcie','Sprawdź nagranie','Sprawdź dwa nagrania z tego projektu']:
   self.assertIsNone(sem.infer(text),text)
if __name__=='__main__':unittest.main()
