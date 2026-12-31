"""Conservative arithmetic on actual physical measurements from prior matrix cells."""
import re
from decimal import Decimal
from natural_chat import fold
import public_web,research_pair062 as pair,research_audit059
HOLD="Nie potwierdziłem dwóch jednoznacznych, porównywalnych wartości w zgodnych jednostkach. Nie zgaduję różnicy."
METRICS={
 "masa":(r"masa|masy|masa|waga|wagi|weight",r"kg|g"),
 "dlugosc":(r"dlugosc|dlugosci|length",r"mm|cm|m"),
 "wysokosc":(r"wysokosc|wysokosci|height",r"mm|cm|m"),
 "szerokosc":(r"szerokosc|szerokosci|width",r"mm|cm|m"),
 "moc":(r"moc|mocy|power",r"kw|w"),
 "czas":(r"czas|czasu|duration",r"sekund|sekundy|s|minut|minuty|min|godzin|godziny|h"),
}
# Exact factors in canonical dimension units; no currencies, data sizes,
# temperatures or inferred units. Decimal math avoids floating-point rounding.
FACTORS={
 "masa":("kg",{"kg":"1","g":"0.001"}),
 "dlugosc":("m",{"m":"1","cm":"0.01","mm":"0.001"}),
 "wysokosc":("m",{"m":"1","cm":"0.01","mm":"0.001"}),
 "szerokosc":("m",{"m":"1","cm":"0.01","mm":"0.001"}),
 "moc":("kW",{"kw":"1","w":"0.001"}),
 "czas":("s",{"s":"1","sekund":"1","sekundy":"1","min":"60","minut":"60","minuty":"60","h":"3600","godzin":"3600","godziny":"3600"}),
}
def convert(value,unit,name):
 base,factors=FACTORS[name]
 return value*Decimal(factors[unit]),base
def unit_label(unit):return {"kw":"kW","w":"W"}.get(unit,unit)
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
 match=list(re.finditer(r"\b(?:"+aliases+r")\s*(?:(?:wynosi|to|is|of)\s*)?[:=]?\s*("+NUM+r")\s*("+units+r")\b",t))
 if len(match)!=1:return None
 hit=match[0];n,u=hit.groups()
 from research_checks059 import modified
 if modified(t[:hit.start(1)]) or t[hit.end():].lstrip().startswith(("/","⁄","∕","·","*","^","²","³")):return None
 if name=="moc" and (len(text.strip())!=len(t) or text.strip()[hit.start(2):hit.end(2)]!=unit_label(u)):return None
 value=Decimal(n.replace(",","."));return (value,u) if 0<value<=Decimal(9999999) else None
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
  fmt=lambda n:format(n.normalize(),"f")
  xu,yu=unit_label(u),unit_label(v)
  left,right,unit=x,y,xu
  conversion=""
  if u!=v:
   left,unit=convert(x,u,name);right,other=convert(y,v,name)
   if unit!=other:return HOLD
   conversion=f"Przeliczenie dokładne: {fmt(x)} {xu} = {fmt(left)} {unit}; {fmt(y)} {yu} = {fmt(right)} {unit}.\n"
  label={"dlugosc":"długość","wysokosc":"wysokość","szerokosc":"szerokość"}.get(name,name)
  return f"{topics[0]}: {fmt(x)} {xu} [S{s1}]\n{topics[1]}: {fmt(y)} {yu} [S{s2}]\n"+conversion+f"Różnica ({label}): {fmt(abs(left-right))} {unit}. "+(topics[0 if left>right else 1]+" ma większą wartość." if left!=right else "Wartości są równe.")+"\nTo obliczenie z zapisanych cytatów, nie pomiar ani ocena przewagi."
 except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError):return HOLD
