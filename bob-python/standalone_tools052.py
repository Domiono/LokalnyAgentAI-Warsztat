"""Trusted offline HTML forms, no inference, no remote assets, create-only proposal."""
import re
from natural_chat import fold
from pathlib import Path
from agent import UNBOUND
TEMPLATES={
"calculator":"""<!doctype html>
<html lang="pl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kalkulator</title><style>body{font:18px system-ui;background:#17191d;color:#eee;max-width:480px;margin:2rem auto;padding:1rem}label{display:block;margin:1rem 0}input,select,button{box-sizing:border-box;font:inherit;width:100%;padding:.6rem}output{display:block;margin:1rem 0;padding:1rem;background:#343840}</style>
<h1>Kalkulator</h1><label>Liczba A<input id="a" type="number" step="any"></label><label>Działanie<select id="op"><option value="+">Dodaj</option><option value="-">Odejmij</option><option value="*">Pomnóż</option><option value="/">Podziel</option></select></label><label>Liczba B<input id="b" type="number" step="any"></label><button id="go">Oblicz</button><output id="result" aria-live="polite">Podaj liczby.</output>
<script>'use strict';const by=id=>document.getElementById(id);by('go').onclick=()=>{const a=by('a').valueAsNumber,b=by('b').valueAsNumber,op=by('op').value;let r;if(!Number.isFinite(a)||!Number.isFinite(b)){by('result').textContent='Podaj poprawne liczby.';return;}if(op==='/'&&b===0){by('result').textContent='Nie można dzielić przez zero.';return;}if(op==='+')r=a+b;else if(op==='-')r=a-b;else if(op==='*')r=a*b;else if(op==='/')r=a/b;else return;by('result').textContent=Number.isFinite(r)?String(r):'Wynik przekracza zakres.';};</script></html>
""",
"length":"""<!doctype html>
<html lang="pl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Konwerter długości</title><style>body{font:18px system-ui;background:#17191d;color:#eee;max-width:480px;margin:2rem auto;padding:1rem}label{display:block;margin:1rem 0}input,select,button{box-sizing:border-box;font:inherit;width:100%;padding:.6rem}output{display:block;margin:1rem 0;padding:1rem;background:#343840}</style>
<h1>Konwerter długości</h1><label>Wartość<input id="a" type="number" step="any"></label><label>Z<select id="from"><option>m</option><option>cm</option><option>mm</option><option>km</option></select></label><label>Na<select id="to"><option>m</option><option>cm</option><option>mm</option><option>km</option></select></label><button id="go">Przelicz</button><output id="result" aria-live="polite">Podaj wartość.</output>
<script>'use strict';const by=id=>document.getElementById(id),units={m:1,cm:.01,mm:.001,km:1000};by('go').onclick=()=>{const n=by('a').valueAsNumber,f=units[by('from').value],t=units[by('to').value];if(!Number.isFinite(n)||!f||!t){by('result').textContent='Podaj poprawną wartość.';return;}const r=n*f/t;by('result').textContent=Number.isFinite(r)?String(Number(r.toPrecision(12)))+' '+by('to').value:'Wynik przekracza zakres.';};</script></html>
"""}
def requested(text):
 m=re.fullmatch(r"(?iu)(?:utwórz|utworz|zrób|zrob|stwórz|stworz)\s+(?:prosty\s+)?(kalkulator|konwerter długości|konwerter dlugosci)\s+(?:html\s+)?w\s+pliku\s+([A-Za-z0-9_-]{1,60}\.html)[.!?]?",text.strip())
 if not m:return None
 return ("calculator" if fold(m[1])=="kalkulator" else "length",m[2])
def prepare(w,req):
 kind,path=req
 if w.path(path).exists():raise ValueError("Plik już istnieje. Podaj nową nazwę, nie nadpisuję go.")
 return w.propose(path,TEMPLATES[kind],expected=None)
