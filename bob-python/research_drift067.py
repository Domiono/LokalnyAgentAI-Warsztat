"""One exact same-address fresh read, literal citation drift against original indexed evidence."""
import re,http.client
from natural_chat import fold
import public_web,research_audit059,research_refresh054,research_checks059,capture_time053,research_stop059
HOLD="Najpierw wykonaj publiczny research i wskaż odczytane źródło, np. „Co zmieniło się w źródle S2?”."
def request(text):
 if not isinstance(text,str) or len(text)>120:return None
 m=re.fullmatch(r"(?:co zmienilo sie w|co sie zmienilo w|sprawdz co sie zmienilo w) zrodle s([1-9])",fold(text.strip()).rstrip(" .!?"))
 return int(m[1]) if m else None
def report(old,body,index):
 old=research_audit059.quoted(old)
 after=list(dict.fromkeys(v for v in body if isinstance(v,str) and 30<=len(v)<=350))[:300]
 if not old or not after:return None
 out=[];counts=[0,0,0]
 for v in old:
  if v in after:
   counts[0]+=1;out.append("• Nadal dosłownie obecny: „"+v+"”");continue
  val=research_checks059._measure(v) if research_checks059._quote(v) else None
  candidates=[(x,m) for x in after if research_checks059._quote(x) and (m:=research_checks059._measure(x)) is not None and val and val[0]==m[0]]
  if val and len(candidates)==1 and sum(1 for x in old if research_checks059._quote(x) and (m:=research_checks059._measure(x)) is not None and m[0]==val[0])==1 and val[1]!=candidates[0][1][1]:
   counts[1]+=1;out.extend(["• Ten sam opis poza wartością: "+val[2]+" → "+candidates[0][1][2]+".","  Przed: „"+v+"”","  Teraz: „"+candidates[0][0]+"”"])
  else:
   counts[2]+=1;out.append("• Nie odnalazłem dosłownie w nowym odczycie: „"+v+"”")
 return "Zachowane cytaty: nadal obecne "+str(counts[0])+", rozpoznana zmiana wartości "+str(counts[1])+", nierozstrzygnięte "+str(counts[2])+".\n"+"\n".join(out)
def run(a,index,progress=None,preview=None):
 old=research_refresh054.target(a,index)
 if not old or not research_audit059.quoted(old):return HOLD,a
 research_stop059.begin();research_stop059.check()
 if progress:progress("Porównuję poprzedni cytat z jednym nowym odczytem…")
 try:
  page=public_web.read_url(old["url"]);research_stop059.check()
  if page["url"]!=old["url"]:raise ValueError("Zmiana adresu")
  body=[v for v in (page.get("evidence") or page.get("paragraphs",[])) if v!=page.get("title") and v not in page.get("headings",[])]
  result=report(old,body,index)
  if result is None:raise ValueError("Brak tekstu")
 except (ValueError,TypeError,KeyError,OSError,TimeoutError,http.client.HTTPException):
  return "Nie potwierdziłem świeżego odczytu tego samego adresu. Poprzednie źródła zachowane.",a
 if preview:preview({"url":old["url"],"title":page.get("title") or "Ponowny odczyt","text":"Porównanie z wcześniejszym odczytem [S%d]."%index})
 now=capture_time053.now_ms()
 text=f"Porównuję cytaty [S{index}] z nowym odczytem tego samego adresu: {old['url']}.\nPoprzedni: "+capture_time053.label(old)+"\nNowy: "+capture_time053.label({"read_at_epoch_ms":now})+"\n"+result+"\nTo zmiana w ograniczonych odczytach, nie dowód zmiany całej strony. Poprzednie zestawienie i jego numery S pozostają bez zmian."
 return text,a
