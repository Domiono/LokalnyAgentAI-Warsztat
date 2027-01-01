"""Actual GUI server + ManagedEngine default client, only subprocess is synthetic fake endpoint."""
import os,sys,json,subprocess,threading,time,_thread
from pathlib import Path
assert os.environ.get('BOB_TEST_ONLY')=='1'
root=Path(os.environ['BOB_QA_ROOT']).resolve()
assert (root/'qa-receipt-disposable').read_text()=='synthetic-only'
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'bob-python'))
from managed_engine import ManagedEngine
from agent import Workspace,Memory,LocalModel
import gui
exe=root/'test-cpu';model=root/'bielik-15b-chat.gguf'
for path,content in ((exe,b'fixture'),(model,b'synthetic model')):
    if not path.exists():path.write_bytes(content)
    assert path.read_bytes()==content
processes=[]
def spawn(cmd,**kwargs):
    assert all(p.poll() is not None for p in processes)
    assert cmd[cmd.index('--host')+1]=='127.0.0.1' and cmd[cmd.index('-c')+1]=='4096'
    p=subprocess.Popen([sys.executable,str(Path(__file__).with_name('required_context_fake_engine072.py')),cmd[cmd.index('--port')+1],cmd[cmd.index('--api-key')+1],cmd[cmd.index('-c')+1],str(root)],**kwargs)
    processes.append(p);return p
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,logdir=root,bounded_prompt_archive=True)
assert m.client_factory is LocalModel
done=threading.Event()
def stop_file():
    while not done.wait(.2):
        if (root/'stop.request').exists():_thread.interrupt_main();return
threading.Thread(target=stop_file,daemon=True).start()
try:
    gui.serve(gui.State(Workspace(root),Memory(str(root/'memory.sqlite')),m,False),no_browser=True)
finally:
    done.set();m.stop();assert all(p.poll() is not None for p in processes)
    assert model.read_bytes()==b'synthetic model'
    print('QA_MANAGED_CHILDREN_STOPPED',flush=True)
