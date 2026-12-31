"""Durable receipt for a user-authorized new local PNG; never executes a write.
The host independently authorizes exact input/output, generates bytes, checks
scope, and publishes exclusively. This module owns only one bounded receipt
in existing local storage. Recovery observes existing bytes; never creates,
overwrites, deletes, retries a write, or treats a receipt as authorization.
"""
import json,re,uuid,unicodedata
from goal_contract068 import canonical,digest
from program_adapters import clean_part
from personal_memory import sensitive
from project_read import scrub
KEY='local_artifact_receipt068'
MAX_SIZE=8*1024*1024
FIELDS={'goal_sha','project','plan_sha','source','source_sha','output','output_sha','size','width','height'}
OBS_FIELDS=FIELDS-{'goal_sha','plan_sha'}
PHASES={'prepared','writing','verified','blocked'}
REASONS={'','cancelled_before_write','output_unconfirmed'}
def _hex(x,n=64):return isinstance(x,str) and re.fullmatch('[a-f0-9]{'+str(n)+'}',x) is not None
def _path(p):
    if not isinstance(p,str) or not 1<=len(p)<=200 or not p.lower().endswith('.png') or '\\' in p or ':' in p or any(ord(c)<32 or ord(c)==127 for c in p) or sensitive(p) or scrub(p)!=p:return False
    parts=p.split('/');return len(parts)<=8 and all(clean_part(part) and part==part.rstrip(' .') and not re.fullmatch(r'(?i)(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?',part) for part in parts)
def _norm(p):return unicodedata.normalize('NFC',p).casefold()
def validate_spec(s):
    if not isinstance(s,dict) or set(s)!=FIELDS|{'spec_sha'}:raise ValueError('receipt spec fields')
    if not all(_hex(s[k]) for k in ('goal_sha','project','plan_sha','source_sha','output_sha','spec_sha')):raise ValueError('receipt digest')
    if not _path(s['source']) or not _path(s['output']) or _norm(s['source'])==_norm(s['output']):raise ValueError('new separate artifact required')
    if type(s['size']) is not int or not 33<=s['size']<=MAX_SIZE or any(type(s[k]) is not int or not 16<=s[k]<=1024 for k in ('width','height')):raise ValueError('bounded artifact')
    if digest({k:s[k] for k in FIELDS})!=s['spec_sha']:raise ValueError('receipt spec mismatch')
    return s

def spec(goal_sha,project,plan_sha,source,source_sha,output,output_sha,size,width,height):
    s=dict(goal_sha=goal_sha,project=project,plan_sha=plan_sha,source=source,source_sha=source_sha,output=output,output_sha=output_sha,size=size,width=width,height=height);s['spec_sha']=digest(s);return validate_spec(s)

class ChatStore:
    def __init__(self,chat):self.db=chat.db
    def load(self):
        x=self.db.execute('SELECT value FROM chat_options WHERE name=?',(KEY,)).fetchone();return None if x is None else x[0]
    def save(self,raw):
        with self.db:self.db.execute('INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)',(KEY,raw))
    def clear(self):
        with self.db:self.db.execute('DELETE FROM chat_options WHERE name=?',(KEY,))
    def cas(self,expected,raw):
        # Cross-process atomic claim on the existing SQLite row. No second
        # desktop session can both acquire the same prepared receipt.
        with self.db:
            if expected is None:
                c=self.db.execute('INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)',(KEY,raw))
            elif raw is None:
                c=self.db.execute('DELETE FROM chat_options WHERE name=? AND value=?',(KEY,expected))
            else:
                c=self.db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(raw,KEY,expected))
            return c.rowcount==1

def load(store):
    raw=store.load()
    if raw is None:return None
    if not isinstance(raw,str) or len(raw.encode())>4096:raise ValueError('receipt size')
    row=json.loads(raw)
    if not isinstance(row,dict) or set(row)!={'id','spec','phase','reason','recovered'} or not _hex(row['id'],32) or not isinstance(row['phase'],str) or row['phase'] not in PHASES or not isinstance(row['reason'],str) or row['reason'] not in REASONS or type(row['recovered']) is not bool:raise ValueError('receipt state')
    validate_spec(row['spec'])
    if (row['phase']=='blocked')!=(row['reason']!='') or row['recovered'] and row['phase']!='verified':raise ValueError('receipt transition')
    return row

def _save(store,row,expected):
    raw=canonical(row)
    if len(raw.encode())>4096:raise ValueError('receipt limit')
    if store.cas(expected,raw) is not True:raise ValueError("receipt changed; no output action")
    return row

def _current(store,s):
    validate_spec(s);r=load(store)
    if r is None or r['spec']!=s:raise ValueError('exact receipt required')
    return r

def prepare(store,s):
    validate_spec(s);old=load(store)
    if old is not None and (old['phase']!='verified' or old['spec']==s or _norm(old['spec']['output'])==_norm(s['output'])):raise ValueError('existing receipt; inspect or discard explicitly, no new write')
    return _save(store,dict(id=uuid.uuid4().hex,spec=json.loads(canonical(s)),phase='prepared',reason='',recovered=False),None if old is None else canonical(old))

def begin_write(store,s):
    r=_current(store,s)
    if r['phase']!='prepared':raise ValueError('not prepared; no duplicate write')
    prior=canonical(r);r['phase']='writing';return _save(store,r,prior)

def verify(store,s,observe,recovery=False):
    """Observe host-verified current input and existing output; never write files.

    observe must perform exact scoped readback and independent PNG verification,
    return exact OBS_FIELDS or raise. Only a writing/verified receipt qualifies.
    Caller must use the same immutable authorized spec; recovery does not give
    permission to recreate an absent or partial output. A matching recovery
    proves present bytes equal expectation, not who created the file.
    """
    r=_current(store,s)
    if type(recovery) is not bool or r['phase'] not in ('writing','verified') or r['phase']=='verified' and not recovery:raise ValueError('no eligible receipt')
    prior=canonical(r);expected={k:r['spec'][k] for k in OBS_FIELDS}
    try:
        got=observe()
        ok=isinstance(got,dict) and set(got)==OBS_FIELDS and all(type(got[k]) is type(v) and got[k]==v for k,v in expected.items())
    except Exception:ok=False
    if not ok:r.update(phase='blocked',reason='output_unconfirmed',recovered=False);return _save(store,r,prior)
    if r['phase']=='verified':
        if store.load()!=prior:raise ValueError('receipt changed')
        return r  # exact previous receipt, no rewrite
    r.update(phase='verified',reason='',recovered=recovery);return _save(store,r,prior)

def cancel(store,s):
    r=_current(store,s)
    if r['phase']=='prepared':
        prior=canonical(r);r.update(phase='blocked',reason='cancelled_before_write',recovered=False);return _save(store,r,prior)
    return r  # once marked writing, existence is uncertain; preserve receipt

def discard(store,s):
    r=_current(store,s)
    if not store.cas(canonical(r),None):raise ValueError('receipt changed')  # exact explicit discard only
