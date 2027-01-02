"""Independent native evidence assertion; never calls candidate comparator."""
import hashlib,json,re
import fixture076 as F
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def compare_marker(c):
 if c["id"]=="body-unit":return "W ostatnim zestawieniu nie ma obu wskazanych źródeł."
 if not c["expected"]:return "Nie znalazłem jednoznacznie odpowiadających sobie komórek"
 return "Różne zadeklarowane wartości:" if c["expected"][0][-1]=="different_values" else "Ta sama zadeklarowana wartość:"
def validate(c,initial,a,answer,after):
 expected_sources=F.urls(c)[1:] if c["id"]=="body-unit" else F.urls(c)
 assert a["sources"]==expected_sources and a["read_sources"]==after["read_sources"] and after["sources"]==expected_sources
 for i,row in enumerate(a["read_sources"],1):
  slot=F.urls(c).index(row["url"]);tables=c["left" if slot==0 else "right"];cap=row["table_capture"]
  assert cap["tables"]==tables and cap["header_scope075"]==[1] and cap["limited"] is False and cap["skipped"]==0 and row["table_rows069"] is True and row["citation_indexes"]==[]
  proof=a["source_synthesis068"]["table_rows069"]
  for m in [x for x in proof if x["source"]==i]:
   table=tables[m["table"]-1];assert m["header_digest075"]==digest(table[0]) and m["cell_digest"]==digest(table[m["row"]-1]) and m["unit_columns075"]
  assert any(x["source"]==i for x in proof) and "Jawne nagłówki kolumn" in initial
 if not c["expected"]:
  assert any(len(t)>2 for side in ("left","right") for t in c[side])
  assert not re.search(r"(?:Różne zadeklarowane wartości|Ta sama zadeklarowana wartość):",answer)
  assert compare_marker(c) in answer
  return []
 out=[]
 for label,left,right,state in c["expected"]:
  marker=("Różne zadeklarowane wartości" if state=="different_values" else "Ta sama zadeklarowana wartość")+": „"+label+"”."
  assert marker in answer
  lines=[]
  for i,val in enumerate((left,right),1):
   table=c["left" if i==1 else "right"][0];col=table[0].index(label)+1;row=next(k+1 for k,x in enumerate(table) if k and x[col-1]==val)
   line=f"[S{i}] Tabela 1, wiersz {row}, kolumna {col}: „{val}”"
   assert line in answer and F.urls(c)[i-1] in answer and "2027-06-" in answer
   assert "Jednostka z jawnego nagłówka kolumny:" in answer
   lines.append(line)
  out.append({"label":label,"state":state,"lines":lines})
 assert len(out)==len(c["expected"])
 return out
