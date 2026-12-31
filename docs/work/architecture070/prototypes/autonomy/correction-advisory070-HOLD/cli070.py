"""Actual local synthetic host CLI choice flow (not Bob native UI).
Host commands use explicit text/control channels, no model ability to choose.
"""
import sys,json,os
from pathlib import Path
from auth070 import Auth
from fixtures070 import state
from live_goal070 import Live,DOMAIN,ticket
from correction070 import DOMAIN as CORR_DOMAIN
from bridge070 import Bridge,DOMAIN as CH_DOMAIN
from advisory070 import Advisor
def run(root,db,keyfile):
    raw=Path(keyfile).read_bytes();assert len(raw)==96
    st,mem=state(Path(root),db);live=Live(st.chat,Auth(raw[:32],DOMAIN));bridge=Bridge(live,Auth(raw[32:64],CH_DOMAIN),Auth(raw[64:],CORR_DOMAIN),Advisor())
    if live.load()[1] is None:live.start('Pokaż różnice tekstowe plików Stary.txt i Nowy.txt','wynik.txt')
    print(json.dumps({'kind':'ready','ticket':ticket(live.load()[1]),'control':{'id':'cancel_output','label':'Anuluj zapis i pokaż różnice'}},ensure_ascii=False),flush=True)
    try:
        for line in sys.stdin:
            try:
                x=json.loads(line);kind=x.get('kind')
                if kind=='text' and set(x)=={'kind','id','text'}:r=bridge.ingest_text({'id':x['id'],'text':x['text']})
                elif kind=='choice' and set(x)=={'kind','challenge','choice','id'}:r=bridge.choose(x['challenge'],x['choice'],x['id'])
                elif kind=='direct_cancel' and set(x)=={'kind','ticket','id'}:r=bridge.direct_cancel(x['ticket'],x['id'])
                elif kind=='quit':break
                else:r={'kind':'held','text':'Nie potwierdziłem wyboru.'}
            except (ValueError,TypeError,KeyError):r={'kind':'held','text':'Nie potwierdziłem aktualnego wyboru.'}
            print(json.dumps(r,ensure_ascii=False),flush=True)
    finally:mem.db.close()
if __name__=='__main__':run(*sys.argv[1:])
