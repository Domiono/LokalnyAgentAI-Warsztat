"""Protect full structured requests in a managed local llama.cpp slot.

Unlike ordinary chat history, code/data and tool results are indivisible.
Do not shorten them or let the server context-shift. Scope the guard to the
one actual managed endpoint, not external APIs or externally started engines.
"""
from urllib.parse import urlsplit
from context_window059 import tokens
import http.client

LIMIT=("Pełne dane zadania i miejsce na odpowiedź nie mieszczą się w oknie modelu. "
       "Podziel pracę na mniejsze pliki lub etapy. Nie wysłałem uciętego kodu.")
COUNT=("Nie potwierdziłem długości danych w lokalnym silniku. "
       "Spróbuj ponownie lub wybierz mniejszy zakres. Nie wysłałem uciętego kodu.")
INCOMPLETE=("Lokalny model nie potwierdził zakończenia pełnej odpowiedzi. "
            "Nie przyjmuję niepełnego wyniku. Spróbuj mniejszego zakresu.")
RESERVE=48
_active=None

def activate(owner,port,key,capacity):
    global _active
    _active=(owner,port,key,capacity)

def deactivate(owner):
    global _active
    if _active is not None and _active[0] is owner:
        _active=None

def guard(url,headers,body):
    """Return whether the reply needs the structured completion gate."""
    if not isinstance(body,dict) or not any(k in body for k in ("response_format","tools","tool_choice")):
        return False
    if _active is None:return False
    _,port,key,capacity=_active
    u=urlsplit(url)
    if (u.scheme!="http" or u.hostname!="127.0.0.1" or u.port!=port or u.path!="/v1/chat/completions"
         or (headers or {}).get("Authorization")!="Bearer "+key):
        return False
    prepare(body,capacity,lambda request:tokens(port,key,request))
    return True

def prepare(body,capacity,counter):
    nout=body.get("max_tokens")
    if type(nout) is not int or nout<=0 or nout+RESERVE>=capacity:
        raise ValueError(LIMIT)
    try:
        # Exact tokenization of the full unchanged request with the engine's
        # active chat template. No heuristic can undercount a code payload.
        count=counter(body)
    except (ValueError,OSError,http.client.HTTPException,RecursionError,TypeError) as exc:
        raise ValueError(COUNT) from exc
    if type(count) is not int or not 1<=count<=1_000_000:
        raise ValueError(COUNT)
    if count+nout+RESERVE>capacity:
        raise ValueError(LIMIT)

def verify(response):
    choices=response.get("choices") if isinstance(response,dict) else None
    if not isinstance(choices,list) or len(choices)!=1 or not isinstance(choices[0],dict) or choices[0].get("finish_reason") not in ("stop","tool_calls"):
        raise ValueError(INCOMPLETE)
    return response
