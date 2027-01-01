"""Locked synthetic public provider fault matrix. Real localhost HTTP, no live request."""
from dataclasses import dataclass
BODY=b'<html><body><a class="result__a" href="https://reference.example.org/guide">Public guide</a></body></html>'
WIKI=b'{"pages":[{"key":"Testowy_artykul","title":"Publiczny artykul","excerpt":"Tylko wynik, nie odczyt"}]}'
GITHUB=b'{"items":[{"private":false,"html_url":"https://github.com/example/public-example","full_name":"example/public-example","description":"Public synthetic repository"}]}'
@dataclass(frozen=True)
class Fault:
 id:str;status:int;headers:tuple;body:bytes;pause:bool=False

def length(raw):return ('Content-Length',str(len(raw)))
def html(*headers):return (('Content-Type','text/html'),)+headers
CASES=(
 Fault('complete',200,html(length(BODY)),BODY),
 Fault('truncated_length',200,html(('Content-Length',str(len(BODY)+50))),BODY),
 Fault('truncated_chunk_trailer',200,html(('Transfer-Encoding','chunked')),f'{len(BODY):x}\r\n'.encode()+BODY+b'\r\n0\r\n'),
 Fault('complete_chunk',200,html(('Transfer-Encoding','chunked')),f'{len(BODY):x}\r\n'.encode()+BODY+b'\r\n0\r\nX-End: yes\r\n\r\n'),
 Fault('duplicate_length',200,html(length(BODY),length(BODY)),BODY),
 Fault('conflicting_framing',200,html(length(BODY),('Transfer-Encoding','chunked')),f'{len(BODY):x}\r\n'.encode()+BODY+b'\r\n0\r\n\r\n'),
 Fault('redirect',302,html(('Location','https://html.duckduckgo.com/html/?q=Different'),('Content-Length','0')),b''),
 Fault('foreign_redirect',302,html(('Location','https://other.example.org/redirect'),('Content-Length','0')),b''),
 Fault('rate_limit',429,html(('Retry-After','120'),length(BODY)),BODY),
 Fault('timeout',200,html(length(BODY)),BODY,True),
 Fault('oversized',200,html(('Content-Length',str(1024*1024+1))),BODY),
 Fault('compressed',200,html(('Content-Encoding','gzip'),length(BODY)),BODY),
 Fault('wrong_mime',200,(('Content-Type','application/json'),length(BODY)),BODY),
 Fault('challenge',200,html(length(b'<form id="challenge-form">CAPTCHA</form>'+BODY)),b'<form id="challenge-form">CAPTCHA</form>'+BODY),
)
