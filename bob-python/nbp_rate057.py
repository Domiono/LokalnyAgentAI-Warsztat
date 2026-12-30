"""Public NBP table A published mid rate; amounts are converted locally."""
import re,json,time,datetime
from decimal import Decimal,ROUND_HALF_UP
import public_web
HOST='api.nbp.pl';CAP=16384;CACHE={}
CODES={'euro':'EUR','dolara':'USD','dolar':'USD','funta':'GBP','funt':'GBP'}
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz|jaki jest|ile wynosi)\s+kurs\s+(?:nbp\s+)?([A-Za-z]{3}|euro|dolara|dolar|funta|funt)(?:\s+nbp)?[?!]?',text.strip())
 if m:return (CODES.get(m[1].lower(),m[1].upper()),None)
 m=re.fullmatch(r'(?iu)przelicz\s+(\d{1,8}(?:[.,]\d{1,2})?)\s+([A-Za-z]{3}|euro)\s+na\s+pln\s+(?:według|wedlug)\s+nbp[?!]?',text.strip())
 return (CODES.get(m[2].lower(),m[2].upper()),m[1].replace(',','.')) if m else None
def url(code):return f'https://{HOST}/api/exchangerates/rates/a/{code.lower()}/?format=json'
def parse(raw,code):
 if len(raw)>CAP:raise ValueError('limit')
 obj=json.loads(raw,parse_float=Decimal,parse_int=Decimal)
 if obj.get('table')!='A' or obj.get('code')!=code or not isinstance(obj.get('rates'),list) or len(obj['rates'])!=1:raise ValueError('response')
 r=obj['rates'][0];mid=r.get('mid');day=r.get('effectiveDate');no=r.get('no')
 if not isinstance(mid,Decimal) or not mid.is_finite() or not (Decimal(0)<mid<=Decimal(1000000)) or mid.as_tuple().exponent<-8:raise ValueError('rate')
 if not isinstance(day,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',day) or str(datetime.date.fromisoformat(day))!=day:raise ValueError('date')
 if not isinstance(no,str) or not re.fullmatch(r'\d{1,4}/A/NBP/\d{4}',no):raise ValueError('table')
 return mid,day,no
def answer(code,amount,rate,cached):
 mid,day,no=rate
 out=f'NBP, tabela A: 1 {code} = {format(mid,"f")} PLN (kurs średni, data publikacji {day}, tabela {no}).'
 if amount is not None:
  n=Decimal(amount);total=(n*mid).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
  out+=f'\n{format(n,"f")} {code} ≈ {format(total,"f")} PLN (przeliczenie lokalne).'
 if cached:out+='\nZapisany odczyt, bez ponownego łączenia.'
 return out+'\nTo nie kurs transakcyjny kantoru ani banku. Źródło: '+url(code)
def run(code,amount):
 if not re.fullmatch(r'[A-Z]{3}',code) or (amount is not None and not re.fullmatch(r'\d{1,8}(?:\.\d{1,2})?',amount)):raise ValueError('request')
 prior=CACHE.get(code);now=time.monotonic()
 if prior and now-prior[0]<60:return answer(code,amount,prior[1],True),url(code)
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET',f'/api/exchangerates/rates/a/{code.lower()}/?format=json',headers={'Accept':'application/json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.57 public NBP rate'})
  r=conn.getresponse()
  if r.status==429:public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  rate=parse(r.read(CAP+1),code)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[code]=(time.monotonic(),rate);return answer(code,amount,rate,False),url(code)
 finally:conn.close()
