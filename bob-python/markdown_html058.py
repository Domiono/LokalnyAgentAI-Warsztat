"""Convert a bounded Markdown subset to a separate printable static HTML file."""
import html,re,os
from program_adapters import safe_path
LIMIT=80000;OUT=512*1024
HEAD='<!doctype html>\n<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><title>Dokument</title><style>body{font:16px/1.6 system-ui,sans-serif;max-width:48rem;margin:2rem auto;padding:0 1rem;color:#17212a}h1,h2,h3{line-height:1.2}pre{white-space:pre-wrap;background:#f1f3f5;padding:1rem}li{margin:.25rem 0}@media print{body{margin:0;max-width:none;padding:0}}</style></head><body>\n'
def request(text):
 m=re.fullmatch(r'(?iu)(?:zamień|zamien|przekształć|przeksztalc|przekonwertuj|konwertuj)\s+(?:Markdown\s+)?([A-Za-z0-9_./-]{1,160}\.md)\s+(?:do|na)\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.html)[?!]?',text.strip())
 return m.groups() if m else None
def convert(raw):
 if not raw or len(raw)>LIMIT:raise ValueError('limit')
 text=raw.decode('utf-8-sig','strict')
 if any(ord(x)<32 and x not in '\n\r\t' or ord(x)==127 for x in text) or '-----BEGIN ' in text and 'PRIVATE KEY-----' in text:raise ValueError('invalid')
 text=text.replace('\r\n','\n').replace('\r','\n');lines=text.split('\n')
 if len(lines)>5000:raise ValueError('line cap')
 out=[HEAD];block=None;paragraph=[];code=[];fence=False
 def flush():
  nonlocal block
  if paragraph:out.append('<p>'+html.escape(' '.join(paragraph),quote=True)+'</p>\n');paragraph.clear()
  if block:out.append('</'+block+'>\n');block=None
 for line in lines:
  if fence:
   if re.fullmatch(r'```\s*',line):out.append('<pre><code>'+html.escape('\n'.join(code),quote=True)+'</code></pre>\n');code.clear();fence=False
   else:code.append(line)
   continue
  if re.fullmatch(r'```[A-Za-z0-9_+-]{0,20}\s*',line):flush();fence=True;continue
  if not line.strip():flush();continue
  heading=re.fullmatch(r'(#{1,6})\s+(.+)',line)
  if heading:
   flush();tag='h'+str(len(heading[1]));out.append('<'+tag+'>'+html.escape(heading[2],quote=True)+'</'+tag+'>\n');continue
  li=re.fullmatch(r'([-+*]|[0-9]{1,6}\.)\s+(.+)',line)
  if li:
   tag='ol' if li[1].endswith('.') else 'ul'
   if block!=tag:flush();block=tag;out.append('<'+tag+'>\n')
   out.append('<li>'+html.escape(li[2],quote=True)+'</li>\n');continue
  if block:flush()
  paragraph.append(line.strip())
 if fence:raise ValueError('unclosed fence')
 flush();out.append('</body></html>\n');data=''.join(out).encode('utf-8')
 if len(data)>OUT:raise ValueError('output cap')
 return data
def run(w,req):
 src=safe_path(w.root,req[0],{'.md'});dest=safe_path(w.root,req[1],{'.html'},must_exist=False)
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('too many files')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 with src.open('rb') as f:data=convert(f.read(LIMIT+1))
 with dest.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=data:raise OSError('verification')
 return f'Zapisano osobny dokument HTML {req[1]} do podglądu i druku. Nagłówki, akapity, listy i bloki kodu; pozostały Markdown jako tekst. Bez aktywnego HTML, sieci i zmian oryginału.'
