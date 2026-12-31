"""Conservative emergency reserve while a local process is loading only."""
import time
MIB=1024**2
FLOOR=384*MIB
INTERVAL=.75
MESSAGE=("Przerwałem ładowanie modelu: dwa kolejne pomiary wykazały bardzo mało wolnego RAM-u. "
         "Zamknij inne aplikacje i spróbuj ponownie. Nie zmieniam wybranego modelu ani jego pliku.")
class Pressure(ValueError):pass
class StartupPressure:
    def __init__(self,now=time.monotonic):
        self.now=now;self.first=None
    def observe(self,available):
        # Unavailable telemetry is not confirmed pressure.
        if type(available) is not int or available<0 or available>FLOOR:
            self.first=None;return False
        current=self.now()
        if self.first is None:self.first=current
        elif current-self.first>=INTERVAL:raise Pressure(MESSAGE)
        return True
