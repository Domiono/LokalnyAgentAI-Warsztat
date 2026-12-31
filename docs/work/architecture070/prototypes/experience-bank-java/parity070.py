"""Actual Python and Java same synthetic project/controller, ephemeral keys only."""
import os,tempfile,subprocess,json,io,struct,wave
from pathlib import Path
import goal_contract068 as c
import controller070 as d
from auth070 import Auth
from fixtures070 import state,setup,READ,CRIT
from bank070 import Bank,TeachApproval,bind,role_shape,digest_raw
from test_bank070 import other_files,READ2,CRIT2
HERE=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
    work=Path(td);root=work/'project';root.mkdir();original=setup(root);original.update(other_files(root));st,mem=state(root)
    ck,bk=os.urandom(32),os.urandom(32);auth=Auth(ck);store=d.Store(st.chat,auth);bank=Bank(st.chat,auth,bk,clock=lambda:1000000)
    one=bind(st.chat,READ,CRIT,host_read_authorized=True);two=bind(st.chat,READ2,CRIT2,host_read_authorized=True)
    for i,b in enumerate((one,two),1):
        (work/f'plan{i}.json').write_text(c.canonical(b.plan),encoding='utf-8');(work/f'catalog{i}.json').write_text(c.canonical(d.catalog(b.registry)),encoding='utf-8')
    for n,key in [('host-checkpoint-key',ck),('host-bank-key',bk)]:
        fd=os.open(work/n,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(key)
    first=d.run(one.plan,one.registry,store,expected=one.plan);raw=store.load()
    rid=bank.teach(one,raw,TeachApproval(one.plan['contract']['project'],one.plan['execution_sha'],digest_raw(raw)));assert rid
    br=bank._raw();preview=bank.preview(two);assert preview
    buff=io.BytesIO()
    with wave.open(buff,'wb') as w:w.setparams((2,2,22050,4,'NONE','not compressed'));w.writeframes(struct.pack('<hhhhhhhh',0,1,-1,0,1,-1,0,1))
    new=buff.getvalue();(work/'new-stereo.wav').write_bytes(new);(root/'Stereo.wav').write_bytes(new)
    second=d.run(two.plan,two.registry,store,expected=two.plan)
    assert '22050 Hz' in second['steps'][0]['result']['message']
    golden={'role':role_shape(one),'checkpoint':raw,'receipt':rid,'bank':br,'preview_bank_sha':preview.bank_sha,'fresh_second':second}
    (work/'golden.json').write_text(c.canonical(golden),encoding='utf-8')
    for n,data in original.items():(root/n).write_bytes(data)
    mem.db.close()
    process=subprocess.run(['java','-cp',str(HERE/'classes'),'pl.localagent.ai.TestExperienceBank070',str(work)],capture_output=True,text=True,timeout=40)
    assert process.returncode==0,(process.stdout,process.stderr)
    print(process.stdout,end='')
    assert (root/'Stereo.wav').read_bytes()==new
    assert (root/'Logo.png').read_bytes()==original['Logo.png'] and (root/'Banner.png').read_bytes()==original['Banner.png']
    print('PASS exact ephemeral-key Python/Java parity and original unrelated source bytes')
