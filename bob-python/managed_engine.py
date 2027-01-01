"""One loopback llama.cpp process at a time; temporary verified coding profile.
Used by the single-threaded localhost GUI only. No implicit downloads or cloud.
"""
import contextlib,hashlib,http.client,os,secrets,socket,subprocess,time
from pathlib import Path
from model_profiles import PROFILES,estimated_ram,available_windows_ram
from agent import LocalModel
import engine_diagnostic059
from conversation_failure070 import TextEngineUnavailable
class ManagedEngine:
    text_available=True
    managed_coder=True
    def __init__(self,engine,preferred,threads=4,*,ram=available_windows_ram,spawn=subprocess.Popen,health=None,client=LocalModel,logdir=None,startup_deadline=None,bounded_prompt_archive=False):
        self.engine=Path(engine).resolve(strict=True)
        self.preferred=Path(preferred).resolve(strict=True)
        self.coder=self.preferred.parent/PROFILES["7"].filename
        self.compact_coder=self.preferred.parent/PROFILES["code4"].filename
        self.light_coder=self.preferred.parent/PROFILES["3"].filename
        self.bounded_prompt_archive=bounded_prompt_archive is True
        self.threads=max(1,min(8,threads));self.ram=ram;self.spawn=spawn;self.client_factory=client
        self.health=health or self._health
        self._native_health=health is None
        from startup_deadline067 import StartupDeadline
        self.startup_deadline=startup_deadline or StartupDeadline
        self.proc=None;self.client=None;self.active=None;self._active_endpoint067=None;self.logdir=Path(logdir or Path.cwd())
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
    def _health(self,port,key,timeout=1.5):
        conn=http.client.HTTPConnection("127.0.0.1",port,timeout=timeout)
        try:
            conn.request("GET","/health",headers={"Authorization":"Bearer "+key})
            return conn.getresponse().status==200
        except (OSError,http.client.HTTPException):return False
        finally:conn.close()
    def _check_ram(self,path):
        free=self.ram()
        if free is None or free<estimated_ram(path.stat().st_size):
            raise TextEngineUnavailable("Nie potwierdziłem wystarczającego wolnego RAM-u dla "+path.name+". Zamknij inne aplikacje i spróbuj ponownie.")
    def _verify_coder(self,checkpoint=lambda:None):
        # Keep prior preference and validate a chosen file before stopping
        # chat. Only use the preinstalled 3B when no stronger file is present
        # (or after actual post-release RAM rules out the stronger one).
        if self.compact_coder.is_file():return self._verify_coding_file(PROFILES["code4"],self.compact_coder,checkpoint)
        if self.coder.is_file():return self._verify_coding_file(PROFILES["7"],self.coder,checkpoint)
        if self.light_coder.is_file():return self._verify_coding_file(PROFILES["3"],self.light_coder,checkpoint)
        raise ValueError("Brakuje zainstalowanego Qwen Coder 3B, Qwen3 4B lub Qwen Coder 7B. Nic nie pobrałem.")
    def _verify_coding_file(self,profile,path,checkpoint=lambda:None):
        checkpoint()
        if not path.is_file() or path.is_symlink() or path.resolve().parent!=self.preferred.parent:
            raise ValueError("Nie znalazłem zwykłego pliku modelu kodowania.")
        before=path.stat()
        if before.st_size!=profile.size:raise ValueError("Plik modelu kodowania jest niekompletny. Nic nie uruchomiłem.")
        h=hashlib.sha256();read=0
        with path.open("rb") as f:
            for chunk in iter(lambda:f.read(1024**2),b""):
                checkpoint()
                read+=len(chunk)
                if read>profile.size:raise ValueError("Plik modelu kodowania zmienił się podczas kontroli.")
                h.update(chunk)
        checkpoint()
        after=path.stat()
        if (read!=profile.size or (before.st_size,before.st_mtime_ns,before.st_ino,before.st_dev)!=(after.st_size,after.st_mtime_ns,after.st_ino,after.st_dev)
                or path.is_symlink() or path.resolve().parent!=self.preferred.parent):
            raise ValueError("Plik modelu kodowania zmienił się podczas kontroli.")
        if h.hexdigest()!=profile.sha:raise ValueError("Model kodowania nie przeszedł kontroli SHA-256.")
        return path
    @staticmethod
    def _light_ram067():
        # Pinned 3B measured 3.422 GiB process RSS at c3072/b128/ub128,
        # conservative additional margin. Do not change global model estimate.
        return max(4*1024**3,estimated_ram(PROFILES["3"].size))
    def _require_light_ram067(self):
        free=self.ram()
        if type(free) is not int or free<self._light_ram067():
            raise ValueError("Za mało wolnego RAM-u nawet na lekki zainstalowany Qwen Coder 3B (potrzeba ok. 4 GiB). Bielik pozostaje wybrany.")
    def stop(self):
        from structured_context066 import deactivate
        deactivate(self)
        self.client=None;self.active=None;self._active_endpoint067=None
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
    def start(self,path,*,check_ram=True,cancelled=None,temporary_coding=False):
        def checkpoint():
            if cancelled is not None and cancelled():raise InterruptedError("Przerwano ładowanie modelu.")
        if self.proc is not None:self.stop()
        checkpoint()
        if temporary_coding and path.name==PROFILES["3"].filename:self._require_light_ram067()
        if check_ram:self._check_ram(path)
        with socket.socket() as sock:sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        key=secrets.token_urlsafe(32)
        os.environ["LOCAL_AGENT_API_KEY"]=key;self._mark(path)
        compact=path.name=="bielik-45b-q4-chat.gguf"
        light=temporary_coding and path.name==PROFILES["3"].filename
        command=[str(self.engine),"-m",str(path),"--host","127.0.0.1","--port",str(port),"-c","2048" if compact else "3072" if light or path.name in (PROFILES["7"].filename,PROFILES["code4"].filename) else "4096","-t",str(self.threads),"--parallel","1","--jinja","--no-ui","--api-key",key]
        # The current slot keeps normal prefix caching. Disable only the
        # optional archive of unrelated earlier prompts (default 8192 MiB).
        # Bob owns this single-slot engine; no change to context or KV precision.
        if self.bounded_prompt_archive:command.extend(["--cache-ram","0"])
        if self._mode(path) or path.name==PROFILES["code4"].filename:command.extend(["--reasoning","off"])
        if light or path.name in (PROFILES["7"].filename,PROFILES["code4"].filename):command.extend(["-b","128","-ub","128","-ngl","0"])
        if compact:command.extend(["-b","128","-ub","128","-ngl","0","--chat-template-file",str(Path(__file__).with_name("bielik-chatml.jinja"))])
        try:
            checkpoint()
            try:
                with (self.logdir/"local-agent-engine.log").open("w",encoding="utf-8") as log:
                    self.proc=self.spawn(command,stdout=log,stderr=subprocess.STDOUT)
            except OSError as err:
                if temporary_coding:raise  # preserve existing coding failure contract
                raise TextEngineUnavailable("Nie udało się uruchomić lokalnego silnika modelu.") from err
            from startup_pressure066 import StartupPressure
            pressure=StartupPressure()
            deadline=self.startup_deadline()
            def sample_pressure():
                try:available=self.ram()
                except (ValueError,OSError):available=None
                return pressure.observe(available)
            for _ in range(120):
                checkpoint();deadline.check()
                if self.proc.poll() is not None:
                    hint=engine_diagnostic059.hint(self.logdir/"local-agent-engine.log")
                    raise TextEngineUnavailable("Silnik zakończył działanie. "+hint)
                low=sample_pressure()
                healthy=self.health(port,key,min(1.5,deadline.remaining())) if self._native_health else self.health(port,key)
                checkpoint();deadline.check()
                if healthy:
                    if low:
                        # Confirm pressure before exposing inference, still within
                        # the same absolute startup budget.
                        deadline.wait(.8,checkpoint)
                        sample_pressure()
                    checkpoint();deadline.check()
                    if self.proc.poll() is not None:raise TextEngineUnavailable("Silnik zakończył działanie podczas ładowania.")
                    break
                deadline.wait(1,checkpoint)
            else:
                from startup_deadline067 import StartupTimeout,MESSAGE
                raise StartupTimeout(MESSAGE)
            checkpoint()
            self.client=self.client_factory(port)
            if type(self.client) is LocalModel:
                self.client.managed_context=int(command[command.index("-c")+1])
                from structured_context066 import activate
                activate(self,port,key,self.client.managed_context)
                self.client.managed_writer_grammar=(path.name==PROFILES["bielik15"].filename and
                                                    path.stat().st_size==PROFILES["bielik15"].size)
            self.active=path;self._active_endpoint067=(port,key)
        except BaseException:
            self.stop()
            raise
    def preflight_warm_pressure069(self,cancelled=None):
        """Exclusive ordinary turn, before health/tokenization/completion.
        Never called on an active request, temporary coder or external model.
        Do not reapply full cold-start estimate to already resident weights.
        """
        from startup_pressure066 import StartupPressure,Pressure
        from warm_pressure069 import WarmPressure,MESSAGE,UNCERTAIN,CANCELLED
        if not self.is_ready() or self.active!=self.preferred:return
        owner=self.proc;selected=self.preferred
        def checkpoint():
            if cancelled is not None and cancelled():raise InterruptedError(CANCELLED)
        def sample():
            try:return self.ram()
            except (ValueError,OSError):return None
        pressure=StartupPressure()
        checkpoint()
        if not pressure.observe(sample()):return  # no delay normally
        # Same hysteresis as cold startup. Check cancellation while waiting.
        deadline=time.monotonic()+.8
        while True:
            checkpoint();remaining=deadline-time.monotonic()
            if remaining<=0:break
            time.sleep(min(.1,remaining))
        if self.proc is not owner or self.preferred!=selected or self.active!=selected or not self.is_ready():return
        try:pressure.observe(sample())
        except Pressure:
            try:self.stop()
            except (OSError,ValueError,RuntimeError) as failure:raise WarmPressure(UNCERTAIN) from failure
            if owner.poll() is None or self.proc is not None or self.preferred!=selected:raise WarmPressure(UNCERTAIN)
            raise WarmPressure(MESSAGE)
    def probe_ready067(self):
        """New ordinary turn only, before any inference starts."""
        if not self.is_ready():return False
        # The production engine always uses native loopback transport.
        # Custom health callbacks exist only as isolated fixtures.
        if not self._native_health:return True
        owner=self.proc;endpoint=self._active_endpoint067
        if endpoint is None:return False
        for attempt in range(2):
            if self.proc is not owner or owner.poll() is not None:return False
            if self._health(*endpoint):
                return self.proc is owner and owner.poll() is None
            if attempt==0:time.sleep(.15)
        return False
    def warm_advisory_client071(self):
        """Optional offline advisory: never create or replace a process."""
        if not self.is_ready() or self.active!=self.preferred:return None
        owner,client,selected=self.proc,self.client,self.preferred
        def same():
            return (self.proc is owner and self.client is client and self.preferred==selected
                    and self.active==selected and self.is_ready())
        self.preflight_warm_pressure069()
        if not same() or not self.probe_ready067() or not same():return None
        self.use_serial+=1
        return client
    def ensure(self,*,cancelled=None,force_restart=False):
        if force_restart or self.client is None or self.proc is None or self.proc.poll() is not None:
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
        import model_stop059
        self.warning=None
        changed=False
        try:
            # This window ends before any code inference or proposed edit.
            with model_stop059.preparing_coder067() as (checkpoint,cancelled):
                path=self._verify_coder(checkpoint)
                checkpoint()
                changed=True
                self.stop()
                if path.name!=PROFILES["3"].filename and self.light_coder.is_file():
                    free=self.ram()
                    # Only lower the temporary coding profile after a confirmed
                    # post-release RAM reading, never on a corrupt stronger file.
                    if type(free) is int and self._light_ram067()<=free<estimated_ram(path.stat().st_size):
                        path=self._verify_coding_file(PROFILES["3"],self.light_coder,checkpoint)
                checkpoint()
                self.start(path,temporary_coding=True,cancelled=cancelled)
                checkpoint()
            with model_stop059.coding_inference_scope068(self,self.client):
                yield self.client
        finally:
            # Even a failed coder start restores the preferred profile marker.
            if changed:
                try:self.stop()
                except (ValueError,OSError) as exc:self.warning=str(exc)
            self._mark(self.preferred)
            # Restore the selected profile, not a second resident model.
            # Reviewing a proposed patch and offline tools need no LLM. A normal
            # chat call will load the preferred model via ensure() if needed.
            if self.proc is None:
                self.warning="Profil rozmowy przywrócony. Model uruchomię przy następnym pytaniu, które go wymaga."
