"""Fresh independent-design synthetic document cases, no public network or provider inputs."""
from dataclasses import dataclass
from coordinator070 import Criterion
@dataclass(frozen=True)
class Case:
 id:str;url:str;question:str;criteria:tuple;before:bytes;after:bytes;expected:tuple

def html(*rows):return ('<html><body><main>'+''.join(rows)+'</main></body></html>').encode()
def p(s):return '<p>'+s+'</p>'
def make(n,name,before,after,expected,extra=()):
 c=Criterion('limit','measure',('Limit bufora '+name+' wynosi ','MiB',' w trybie lokalnym.'))
 return Case('V'+str(n),'https://revision-'+str(n)+'.example.org/manual','Co zmieniło się w wymaganiach bufora '+name+'?',(c,*extra),html(*before),html(*after),tuple(expected))
def row(name,v):return p('Limit bufora '+name+' wynosi '+v+' MiB w trybie lokalnym.')
CASES=(
 make(1,'Ovaris',[row('Ovaris','18')],[row('Ovaris','42')],['observed_measure_changed']),
 make(2,'Pelor',[row('Pelor','64'),p('Tryb synchroniczny obsługuje bufor bez dodatkowego przełącznika.')],[p('Opis przełącznika uzupełniono o procedurę zamknięcia.'),row('Pelor','64')],['observed_measure_same']),
 make(3,'Zavren',[row('Zavren','12,0')],[row('Zavren','12')],['observed_measure_same']),
 make(4,'Qorlin',[row('Qorlin','32')],[p('Dokument zawiera ogólny opis, bez podanej deklaracji pamięci.'),'<p hidden>Limit bufora Qorlin wynosi 90 MiB w trybie lokalnym.</p>'],['after_not_observed']),
 make(5,'Wesro',[p('Opis roboczy nie podaje wymagań tego bufora.')],[row('Wesro','70')],['before_not_observed']),
 make(6,'Armel',[row('Armel','16'),row('Armel','32')],[row('Armel','48')],['ambiguous_observation']),
 make(7,'Vortel',[row('Vortel','8')],[p('Limit bufora Vortel wynosi 16 MiB w trybie zdalnym.')],['after_not_observed']),
 make(8,'Bravel',[row('Bravel','96'),p('Bravel obsługuje tryb Delta w terminalu.')],[row('Bravel','96'),p('Bravel obsługuje tryb Delta tylko w kontrolowanym środowisku.')],['observed_measure_same','literal_in_both'],(Criterion('tryb','literal',('tryb Delta',)),)),
 make(9,'Xorel',[p('Dokument przedstawia starszy opis interfejsu bez wymagań bufora.')],[p('Nowa dokumentacja opisuje interfejs bez deklaracji wymagań bufora.')],['neither_observed']),
 make(10,'Tervel',[row('Tervel','28'),p('Obsługa strumieni pozwala na lokalne przetwarzanie danych.')],[row('Tervel','28'),p('Obsługa strumieni pozwala na lokalne przetwarzanie danych.')],['observed_measure_same']),
)
