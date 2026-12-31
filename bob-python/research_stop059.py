"""Cooperative cancellation for the current browser research stream.

The chat server and SQLite connection stay single-threaded. Aborting fetch
closes this one HTTP stream. Check the local socket without reading any body.
"""
from contextlib import contextmanager
from contextvars import ContextVar
import select
import socket
import time


MESSAGE = ("Odczyt przerwany. Nie zapisałem niepełnej odpowiedzi. "
           "Do wcześniejszych odczytów wrócisz poleceniem „Wróć do ostatniego wyszukiwania”.")
_current = ContextVar("bob_research_stream", default=None)


class Cancelled(RuntimeError):
    pass


def closed(connection):
    """Poll only the accepted loopback connection, never a remote site."""
    try:
        readable, _, failed = select.select([connection], [], [connection], 0)
        return bool(failed) or bool(readable and not connection.recv(1, socket.MSG_PEEK))
    except (BlockingIOError, InterruptedError):
        return False
    except (ValueError, OSError):
        return True


class _Stream:
    def __init__(self, emit, disconnected):
        self.emit = emit
        self.disconnected = disconnected
        self.active = False
        self.cancelled = False
        self.public_capture068 = None

    def check(self):
        if self.active and (self.cancelled or self.disconnected()):
            self.cancelled = True
            error=Cancelled(MESSAGE)
            error.checkpoint=self.public_capture068.anchor() if self.public_capture068 else None
            raise error


@contextmanager
def observe(emit, disconnected):
    """Scope the stop signal to a single chat POST, including failure paths."""
    token = _current.set(_Stream(emit, disconnected))
    try:
        yield
    finally:
        _current.reset(token)


def begin():
    stream = _current.get()
    if stream is None:
        return
    if not stream.active:
        stream.active = True
        stream.check()
        stream.emit({"research_active": True})
    stream.check()


def public_checkpoint068(q):
    stream=_current.get()
    if stream is not None:
        from research_checkpoint068 import Capture
        stream.public_capture068=Capture(q)

def remember_public068(row):
    stream=_current.get()
    if stream is not None and stream.public_capture068 is not None:
        stream.public_capture068.remember(row)

def check():
    stream = _current.get()
    if stream is not None:
        stream.check()


def before_save():
    """Close the cancellation window before committing an assistant message."""
    stream = _current.get()
    if stream is not None and stream.active:
        stream.check()
        stream.emit({"research_active": False})
        stream.check()
        stream.active = False


@contextmanager
def local_goal_window068():
    """Expose the current stream's own stop control to durable local steps.

    Do not mark the stream as an ordinary research read: on disconnect the
    goal runner commits its verified prefix and handles pause itself. The
    generic research exception must not replace that state.
    """
    stream=_current.get()
    if stream is None:
        yield (lambda:False)
        return
    stream.emit({"research_active":True})
    try:yield stream.disconnected
    finally:stream.emit({"research_active":False})

def read(response, limit, deadline=None):
    """Check stop requests and total time between bounded response blocks."""
    stream = _current.get()

    def checkpoint():
        if stream is not None:
            stream.check()
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("Przekroczono czas odczytu strony.")

    checkpoint()
    if (deadline is None and (stream is None or not stream.active)) or not hasattr(response, "read1"):
        data = response.read(limit)
        checkpoint()
        return data
    data = bytearray()
    while len(data) < limit:
        block = response.read1(min(65536, limit - len(data)))
        checkpoint()
        if not block:
            break
        data.extend(block)
    return bytes(data)
