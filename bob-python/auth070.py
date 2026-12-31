"""Rebuilt host-only checkpoint authenticator, research HOLD."""
import json,hmac,hashlib
import goal_contract068 as c
MAX=49152
FORMAT='bob-checkpoint-auth/1'
def pairs(items):
    o={}
    for k,v in items:
        if k in o:raise ValueError('duplicate key')
        o[k]=v
    return o
def no_const(_):raise ValueError('nonfinite JSON')
class Auth:
    def __init__(self,key,domain=b'BobAI/dependency-checkpoint070/1\0'):
        if type(key) is not bytes or len(key)!=32:raise ValueError('host key required')
        self._key=key;self._domain=domain
    def tag(self,unsigned):return hmac.new(self._key,self._domain+c.canonical(unsigned).encode(),hashlib.sha256).hexdigest()
    def seal(self,row):
        if not isinstance(row,dict):raise ValueError('payload')
        p={'format':FORMAT,'payload':row};raw=c.canonical({**p,'mac':self.tag(p)})
        if len(raw.encode())>MAX:raise ValueError('checkpoint cap')
        return raw
    def open(self,raw):
        try:
            if not isinstance(raw,str) or len(raw.encode())>MAX:raise ValueError('bounds')
            e=json.loads(raw,object_pairs_hook=pairs,parse_constant=no_const)
            if set(e)!={'format','payload','mac'} or e['format']!=FORMAT or not isinstance(e['payload'],dict) or not isinstance(e['mac'],str):raise ValueError('envelope')
            if not hmac.compare_digest(e['mac'],self.tag({'format':FORMAT,'payload':e['payload']})):raise ValueError('MAC')
            return e['payload']
        except (ValueError,TypeError,KeyError,UnicodeError,RecursionError) as err:raise ValueError('unauthenticated checkpoint') from err
