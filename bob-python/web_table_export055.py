"""Export a bounded captured public table as local, spreadsheet-safe UTF-8 CSV."""
import csv,io,re,unicodedata
from natural_chat import fold
from public_web import validate
def requested(text):
 m=re.fullmatch(r"(?:zapisz|eksportuj|pobierz) tabele(?: nr\.?)? (1|2) (?:jako|do) csv[.!?]*",fold(text))
 return int(m[1]) if m else None
def data(a,index):
 if not isinstance(a,dict) or a.get("kind")!="web" or type(index) is not int or index not in (1,2):return None
 try:validate(a["url"])
 except (KeyError,ValueError,TypeError):return None
 capture=a.get("table_capture")
 if not isinstance(capture,dict):return None
 tables=capture.get("tables")
 if not isinstance(tables,list) or len(tables)<index:return None
 rows=tables[index-1]
 if not isinstance(rows,list) or not 2<=len(rows)<=8 or not all(isinstance(row,list) and 2<=len(row)<=6 and all(isinstance(v,str) and len(v)<=80 for v in row) for row in rows) or any(len(row)!=len(rows[0]) for row in rows):return None
 out=io.StringIO();writer=csv.writer(out,delimiter=";",lineterminator="\r\n",quoting=csv.QUOTE_ALL)
 for row in rows:
  clean=[]
  for raw in row:
   v=" ".join(raw.split())
   lead=v
   while lead and (lead[0].isspace() or unicodedata.category(lead[0])[0] in ("C","Z")):lead=lead[1:]
   if lead.startswith(("=","+","-","@")):v="'"+v
   clean.append(v)
  writer.writerow(clean)
 return "\ufeff"+out.getvalue()
