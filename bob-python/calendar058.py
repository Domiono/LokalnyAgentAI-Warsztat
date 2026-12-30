"""Deterministic Gregorian calendar arithmetic (no model, time zone or network)."""
import re
from datetime import date,timedelta
from natural_chat import fold
D=r'(?:\d{4}-\d{2}-\d{2}|\d{1,2}\.\d{1,2}\.\d{4})'
DAYS=('poniedziałek','wtorek','środa','czwartek','piątek','sobota','niedziela')
def parse(s):
 if '.' in s:
  d,m,y=map(int,s.split('.'));return date(y,m,d)
 return date.fromisoformat(s)
def run(text):
 if not isinstance(text,str) or len(text)>200:return None
 t=re.sub(r'\s+',' ',fold(text)).rstrip(' ?!')
 m=re.fullmatch(r'(?:ile dni (?:od|miedzy)|oblicz liczbe dni od) ('+D+r') (?:do|a|i) ('+D+r')',t)
 if m:
  try:
   a,b=map(parse,m.groups());n=(b-a).days
   return f'Od {a.isoformat()} do {b.isoformat()}: {n} dni. Różnica dat (bez doliczania dnia początkowego).'+(' Data końcowa jest wcześniejsza.' if n<0 else '')
  except ValueError:return 'Nieprawidłowa data kalendarzowa.'
 m=re.fullmatch(r'(?:jaki dzien tygodnia(?: przypada)?|w jaki dzien tygodnia przypada) ('+D+r')',t)
 if m:
  try:
   a=parse(m[1]);return f'{a.isoformat()} to {DAYS[a.weekday()]}.'
  except ValueError:return 'Nieprawidłowa data kalendarzowa.'
 m=re.fullmatch(r'(?:jaka data|jaka bedzie data) (\d{1,6}) (?:dni|dzien) (po|przed) ('+D+r')',t)
 if m:
  try:
   n=int(m[1]);a=parse(m[3]);b=a+timedelta(days=n if m[2]=='po' else -n)
   return f'{n} dni {m[2]} {a.isoformat()}: {b.isoformat()} ({DAYS[b.weekday()]}).'
  except (ValueError,OverflowError):return 'Nieprawidłowa data lub wynik poza zakresem kalendarza.'
 return None
