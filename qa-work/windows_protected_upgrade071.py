"""Inert synthetic native Windows direct 70->71, actual DPAPI only."""
import os,sys,sqlite3,tempfile,json,hashlib
from pathlib import Path
from contextlib import closing
from test_native_methods_windows070 import seed,server,bankrow,wav
from test_native_methods_http070 import prepare,run
from test_gui_browser070 import api,stop

def snap(db,private):
    with closing(sqlite3.connect(db)) as c:
        rows=c.execute("SELECT name,value FROM chat_options WHERE name IN ('local_goal_pilot_active070_HOLD','local_goal_pilot_opt_in070') OR name GLOB 'local_goal_pilot070_*' ORDER BY name").fetchall()
    assert len(rows)==3 and dict(rows)['local_goal_pilot_opt_in070']=='enabled'
    assert bankrow(db) is None
    keys=[]
    for name in ('read-pilot.sqlite','experience.sqlite'):
        with closing(sqlite3.connect(private/name)) as c:
            phase,blob=c.execute('SELECT phase,envelope FROM key_state WHERE id=1').fetchone()
            assert phase=='enabled' and isinstance(blob,bytes)
            keys.append(hashlib.sha256(blob).hexdigest())
    assert keys[0]!=keys[1]
    bank=bankrow(private/'experience.sqlite')[0]
    return rows,keys,bank

def main():
    assert sys.platform=='win32' and os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
    assert not os.getenv('BOB_METHOD_QA_LINUX')
    old,new=(Path(x).resolve(strict=True) for x in sys.argv[1:])
    assert old!=new
    one=('Glos.wav','Widok.png','Rejestr.csv');two=('Echo.wav','Kadr.png','Wiersze.csv')
    with tempfile.TemporaryDirectory() as td:
        w=Path(td).resolve(strict=True);root=w/'project';root.mkdir();app=w/'app';app.mkdir();orig=seed(root);db=w/'chat.sqlite'
        private=app/'LocalAgentAI'/'private-agent070'
        # Exact source and executable selected independently by reviewed workflow.
        def start(source):
            os.environ['PYTHONPATH']=os.pathsep.join((str(source/'bob-python'),str(source/'qa-work')))
            os.environ['HOME']=str(app);os.environ['USERPROFILE']=str(app)
            os.environ['PYTHONDONTWRITEBYTECODE']='1'
            old_cwd=Path.cwd()
            try:
                os.chdir(w)
                return server(root,db,app,None,False)
            finally:os.chdir(old_cwd)
        p,url=start(old)
        try:
            assert api(url,'pilot070_read_status',{})==(200,{'enabled':False,'retained':False})
            assert api(url,'experience070_status',{})==(200,{'state':'disabled'})
            assert api(url,'pilot070_read_enable',{'confirmation':True})==(200,{'enabled':True})
            r=run(url,prepare(url,one));assert 'Warunki: 3 spełnionych, 0 niespełnionych.' in r['answer']
            assert api(url,'experience070_enable',{'confirmation':True})==(200,{'enabled':True,'state':'enabled'})
            code,m=api(url,'experience070_offer',{});assert code==200 and m['state']=='confirm'
            code,x=api(url,'experience070_learn',{'challenge':m['challenge'],'confirmation':True})
            assert code==200 and x['receipt_id'];rid=x['receipt_id']
            before=snap(db,private);assert all(n not in before[2] for n in orig)
        finally:stop(p)
        p,url=start(new)
        try:
            assert api(url,'pilot070_read_status',{})==(200,{'enabled':True,'retained':True})
            code,r2=api(url,'pilot070_read_progress',{});assert code==200
            assert r2=={k:r[k] for k in r2} and r2['status']=='verified' and r2['verified_count']==6
            assert api(url,'experience070_status',{})==(200,{'state':'enabled'})
            code,m=api(url,'experience070_list',{});assert code==200 and any(x['id']==rid and x['status']=='active' for x in m['rows'])
            assert snap(db,private)==before
            second=prepare(url,two)
            code,m=api(url,'experience070_suggest',{});assert code==200 and m['state']=='advisory_only' and m['receipt_id']==rid
            assert bankrow(private/'experience.sqlite')[0]==before[2]
            orig['Echo.wav']=wav(22050,2);(root/'Echo.wav').write_bytes(orig['Echo.wav'])
            r3=run(url,second);assert '22050 Hz' in r3['answer'] and 'Warunki: 1 spełnionych, 2 niespełnionych.' in r3['answer']
            assert {f.name:f.read_bytes() for f in root.iterdir()}==orig
            assert snap(db,private)[1:]==before[1:] # no key regeneration or automatic teach
        finally:stop(p)
        print('PASS native Windows DPAPI direct 70->71: retained signed old receipt, active method, unchanged envelopes and bank, advisory fresh read after update')
if __name__=='__main__':main()
