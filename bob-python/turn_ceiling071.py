"""Trusted per-turn ceiling for observed providers. No authorization grant.

Nested scopes only reduce permissions. Host token ingress selects mode; never
parse model text, history or provider data as the ceiling. ContextVar is
worker-local; do not spawn an unbound worker for this scoped turn.
"""
from contextvars import ContextVar
from contextlib import contextmanager
from enum import Enum
from urllib.parse import urlsplit
import urllib.request

class Effect(Enum):
 PUBLIC_READ='public_read'
 REMOTE='remote'
 LOCAL_INFERENCE='local_inference'
class Mode(Enum):
 LEGACY='legacy'
 LOCAL_ONLY='local_only'
_ALLOWED={Mode.LEGACY:frozenset(Effect),Mode.LOCAL_ONLY:frozenset({Effect.LOCAL_INFERENCE})}
_ceiling=ContextVar('trusted_turn_ceiling071',default=_ALLOWED[Mode.LEGACY])
_endpoint=ContextVar('trusted_local_model_endpoint071',default=None)
MESSAGE='Tryb lokalny tej wiadomości: nie wysyłam publicznych ani zdalnych zapytań.'
class Blocked(ValueError):pass

def parse(value):
 # Exact trusted host field; absent means legacy only at ingress.
 if type(value) is not str:raise ValueError('Nieprawidłowy zakres wiadomości.')
 try:return Mode(value)
 except ValueError:raise ValueError('Nieprawidłowy zakres wiadomości.') from None
def permits(effect):
 if not isinstance(effect,Effect):raise ValueError('Nieznany skutek.')
 return effect in _ceiling.get()
def require(effect):
 if not permits(effect):raise Blocked(MESSAGE)
@contextmanager
def scope(mode):
 if not isinstance(mode,Mode):raise ValueError('Nieprawidłowy zakres wiadomości.')
 token=_ceiling.set(_ceiling.get() & _ALLOWED[mode])
 try:yield
 finally:_ceiling.reset(token)
def run(chat,data,**callbacks):
 if not isinstance(data,dict):raise ValueError('Nieprawidłowa wiadomość.')
 mode=parse(data['network_ceiling071']) if 'network_ceiling071' in data else Mode.LEGACY
 with scope(mode):
  effective=Mode.LEGACY if permits(Effect.PUBLIC_READ) and permits(Effect.REMOTE) else Mode.LOCAL_ONLY
  out=chat.send(data.get('text',''),**callbacks)
  return {**out,"network_ceiling071":effective.value}
def local_inference_url(url):
 # Exact configured literal loopback HTTP endpoint only. No localhost DNS,
 # userinfo, proxy, env redirect or URL fragment. Reject malformed ports.
 try:
  u=urlsplit(url)
  return u.scheme=='http' and u.hostname=='127.0.0.1' and u.netloc=='127.0.0.1:'+str(u.port) and 1<=u.port<=65535 and u.path in ('/v1/chat/completions','/tokenize','/apply-template','/health') and not u.query and not u.fragment
 except (ValueError,TypeError,AttributeError):return False
@contextmanager
def model_endpoint(url):
 # Called only by trusted LocalModel methods, not by the model's output.
 if not local_inference_url(url) or urlsplit(url).path!='/v1/chat/completions':raise Blocked(MESSAGE)
 active=_endpoint.get()
 if active is not None and active!=url:raise Blocked(MESSAGE)
 token=_endpoint.set(url)
 try:yield
 finally:_endpoint.reset(token)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise Blocked('Tryb lokalny: przekierowanie modelu zostało zablokowane.')
def open_json(req,timeout):
 if permits(Effect.REMOTE):return urllib.request.urlopen(req,timeout=timeout)
 require(Effect.LOCAL_INFERENCE)
 if not local_inference_url(req.full_url) or req.full_url!=_endpoint.get():raise Blocked(MESSAGE)
 # No ambient proxy; never follow redirects from local model endpoint.
 return urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=timeout)
