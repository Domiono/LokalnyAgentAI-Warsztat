"""Host-only exact context dependency. Never an authorization or model output field."""
from dataclasses import dataclass
from context_window059 import fit,LIMIT_MESSAGE,COUNT_MESSAGE
from conversation_failure070 import TextResponseInvalid

MESSAGE=("Nie przekazałem pytania do modelu, bo potrzebuje poprzedniego tekstu lub wyniku w pełnej postaci. "
         "Podaj krótszy fragment i ponów pytanie albo zadaj samodzielne pytanie.")

def _pairs(rows):
    if not isinstance(rows,(list,tuple)):raise TextResponseInvalid(MESSAGE)
    result=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!={'role','content'} or row['role'] not in ('user','assistant') or not isinstance(row['content'],str) or not row['content']:
            raise TextResponseInvalid(MESSAGE)
        result.append((row['role'],row['content']))
    return tuple(result)

@dataclass(frozen=True)
class RequiredContext:
    rows:tuple
    def __post_init__(self):
        if (type(self.rows) is not tuple or not 3<=len(self.rows)<=12
                or any(type(pair) is not tuple or len(pair)!=2 or pair[0] not in ('user','assistant')
                       or not isinstance(pair[1],str) or not pair[1] for pair in self.rows)
                or self.rows[0][0]!='user' or self.rows[-2][0]!='assistant' or self.rows[-1][0]!='user'
                or sum(len(text) for _,text in self.rows)>32000):raise TextResponseInvalid(MESSAGE)
    @classmethod
    def from_host(cls,rows):
        # Trusted caller selects the explicit dependent current request and exact
        # prior evidence already authorized for this local prompt. No history search.
        pairs=_pairs(rows)
        if not 3<=len(pairs)<=12 or pairs[0][0]!='user' or pairs[-1][0]!='user' or pairs[-2][0]!='assistant':
            raise TextResponseInvalid(MESSAGE)
        if sum(len(text) for _,text in pairs)>32000:raise TextResponseInvalid(MESSAGE)
        return cls(pairs)
    def check(self,body):
        rows=body.get('messages') if isinstance(body,dict) else None
        if not isinstance(rows,list) or len(rows)<len(self.rows) or _pairs(rows[-len(self.rows):])!=self.rows:
            raise TextResponseInvalid(MESSAGE)

def bounded(body,capacity,counter,required=None):
    if required is None:return fit(body,capacity,counter)
    if type(required) is not RequiredContext or type(capacity) is not int or not 1024<=capacity<=32768:
        raise TextResponseInvalid(MESSAGE)
    required.check(body)
    try:out=fit(body,capacity,counter)
    except ValueError as exc:
        if str(exc) in (LIMIT_MESSAGE,COUNT_MESSAGE):raise TextResponseInvalid(MESSAGE) from exc
        raise
    required.check(out)
    return out
