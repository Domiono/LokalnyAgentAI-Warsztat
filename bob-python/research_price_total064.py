"""Calculate a hypothetical subscription total from explicitly quoted monthly rates."""
import re
from decimal import Decimal
from natural_chat import fold
import public_web,research_pair062 as pair,research_audit059 as audit
HOLD="Nie mam jednoznacznej ceny miesięcznej z poprzednich odczytów. Najpierw zapytaj o cenę jednego publicznego programu."
AMBIG="Odczyty zawierają niejednoznaczne lub różne ceny miesięczne. Nie wybieram jednej kwoty ani nie przeliczam jej."
AMOUNT=re.compile(r"(?<![0-9.,+\-])([0-9]{1,7}(?:[.,][0-9]{1,2})?)\s*(pln|zl|eur|usd)\s*(?:/\s*(?:miesiac|mies\.?|month|mo\.?\b)|(?:na|za|per)\s+(?:miesiac|month)|miesiecznie|monthly)(?!\w)")
CURRENCY=re.compile(r"(?<!\w)(?:pln|zl|eur|usd)(?!\w)|[$€£]")
AMBIGUOUS=re.compile(r"\b(?:od|from|starting|up to|do|not|nie|instead|zamiast|excluding|without|bez|discount|promotion|promo|rabat\w*|promoc\w*|trial|probn\w*|first|pierwsz\w*|tier|per user|per seat|za uzytkownika|na uzytkownika|rocznie|annual\w*|year\w*|lub|or)\b|\d\s*[-–—]\s*\d|\d\s+\d")
def request(text):
 if not isinstance(text,str) or len(text)>120:return None
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if re.fullmatch(r"(?:a )?ile (?:to )?(?:bedzie )?(?:kosztowac )?(?:rocznie|za rok|przez rok)",t):return 12
 m=re.fullmatch(r"(?:a )?ile (?:to )?(?:bedzie )?(?:kosztowac )?(?:za|przez) ([1-9][0-9]?) mies(?:iecy|iace|iac)",t)
 return int(m[1]) if m and int(m[1])<=36 else None
def extract(q):
 t=" ".join(fold(q).split())
 if AMBIGUOUS.search(t) or len(CURRENCY.findall(t))!=1:return None
 m=list(AMOUNT.finditer(t))
 if len(m)!=1:return None
 value=Decimal(m[0][1].replace(",","."));currency={"zl":"PLN"}.get(m[0][2],m[0][2].upper())
 return (value,currency) if value>0 else None
def answer(a,months):
 try:
  if not isinstance(a,dict) or a.get("kind")!="research" or a.get("adaptive_criterion064")!="price":return HOLD
  topic=a["research_topic061"]
  if not pair.safe(topic):return HOLD
  urls,rows=a["sources"],a["read_sources"]
  if not 1<=len(urls)==len(rows)<=2:return HOLD
  values={};uncertain=False
  for i,(u,row) in enumerate(zip(urls,rows),1):
   if row.get("url")!=u:return HOLD
   public_web.validate(u)
   quoted=audit.quoted(row)
   if not quoted:return HOLD
   if "price_context069" in row and row["price_context069"] is not False:return AMBIG
   for q in quoted:
    if not pair.words(topic)<=pair.words(q):return HOLD
    v=extract(q)
    if v:values.setdefault(v,set()).add(i)
    else:uncertain=True
  if not values:return AMBIG if uncertain else HOLD
  if uncertain or len(values)!=1:return AMBIG
  (price,currency),ids=next(iter(values.items()))
  return f"{topic}: odczytana cena {price:.2f} {currency} miesięcznie ({', '.join(f'[S{i}]' for i in sorted(ids))}). Jeśli stawka pozostanie stała przez {months} mies., suma wyniesie {price*months:.2f} {currency}. To obliczenie z zachowanych cytatów, nie potwierdzona oferta roczna; bez przeliczania walut, dodatkowych opłat i zmian ceny."
 except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError):return HOLD
