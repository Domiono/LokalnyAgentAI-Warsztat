"""Actual SQLite/controller + JVM equivalent viewmodel; synthetic only."""
import os,tempfile,subprocess
from pathlib import Path
from fixtures070 import state,setup,READ,CRIT
from test_bank070 import other_files,READ2,CRIT2
from bank070 import Bank,bind,MAX_AGE,verify_current_sources
from auth070 import Auth
import controller070 as d,goal_contract068 as c
from experience_ui070 import ExperienceUI
HERE=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
    work=Path(td);root=work/'project';root.mkdir();original=setup(root);original.update(other_files(root));st,mem=state(root)
    ck,bk=os.urandom(32),os.urandom(32);auth=Auth(ck);store=d.Store(st.chat,auth);clock=[1000000];probes=[0]
    def fresh(b,r):probes[0]+=1;return verify_current_sources(b,r)
    bank=Bank(st.chat,auth,bk,clock=lambda:clock[0],fresh=fresh)
    one=bind(st.chat,READ,CRIT,host_read_authorized=True);two=bind(st.chat,READ2,CRIT2,host_read_authorized=True)
    for i,b in enumerate((one,two),1):
        (work/f'plan{i}.json').write_text(c.canonical(b.plan),encoding='utf-8');(work/f'catalog{i}.json').write_text(c.canonical(d.catalog(b.registry)),encoding='utf-8')
    for n,key in [('host-checkpoint-key',ck),('host-bank-key',bk)]:
        fd=os.open(work/n,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(key)
    # Legacy data remains unrelated, untouched by this bank.
    mem.add("legacy synthetic task","legacy synthetic lesson")
    old_lessons=st.chat.db.execute("SELECT * FROM lessons").fetchall()
    st.chat.db.execute("INSERT INTO chat_options(name,value) VALUES(?,?)",("existing_setting","legacy synthetic bytes"));st.chat.db.commit()
    assert ExperienceUI(bank).list()=={"state":"disabled","rows":[]}
    ui=ExperienceUI(bank,enabled=True);assert ui.list()=={"state":"ready","rows":[]}
    result=d.run(one.plan,one.registry,store,expected=one.plan);raw=store.load()
    offer=ui.offer(one,raw);assert offer=={"state":"confirm","reads":3,"checks":3,"retention_days":30}
    assert probes[0]==0 and bank._raw() is None
    assert ui.learn(confirmed=False) is None and ui.learn(confirmed=True) is None
    assert ui.offer(one,raw)==offer;ui.list();assert ui.learn(confirmed=True) is None
    assert ui.offer(one,raw)==offer
    rid=ui.learn(confirmed=True);assert rid and probes[0]==1
    assert ui.learn(confirmed=True) is None
    initial=ui.list();assert initial["rows"][0]["status"]=="active"
    # Altering DTO cannot operate on another row; no raw metadata exposed.
    assert not ui.manage('0'*64,'delete',confirmed=True)
    assert ui.list()==initial and not ui.manage(rid,'revoke',confirmed=False)
    clock[0]=999999;assert ui.list()["rows"][0]["status"]=="clock";clock[0]=1000000+MAX_AGE
    expired=ui.list();assert expired["rows"][0]["status"]=="expired";clock[0]=1000000
    assert ui.list()==initial
    foreign_root=work/'foreign';foreign_root.mkdir();other_files(foreign_root)
    foreign,fm=state(foreign_root);foreign_bank=Bank(foreign.chat,auth,bk,clock=lambda:clock[0])
    # Actual same sealed bank bytes in a different project, never disclose row.
    foreign_bank._save(None,bank._load()[1]);other=ExperienceUI(foreign_bank,enabled=True)
    assert other.list()=={"state":"ready","rows":[]} and not other.manage(rid,'delete',confirmed=True)
    fm.db.close()
    lost=ExperienceUI(Bank(st.chat,Auth(os.urandom(32)),bk),enabled=True)
    assert lost.list()=={"state":"unavailable","rows":[]} and not lost.manage(rid,'delete',confirmed=True)
    assert lost.offer(one,raw) is None
    assert ExperienceUI(None,enabled=True).list()["state"]=="unavailable"
    snapshot=ui.list()
    assert bank.revoke(rid,host_clear_authorized=True)
    assert not ui.manage(rid,'delete',confirmed=True) # stale snapshot
    revoked=ui.list();assert revoked["rows"][0]["status"]=="revoked"
    assert ui.manage(rid,'delete',confirmed=True)
    assert ui.list()=={"state":"ready","rows":[]} and bank.preview(two) is None
    assert st.chat.db.execute("SELECT value FROM chat_options WHERE name=?",("existing_setting",)).fetchone()[0]=="legacy synthetic bytes"
    assert st.chat.db.execute("SELECT * FROM lessons").fetchall()==old_lessons
    assert all((root/n).read_bytes()==v for n,v in original.items())
    # Changed actual source after consent; no lesson saved.
    assert ui.offer(one,raw)==offer
    (root/'Mono.wav').write_bytes(b'invalid')
    assert ui.learn(confirmed=True) is None and ui.list()["rows"]==[]
    (root/'Mono.wav').write_bytes(original['Mono.wav'])
    (work/'golden-ui.json').write_text(c.canonical({"offer":offer,"initial":initial,"expired":expired,"revoked":revoked}),encoding='utf-8')
    assert probes[0]==2
    mem.db.close()
    print("PASS Python actual SQLite / fresh controller: consent, stale source, scope/key loss, exact expiry, revoke/CAS/delete, old data intact")
    cp=os.pathsep.join((str(HERE/'classes'),str(HERE.parent/'experience-bank-java/classes')))
    run=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestExperienceUi070',str(work)],capture_output=True,text=True,timeout=40)
    assert run.returncode==0,(run.stdout,run.stderr)
    print(run.stdout,end='')
    assert all((root/n).read_bytes()==v for n,v in original.items())
