import unittest
from conversation_export055 import requested,report,valid,safe_text
class ConversationExport(unittest.TestCase):
 def test_boundaries(self):
  self.assertTrue(requested("Zapisz rozmowę jako TXT"))
  rows=[("user","old private",False,None),("user","zapomnij",True,None),("assistant","Gotowe.",False,None),("user","Jak masz na imię?",False,None),("assistant","Mam na imię Bob. token=qa_secret_value",False,None),("assistant","Poprzedni eksport.",False,"conversation_export"),("user","Zapisz rozmowę jako TXT",False,None)]
  data=report(rows);self.assertIn("Ty: Jak masz na imię?",data);self.assertIn("ukryto wiersz",data)
  for secret in ("old private","qa_secret_value","Poprzedni eksport.","Ty: Zapisz rozmowę"):self.assertNotIn(secret,data)
  self.assertEqual(valid({"kind":"conversation_export","report":data}),data)
  self.assertIsNone(report([("user","reset",True,None)]))
  self.assertNotIn("sensitive_body",safe_text("-----BEGIN PRIVATE KEY-----\nsensitive_body\n-----END PRIVATE KEY-----"))
 def test_bounded(self):
  data=report([("user","x"*8000,False,None)]*40)
  self.assertLessEqual(len(data),11000);self.assertIn("Starsze wiadomości pominięto",data)
