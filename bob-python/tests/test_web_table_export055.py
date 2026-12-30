import csv,io,unittest
from web_table_export055 import data,requested
class TestTableExport(unittest.TestCase):
 def test_safe_csv(self):
  self.assertEqual(requested("Zapisz tabelę 1 jako CSV"),1)
  a={"kind":"web","url":"https://example.org/a","table_capture":{"tables":[[["Tool","Price"],["Drill","=1+2"],["Saw"," ​+12"],['"quoted"; text',"49 zł"]]]}}
  raw=data(a,1);self.assertTrue(raw.startswith("\ufeff"));self.assertIn("\r\n",raw)
  rows=list(csv.reader(io.StringIO(raw.lstrip("\ufeff")),delimiter=";"))
  self.assertEqual(rows,[["Tool","Price"],["Drill","'=1+2"],["Saw","'\u200b+12"],['"quoted"; text',"49 zł"]])
  self.assertIsNone(data(a,2));self.assertIsNone(data({"kind":"research"},1))
