import unittest
from csv_stats054 import report,request
class Stats(unittest.TestCase):
 def test_numbers(self):
  r=report('id;cena\na;10,25\nb;2.5\nc;-1\nd;\ne;=1+2\nf;100;extra\n',"cena")
  for s in ("liczby 3, puste 1, nieliczbowe 1, niezgodna liczba kolumn 1","Suma: 11,75","minimum: -1","maksimum: 10,25","średnia (do 6 miejsc): 3,916667","Wynik częściowy"):
   self.assertIn(s,r)
  self.assertNotIn("=1+2",r)
 def test_ambiguity(self):
  self.assertIn("Nie potwierdziłem jednej",report("a;a\n1;2","a"))
  self.assertIn("Nie potwierdziłem jednoznacznego",report("a,b;c\n1,2;3","a"))
  self.assertEqual(request("Podsumuj kolumnę Cena netto w pliku data.csv"),("data.csv","Cena netto"))
  self.assertIsNone(request("Wyślij kolumnę Cena w pliku data.csv"))
