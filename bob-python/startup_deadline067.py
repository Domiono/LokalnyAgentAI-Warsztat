"""One wall-clock limit for cold local engine health checks, never inference."""
import time
LIMIT_SECONDS=180.0
MESSAGE="Silnik lokalny nie potwierdził gotowości w wyznaczonym czasie. Przerwałem ładowanie; wybór modelu pozostaje bez zmian."
class StartupTimeout(ValueError):pass
class StartupDeadline:
 def __init__(self,seconds=LIMIT_SECONDS,clock=time.monotonic,sleep=time.sleep):
  if not 0<seconds<=LIMIT_SECONDS:raise ValueError("startup deadline")
  self.clock=clock;self.sleep=sleep;self.end=clock()+seconds
 def remaining(self):return max(0,self.end-self.clock())
 def check(self):
  if self.remaining()<=0:raise StartupTimeout(MESSAGE)
 def wait(self,seconds,cancelled):
  until=min(self.end,self.clock()+seconds)
  while self.clock()<until:
   cancelled();self.check();self.sleep(min(.1,max(0,until-self.clock())))
  cancelled();self.check()
