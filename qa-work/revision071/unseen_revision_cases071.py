"""Post-implementation new synthetic adversarial cases. No prior independent blind data."""
from locked_revision_cases071 import make,row,p,Criterion
filler=[p('Odrębna informacja niezwiązana z kryterium oznaczona literą '+chr(65+i)+'.') for i in range(24)]
CASES=(
 make(11,'Durex',filler+[row('Durex','8')],filler+[row('Durex','72')],['neither_observed']),
 make(12,'Narex',[row('Narex','22'),p('Tryb Sigma i Tryb Sigma są wymienione w jednym akapicie.')],[row('Narex','22'),p('Tryb Sigma pozostaje wymieniony w dokumentacji.')],['observed_measure_same','ambiguous_observation'],(Criterion('tryb','literal',('Tryb Sigma',)),)),
 make(13,'Cyron',[row('Cyron','2048')],[p('Limit bufora Cyron wynosi 2 GiB w trybie lokalnym.')],['after_not_observed']),
 make(14,'Pelven',[row('Pelven','11'),p('🧪 Tryb Aurora działa w opisanym kontekście.')],[p('Limit bufora Pelven nie wynosi 44 MiB w trybie lokalnym.'),p('🧪 Tryb Aurora wymaga teraz dodatkowego ustawienia.')],['after_not_observed','literal_in_both'],(Criterion('tryb','literal',('Tryb Aurora',)),)),
)
