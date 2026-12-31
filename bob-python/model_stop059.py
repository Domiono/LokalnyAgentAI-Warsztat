"""An abort of this chat stream can stop its own local generation only."""
from contextlib import contextmanager
from contextvars import ContextVar
from threading import Event, Thread

MESSAGE = ("Odpowiedź przerwana. Model został zwolniony z pamięci. "
           "Włączę go przy kolejnym pytaniu, które wymaga modelu.")
UNCERTAIN = ("Odpowiedź przerwana. Nie potwierdziłem zwolnienia modelu. "
             "Sprawdź stan pamięci przed następnym pytaniem.")
_stream = ContextVar("bob_generation_stream", default=None)


class Cancelled(Exception):
    """Must also escape the optional second attempt to improve a text."""


@contextmanager
def observe(emit, disconnected):
    handle = _stream.set((emit, disconnected))
    try:
        yield
    finally:
        _stream.reset(handle)


@contextmanager
def generation(manager):
    """Use only with the instance owned by this single-threaded chat server.

    Bind a generation to a particular process and client. A late stop can
    neither reach a replacement nor restart the engine via __getattr__.
    The observer never touches SQLite, the manager or the browser response.
    """
    stream = _stream.get()
    # Ordinary warm admission runs before any model request, including the
    # non-stream entrypoint; the existing observer owns active cancellation.
    if manager.is_ready() and hasattr(manager,"preflight_warm_pressure069"):
        try:manager.preflight_warm_pressure069(stream[1] if stream is not None else None)
        except InterruptedError:
            from warm_pressure069 import CANCELLED
            raise Cancelled(CANCELLED) from None
    if stream is None:
        yield manager
        return
    emit, disconnected = stream
    cold = not manager.is_ready()
    stale=False
    if not cold and hasattr(manager,"probe_ready067"):
        # Before the new inference request, confirm warm localhost readiness.
        # A failed check is not a replay of a partially executed model task.
        stale=not manager.probe_ready067()
        cold=stale
    if cold:
        # The same abort control can stop the model while it is still loading.
        # Only the owning server thread stops/cleans a process during startup.
        emit({"model_active": True, "model_loading": True})
        try:
            client=manager.ensure(cancelled=disconnected,force_restart=True) if stale else manager.ensure(cancelled=disconnected)
        except (OSError,ValueError) as failure:
            if isinstance(failure,InterruptedError) or disconnected():
                raise Cancelled(MESSAGE if manager.proc is None else UNCERTAIN) from None
            emit({"model_active":False})
            raise
    else:
        client=manager.ensure()
    process = manager.proc
    if process is None or manager.active != manager.preferred:
        if cold:emit({"model_active":False})
        yield client
        return
    with _watch_bound(manager,process,emit,disconnected,{"model_active":True},MESSAGE):
        yield client


@contextmanager
def _watch_bound(manager,process,emit,disconnected,active_event,cancel_message,abort_before=False):
    """Existing watcher reused for a single authorized local inference.
    Only the captured process may be terminated; no store/proposal mutation.
    """
    done, stopped = Event(), Event()

    def watch():
        while not done.wait(0.06):
            if disconnected():
                stopped.set()
                if process.poll() is None:
                    try:
                        process.terminate()
                        if not done.wait(1.0) and process.poll() is None:
                            process.kill()
                    except OSError:
                        pass  # A concurrent exit is confirmed by the owning thread.
                return

    emit(active_event)
    observer = Thread(target=watch, name="bob-generation-stop", daemon=True)
    observer.start()
    try:
        if abort_before and disconnected():
            stopped.set()
            raise Cancelled(cancel_message)
        yield
    finally:
        done.set()
        observer.join()
        # This is the end of the cancellation window. Any later disconnect
        # leaves the completed answer available through the normal history.
        cancelled = stopped.is_set() or disconnected()
        if cancelled:
            message = UNCERTAIN
            if manager.proc is process:
                try:
                    manager.stop()
                    message = cancel_message
                except (OSError, ValueError):
                    pass
            raise Cancelled(message) from None
        emit({"model_active": False})


CODER_PREP_CANCEL067 = "Odpowiedź przerwana. Przygotowanie modelu do programowania przerwane. Nie uruchomiłem zadania ani nie zmieniłem wybranego profilu."

@contextmanager
def preparing_coder067():
    """Cancellation before entering temporary coding; not a save/agent stop."""
    stream = _stream.get()
    if stream is None:
        yield (lambda:None), None
        return
    emit, disconnected = stream
    def checkpoint():
        if disconnected():
            raise Cancelled(CODER_PREP_CANCEL067)
    emit({"model_active":True,"coder_preparing067":True,"progress":"Sprawdzam integralność i przygotowuję lokalny model kodowania…"})
    try:
        checkpoint()
        yield checkpoint, disconnected
    except InterruptedError:
        if disconnected():
            raise Cancelled(CODER_PREP_CANCEL067) from None
        raise
    finally:
        emit({"model_active":False})


CODER_INFERENCE_MESSAGE068 = ("Odpowiedź przerwana. Zatrzymałem lokalny model programowania i zwolniłem go z pamięci. "
                              "Nie zatwierdzałem zapisów; wcześniejsze potwierdzone wyniki pozostają.")
_code_scope068=ContextVar("bob_temporary_coder_inference",default=None)

@contextmanager
def coding_inference_scope068(manager,client):
    """Temporary coding scope only; request boundaries, not proposal saves."""
    stream=_stream.get()
    endpoint=getattr(client,"url",None)
    if stream is None or not isinstance(endpoint,str) or not endpoint.startswith("http://127.0.0.1:") or not endpoint.endswith("/v1/chat/completions") or manager.proc is None:
        yield
        return
    handle=_code_scope068.set((manager,manager.proc,client,endpoint,stream))
    try:yield
    finally:_code_scope068.reset(handle)

@contextmanager
def coding_request068(url):
    """Cancellation exists only during this exact captured localhost POST.
    It wraps the structured context guard and the blocking completion read.
    No watcher is active during host validation, checkpoint or approval I/O.
    """
    scope=_code_scope068.get()
    if scope is None or url!=scope[3]:
        yield
        return
    manager,process,client,endpoint,(emit,disconnected)=scope
    if manager.proc is not process or manager.client is not client or process.poll() is not None:
        if disconnected():raise Cancelled(UNCERTAIN)
        raise ValueError("Nie potwierdziłem własnego procesu kodowania.")
    with _watch_bound(manager,process,emit,disconnected,{"model_active":True,"progress":"Lokalny model przygotowuje propozycję kodu…"},CODER_INFERENCE_MESSAGE068,abort_before=True):
        yield
