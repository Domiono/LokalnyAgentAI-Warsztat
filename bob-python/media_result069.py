"""Private transport scope: browser receives persisted media by ID, never inline."""
from contextvars import ContextVar
from contextlib import contextmanager
_browser=ContextVar("bob_browser_persisted_media069",default=False)
@contextmanager
def browser():
    token=_browser.set(True)
    try:yield
    finally:_browser.reset(token)
def wants_inline():return not _browser.get()
