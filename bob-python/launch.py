"""Start llama.cpp and the agent with an ephemeral loopback API key."""
import argparse, os, secrets, socket, subprocess, sys, time, urllib.request
from pathlib import Path

def managed_gui_state(manager,project,memory_path,network=False):
    from gui import State
    from agent import Workspace,Memory
    from geometry_gui070 import configure_packaged_windows_geometry
    state=State(Workspace(project),Memory(memory_path),manager,network)
    configure_packaged_windows_geometry(state)
    return state

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--engine",required=True)
    p.add_argument("--model",required=True)
    p.add_argument("--project",required=True)
    p.add_argument("--github",action="store_true")
    p.add_argument("--gui",action="store_true")
    p.add_argument("--threads",type=int,default=4)
    p.add_argument("--qwen3-chat-preview",action="store_true")
    a=p.parse_args()
    engine=Path(a.engine).resolve(strict=True); model=Path(a.model).resolve(strict=True)
    project=Path(a.project).resolve(strict=True)
    if not engine.is_file() or not model.is_file() or not project.is_dir():raise SystemExit("Sprawdź ścieżki.")
    # Only the distributed, pinned llama.cpp binary and known profiles.
    # Manual launch with an external engine or unknown model is unchanged.
    from model_profiles import PROFILES
    bundled_engine=Path(__file__).resolve().parent/"llama"/"llama-server.exe"
    bounded_prompt_archive=engine==bundled_engine and model.name in {p.filename for p in PROFILES.values()}

    if a.gui and model.name in ("qwen3-4b-chat.gguf","bielik-15b-chat.gguf","bielik-45b-chat.gguf","bielik-45b-q4-chat.gguf"):
        from managed_engine import ManagedEngine
        from gui import serve,State
        from agent import Workspace,Memory
        manager=ManagedEngine(engine,model,a.threads,bounded_prompt_archive=bounded_prompt_archive)
        try:
            print("Bob gotowy do zadań lokalnych. Model rozmowy uruchomi się na żądanie.",flush=True)
            # Do not block opening the UI on a multi-gigabyte model. Project
            # tools, calculators, imports and browser work without text inference;
            # ensure() still applies the full RAM/startup checks when needed.
            state=managed_gui_state(manager,project,str(Path.home()/".local-agent-memory.sqlite"),a.github)
            return serve(state)
        finally:manager.stop()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0)); port=sock.getsockname()[1]
    key=secrets.token_urlsafe(32)
    env={**os.environ,"LOCAL_AGENT_API_KEY":key}
    env.pop("LOCAL_AGENT_MODEL_MODE",None)
    qwen3=a.qwen3_chat_preview or model.name=="qwen3-4b-chat.gguf"
    compact=model.name=="bielik-45b-q4-chat.gguf"
    bielik=compact or model.name in ("bielik-15b-chat.gguf", "bielik-45b-chat.gguf")
    preview=qwen3 or bielik
    if bielik:env["LOCAL_AGENT_MODEL_MODE"]="bielik_chat_preview"
    elif qwen3:env["LOCAL_AGENT_MODEL_MODE"]="qwen3_chat_preview"
    # The key authenticates only the temporary local listener; no cloud API.
    command=[str(engine),"-m",str(model),"--host","127.0.0.1","--port",str(port),"-c","2048" if compact else "3072" if model.name=="qwen-coder-7b.gguf" else "4096","-t",str(max(1,min(8,a.threads))),"--parallel","1","--jinja","--no-ui","--api-key",key]
    # Same memory-safe one-slot policy for known bundled profiles.
    # An explicitly supplied unrecognized external engine/model keeps its options.
    if bounded_prompt_archive:command.extend(["--cache-ram","0"])
    if preview:command.extend(["--reasoning","off"])
    if model.name=="qwen-coder-7b.gguf":command.extend(["-b","128","-ub","128","-ngl","0"])
    if compact:command.extend(["-b","128","-ub","128","-ngl","0","--chat-template-file",str(Path(__file__).with_name("bielik-chatml.jinja"))])
    log=Path.cwd()/"local-agent-engine.log"
    with log.open("w",encoding="utf-8") as out:
        server=subprocess.Popen(command,stdout=out,stderr=subprocess.STDOUT)
        try:
            print("Ładowanie modelu lokalnego...",flush=True)
            for _ in range(120):
                if server.poll() is not None: raise RuntimeError("Silnik zakończył działanie. Sprawdź log silnika.")
                try:
                    req=urllib.request.Request(f"http://127.0.0.1:{port}/health",headers={"Authorization":"Bearer "+key})
                    with urllib.request.urlopen(req,timeout=1) as r:
                        if r.status==200:break
                except OSError:time.sleep(1)
            else: raise RuntimeError("Przekroczony czas ładowania modelu.")
            agent=[sys.executable,str(Path(__file__).with_name("gui.py" if a.gui else "agent.py")),"--project",str(project),"--port",str(port)]
            if a.github:agent.append("--github")
            return subprocess.call(agent,env=env)
        finally:
            server.terminate()
            try:server.wait(timeout=5)
            except subprocess.TimeoutExpired:server.kill();server.wait()
if __name__=="__main__":raise SystemExit(main())
