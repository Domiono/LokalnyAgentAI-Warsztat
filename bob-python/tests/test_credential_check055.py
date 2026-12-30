import unittest
from credential_check055 import report,request
CASE='name = "public"\napi_key = "SYNTHETIC-DEMO-NOT-A-KEY"\n# password = "ignore"\nsecret_key = os.getenv("EXAMPLE")\npassword = "SYNTHETIC-NOT-A-PASSWORD"\n'
class CredentialCheck(unittest.TestCase):
 def test_redacted(self):
  self.assertEqual(request('Sprawdź dane dostępowe w pliku app.py'),'app.py')
  r=report(CASE)
  self.assertIn('dostępowych: 2',r);self.assertIn('wiersz 2:',r);self.assertIn('wiersz 5:',r)
  for s in ('SYNTHETIC','ignore','EXAMPLE','wiersz 3:','wiersz 4:'):self.assertNotIn(s,r)
 def test_pem(self):
  r=report('note = "-----BEGIN PRIVATE KEY-----"\nnot-key-data')
  self.assertIn('wiersz 1: znacznik klucza prywatnego',r);self.assertNotIn('not-key-data',r)
