"""Conservative arithmetic on actual physical measurements from prior matrix cells."""
import re
from decimal import Decimal
from natural_chat import fold
import public_web,research_pair062 as pair,research_audit059
HOLD="Nie potwierdziłem dwóch jednoznacznych, porównywalnych wartości z tą samą jednostką. Nie zgaduję różnicy."
METRICS={
 "masa":(r"masa|masy|masa|waga|wagi|weight",r"kg|g"),
 "dlugosc":(r"dlugosc|dlugosci|length",r"mm|cm|m"),
 "wysokosc":(r"wysokosc|wysokosci|height",r"mm|cm|m"),
 "szerokosc":(r"szerokosc|szerokosci|width",r"mm|cm|m"),
 "moc":(r"moc|mocy|power",r"kw|w"),
 "czas":(r"czas|czasu|duration",r"sekund|sekundy|s|minut|minuty|min|godzin|godziny|h"),
}
AMBIG=re.compile(r"\b(?:od|do|okolo|ok|approx|approximately|roughly|from|up to|nie|not|lub|or|bez|without|zamiast|minimum|maximum|minimaln\w*|maksymaln\w*|netto|brutto|zalecan\w*|szacowan\w*|szacun\w*|wazyl\w*|wczesniej)\b|\d\s*[-–—]\s*\d")
NUM=r"(?<![\w.,+-])[0-9]{1,7}(?:[.,][0-9]{1,3})?(?![\w.,])"
def metric(value):
 t=fold(value).strip()
 for name,(aliases,_) in METRICS.items():
  if re.fullmatch(aliases,t):return name
def request(text,a):
 if not isinstance(text,str) or not isinstance(a,dict) or not a.get("natural_matrix066"):return None
 t=fold(text).strip().rstrip(" .!?")
 if t in ("ktory jest lzejszy i o ile","ktory jest ciezszy i o ile","o ile roznia sie masa","jaka jest roznica masy"):return "masa"
 m=re.fullmatch(r"(?:jaka jest roznica|o ile roznia sie|porownaj wartosci) (.+)",t)
 return metric(m[1]) if m else None
def extract(text,name):
 t=fold(text);aliases,units=METRICS[name]
 if AMBIG.search(t) or len(re.findall(NUM,t))!=1:return None
 match=re.findall(r"\b(?:"+aliases+r")\s*(?:(?:wynosi|to|is|of)\s*)?[:=]?\s*("+NUM+r")\s*("+units+r")\b",t)
 if len(match)!=1:return None
 n,u=match[0];value=Decimal(n.replace(",","."));return (value,u) if 0<value<=Decimal(9999999) else None
def answer(a,name):
 try:
  cells=a["natural_matrix066"];urls=a["sources"];rows=a["read_sources"]
  if not isinstance(cells,list) or not 1<=len(cells)<=4 or not 1<=len(rows)==len(urls)<=4:return HOLD
  selected=[cell for cell in cells if metric(cell.get("criterion",""))==name]
  if len(selected)!=2 or any(not pair.safe(c.get("topic")) for c in selected):return HOLD
  topics=[c["topic"] for c in selected]
  if fold(topics[0])==fold(topics[1]):return HOLD
  result=[]
  for i,c in enumerate(selected):
   sid=c.get("source")
   if type(sid)!=int or not 1<=sid<=len(rows):return HOLD
   row=rows[sid-1];url=urls[sid-1]
   if row.get("url")!=url:return HOLD
   public_web.validate(url);values=set()
   for v in research_audit059.quoted(row):
    w=pair.words(v)
    if not pair.words(topics[i])<=w or pair.words(topics[1-i])<=w:continue
    value=extract(v,name)
    if value:values.add(value)
    elif re.search(r"\b(?:"+METRICS[name][0]+r")\b",fold(v)):return HOLD
   if len(values)!=1:return HOLD
   value,u=next(iter(values));result.append((value,u,sid))
  (x,u,s1),(y,v,s2)=result
  if u!=v:return HOLD
  fmt=lambda n:format(n.normalize(),"f")
  unit={"kw":"kW","w":"W"}.get(u,u)
  label={"dlugosc":"długość","wysokosc":"wysokość","szerokosc":"szerokość"}.get(name,name)
  return f"{topics[0]}: {fmt(x)} {unit} [S{s1}]\n{topics[1]}: {fmt(y)} {unit} [S{s2}]\nRóżnica ({label}): {fmt(abs(x-y))} {unit}. "+(topics[0 if x>y else 1]+" ma większą wartość." if x!=y else "Wartości są równe.")+"\nTo obliczenie z zapisanych cytatów, nie pomiar ani ocena przewagi. Nie przeliczam różnych jednostek."
 except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError):return HOLD
