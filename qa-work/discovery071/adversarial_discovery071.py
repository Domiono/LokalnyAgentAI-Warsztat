"""Additional malformed-attribute ambiguity audit, locked before safety revision."""
from locked_discovery071 import make,anchor,uri
x=uri('A01',1);A01=make('A01','Rover',('<div aria-hidden="true" aria-hidden="false">'+anchor(x)+'</div>',[(x,'900 MiB')]),[],[],True)
x=uri('A02',1);A02=make('A02','Selvar',('<div aria-hidden="false" aria-hidden="true">'+anchor(x)+'</div>',[(x,'900 MiB')]),[],[],True)
x=uri('A03',1);y=uri('A03',2);A03=make('A03','Tarev',('<a class="result__a" href="'+x+'" href="'+y+'">Niejednoznaczny wynik</a>',[(x,'900 MiB'),(y,'900 MiB')]),[],[],True)
x=uri('A04',1);A04=make('A04','Uvrel',('<a class="result__a" href="'+x+'" style="display: none" style="display: block">Niejednoznaczny wynik</a>',[(x,'900 MiB')]),[],[],True)
CASES=(A01,A02,A03,A04)
