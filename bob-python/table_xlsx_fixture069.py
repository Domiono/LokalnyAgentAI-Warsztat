import io,zipfile,xml.etree.ElementTree as ET
from table_xlsx069 import workbook,sha,NS
from chat_table065 import table
TABLE="Kategoria;Kwota;Ilosc | A;12,5;2 | B;-4,25;3"
PRECISION="Kategoria;Kwota | -Kod;123456789012,12345678 | B;0,00000001"
AGG="Kategoria;Kwota | A;2 | Razem;2"
IMPORT="Dane do analizy: "+TABLE
IMPORT_PRECISE="Dane do analizy: "+PRECISION
IMPORT_AGG="Dane do analizy: "+AGG
TOTAL="Przygotuj te dane do Excela z sumami"
PLAIN="Zapisz wklejoną tabelę jako XLSX"
MIXED="Przygotuj te dane do Excela z sumami i wyślij"
SUMMARY="Podsumuj kolumnę Kwota z wklejonej tabeli"
def parts(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  assert set(z.namelist())=={"[Content_Types].xml","_rels/.rels","xl/workbook.xml","xl/_rels/workbook.xml.rels","xl/styles.xml","xl/worksheets/sheet1.xml"}
  assert len(z.namelist())==6
  return {n:z.read(n) for n in z.namelist()}
def check(raw,body,totals):
 expected,count=workbook(table(body),totals)
 actual=parts(raw);assert actual==parts(expected)
 sheet=ET.fromstring(actual["xl/worksheets/sheet1.xml"]);prefix="{"+NS+"}"
 assert not sheet.findall(".//"+prefix+"f")
 assert sheet.find(".//"+prefix+"pane").get("topLeftCell")=="A2"
 cells=[[(c.get("r"),c.get("t"),c.findtext(prefix+"v") if c.find(prefix+"v") is not None else c.findtext(prefix+"is/"+prefix+"t")) for c in r] for r in sheet.findall(".//"+prefix+"row")]
 # Independent values and types, not merely self-output comparison.
 if body==TABLE:
  assert cells[0]==[("A1","inlineStr","Kategoria"),("B1","inlineStr","Kwota"),("C1","inlineStr","Ilosc")]
  assert cells[1]==[("A2","inlineStr","A"),("B2",None,"12.5"),("C2",None,"2")]
  assert cells[2]==[("A3","inlineStr","B"),("B3",None,"-4.25"),("C3",None,"3")]
  if totals:assert cells[3]==[("A4","inlineStr","Razem"),("B4",None,"8.25"),("C4",None,"5")]
  assert len(cells)==(4 if totals else 3)
 if body==PRECISION:
  assert cells[1]==[("A2","inlineStr","-Kod"),("B2","inlineStr","123456789012.12345678")]
  assert cells[2]==[("A3","inlineStr","B"),("B3",None,"0.00000001")]
  if totals:assert cells[3]==[("A4","inlineStr","Razem"),("B4","inlineStr","123456789012.12345679")]
  assert count==(2 if totals else 1)
 return sha(raw)
