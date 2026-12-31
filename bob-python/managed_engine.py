"""One loopback llama.cpp process at a time; temporary verified coding profile.
Used by the single-threaded localhost GUI only. No implicit downloads or cloud.
"""
import contextlib,hashlib,http.client,os,secrets,socket,subprocess,time
from pathlib import Path
from model_profiles import PROFILES,estimated_ram,available_windows_ram
from agent import LocalModel
import engine_diagnostic059
class ManagedEngine:
    text_available=True
    managed_coder=True
    def __init__(self,engine,preferred,threads=4,*,ram=available_windows_ram,spawn=subprocess.Popen,health=None,client=LocalModel,logdir=None):
        self.engine=Path(engine).resolve(strict=True)
        self.preferred=Path(preferred).resolve(strict=True)
        self.coder=self.preferred.parent/PROFILES["7"].filename
        self.compact_coder=self.preferred.parent/PROFILES["code4"].filename
        self.threads=max(1,min(8,threads));self.ram=ram;self.spawn=spawn;self.client_factory=client
        self.health=health or self._health
        self.proc=None;self.client=None;self.active=None;self.logdir=Path(logdir or Path.cwd())
        self.warning=None
        self.use_serial=0
        self._mark(self.preferred)
    @staticmethod
    def _mode(path):
        if path.name=="qwen3-4b-chat.gguf":return "qwen3_chat_preview"
        if path.name in ("bielik-15b-chat.gguf","bielik-45b-chat.gguf","bielik-45b-q4-chat.gguf"):return "bielik_chat_preview"
        return None
    def _mark(self,path):
        mode=self._mode(path)
        if mode:os.environ["LOCAL_AGENT_MODEL_MODE"]=mode
        else:os.environ.pop("LOCAL_AGENT_MODEL_MODE",None)
    def _health(self,port,key):
        conn=http.client.HTTPConnection("127.0.0.1",port,timeout=1.5)
        try:
            conn.request("GET","/health",headers={"Authorization":"Bearer "+key})
            return conn.getresponse().status==200
        except (OSError,http.client.HTTPException):return False
        finally:conn.close()
    def _check_ram(self,path):
        free=self.ram()
        if free is None or free<estimated_ram(path.stat().st_size):
            raise ValueError("Nie potwierdziłem wystarczającego wolnego RAM-u dla "+path.name+". Zamknij inne aplikacje i spróbuj ponownie.")
    def _verify_coder(self):
        profile=PROFILES["code4"] if self.compact_coder.is_file() else PROFILES["7"];path=self.compact_coder if profile==PROFILES["code4"] else self.coder
        if not path.is_file() or path.is_symlink() or path.resolve().parent!=self.preferred.parent:
            raise ValueError("Brakuje modelu kodowania Qwen3 4B lub Qwen Coder 7B. Przy następnym uruchomieniu wybierz dodatkowe pobranie (2,50 lub 4,68 GB). Nic nie pobrałem.")
        if path.stat().st_size!=profile.size:raise ValueError("Plik modelu kodowania jest niekompletny. Nic nie uruchomiłem.")
        h=hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda:f.read(1024**2),b""):h.update(chunk)
        if h.hexdigest()!=profile.sha:raise ValueError("Model kodowania nie przeszedł kontroli SHA-256.")
        return path
    def stop(self):
        from structured_context066 import deactivate
        deactivate(self)
        self.client=None;self.active=None
        p=self.proc
        if p is None:
            os.environ.pop("LOCAL_AGENT_API_KEY",None);return
        if p.poll() is None:
            p.terminate()
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill()
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:raise ValueError("Poprzedni silnik nie zakończył pracy. Nie uruchamiam drugiego.")
        if p.poll() is None:raise ValueError("Poprzedni silnik nadal działa.")
        if self.proc is p:self.proc=None
        os.environ.pop("LOCAL_AGENT_API_KEY",None)
    def start(self,path,*,check_ram=True,cancelled=None):
        def checkpoint():
            if cancelled is not None and cancelled():raise InterruptedError("Przerwano ładowanie modelu.")
        if self.proc is not None:self.stop()
        checkpoint()
        if check_ram:self._check_ram(path)
        with socket.socket() as sock:sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        key=secrets.token_urlsafe(32)
        os.environ["LOCAL_AGENT_API_KEY"]=key;self._mark(path)
        compact=path.name=="bielik-45b-q4-chat.gguf"
        command=[str(self.engine),"-m",str(path),"--host","127.0.0.1","--port",str(port),"-c","2048" if compact else "3072" if path.name in (PROFILES["7"].filename,PROFILES["code4"].filename) else "4096","-t",str(self.threads),"--parallel","1","--jinja","--no-ui","--api-key",key]
        if self._mode(path) or path.name==PROFILES["code4"].filename:command.extend(["--reasoning","off"])
        if path.name in (PROFILES["7"].filename,PROFILES["code4"].filename):command.extend(["-b","128","-ub","128","-ngl","0"])
        if compact:command.extend(["-b","128","-ub","128","-ngl","0","--chat-template-file",str(Path(__file__).with_name("bielik-chatml.jinja"))])
        try:
            checkpoint()
            with (self.logdir/"local-agent-engine.log").open("w",encoding="utf-8") as log:
                self.proc=self.spawn(command,stdout=log,stderr=subprocess.STDOUT)
            from startup_pressure066 import StartupPressure
            pressure=StartupPressure()
            def sample_pressure():
                try:available=self.ram()
                except (ValueError,OSError):available=None
                return pressure.observe(available)
            for _ in range(120):
                checkpoint()
                if self.proc.poll() is not None:
                    hint=engine_diagnostic059.hint(self.logdir/"local-agent-engine.log")
                    raise ValueError("Silnik zakończył działanie. "+hint)
                low=sample_pressure()
                if self.health(port,key):
                    if low:
                        # If ready coincides with the first low reading, wait
                        # briefly for corroboration before exposing inference.
                        for _ in range(8):checkpoint();time.sleep(.1)
                        checkpoint();sample_pressure()
                    if self.proc.poll() is not None:raise ValueError("Silnik zakończył działanie podczas ładowania.")
                    break
                # Preserve the old health poll cadence but react during its wait.
                if cancelled is None:time.sleep(1)
                else:
                    for _ in range(10):checkpoint();time.sleep(.1)
            else:raise ValueError("Przekroczony czas ładowania modelu.")
            checkpoint()
            self.client=self.client_factory(port)
            if type(self.client) is LocalModel:
                self.client.managed_context=int(command[command.index("-c")+1])
                from structured_context066 import activate
                activate(self,port,key,self.client.managed_context)
                self.client.managed_writer_grammar=(path.name==PROFILES["bielik15"].filename and
                                                    path.stat().st_size==PROFILES["bielik15"].size)
            self.active=path
        except BaseException:
            self.stop()
            raise
    def ensure(self,*,cancelled=None):
        if self.client is None or self.proc is None or self.proc.poll() is not None:
            if cancelled is None:self.start(self.preferred)
            else:self.start(self.preferred,cancelled=cancelled)
        self.use_serial+=1
        return self.client
    def is_ready(self):
        return bool(self.proc is not None and self.proc.poll() is None and self.client is not None)
    def __getattr__(self,name):
        if name not in ("url","model","write_text","complete","edit_file","edit_group"):raise AttributeError(name)
        return getattr(self.ensure(),name)
    @contextlib.contextmanager
    def coding(self):
        if not self._mode(self.preferred):raise ValueError("Wybrano już profil poza trybem rozmowy.")
        path=self._verify_coder() # before stopping the conversation or changing any state
        self.warning=None
        try:
            self.stop()
            self.start(path)
            yield self.client
        finally:
            # Even a failed coder start restores the preferred profile marker.
            try:self.stop()
            except (ValueError,OSError) as exc:self.warning=str(exc)
            self._mark(self.preferred)
            # Restore the selected profile, not a second resident model.
            # Reviewing a proposed patch and offline tools need no LLM. A normal
            # chat call will load the preferred model via ensure() if needed.
            if self.proc is None:
                self.warning="Profil rozmowy przywrócony. Model uruchomię przy następnym pytaniu, które go wymaga."
