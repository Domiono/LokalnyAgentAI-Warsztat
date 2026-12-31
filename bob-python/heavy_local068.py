"""Release an owned unused text model before verified heavy local computation.
Call only from the existing serial GUI worker after request preflight. There is
no new scheduler, no force-cancel of an active/temporary model, no restart here.
"""
def large_material(resolution):return type(resolution) is int and resolution==1024
def large_import(resolution,width,height):return large_material(resolution) or type(width) is int and type(height) is int and width*height>=1024*1024

def release_owned(model):
    from managed_engine import ManagedEngine
    if not isinstance(model,ManagedEngine):return False # external model/PhotoOnly untouched
    p=model.proc
    if p is None or p.poll() is not None:return False
    if model.active!=model.preferred or not model.is_ready():
        raise ValueError('Nie rozpocząłem ciężkiego zadania podczas pracy innego lokalnego modelu.')
    # State and IdleHTTPServer already serialize GUI requests; this callback is
    # invoked only after confirming the independent heavy job. Never a watcher.
    preferred=model.preferred
    model.stop()
    if p.poll() is None or model.proc is not None or model.preferred!=preferred:
        raise ValueError('Nie potwierdziłem zwolnienia modelu; nie uruchamiam ciężkiego zadania.')
    return True
