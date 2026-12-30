import unittest
from named_link055 import request,choose
class NamedLink(unittest.TestCase):
 def test_selection(self):
  self.assertIsNone(request("Otwórz link 1"))
  self.assertEqual(request("Otwórz link Cennik"),"cennik")
  a={"kind":"web","url":"https://example.org/a","links":[{"label":"Cennik sprzętu","url":"https://example.org/prices"},{"label":"Cennik transportu","url":"https://example.org/transport"},{"label":"Kontakt","url":"https://www.example.org/contact"},{"label":"Kontakt","url":"https://other.example.net/contact"}]}
  self.assertEqual(choose(a,"kontakt")[0],"https://www.example.org/contact")
  self.assertEqual(choose(a,"cennik sprzetu")[0],"https://example.org/prices")
  target,message=choose(a,"cennik");self.assertIsNone(target);self.assertIn("1. Cennik sprzętu",message);self.assertIn("2. Cennik transportu",message)
  self.assertIsNone(choose(a,"nieznane")[0])
  self.assertIsNone(choose({"kind":"web","url":"https://example.org","links":[{"label":"sekcja","url":"https://127.0.0.1/a"}]},"sekcja")[0])
