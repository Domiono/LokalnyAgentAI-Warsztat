"""Independent second locked provider corpus after general parser implementation."""
from locked_discovery071 import Case,anchor,uri,make,simple
U01=simple('U01','Kavren',lambda a,i:'<article><div style=" DiSpLaY : none !important "><section>'+a+'</section></div></article>')
U02=simple('U02','Lerox',lambda a,i:'<article class="result--sponsored other"><div>'+a+'</div></article>')
x=uri('U03',1);y=uri('U03',2);U03=make('U03','Merel',(anchor(x,'<span aria-hidden="true">NIEWIDOCZNY</span> Opis <span>bufora</span>')+anchor(x,'<span style="display:none">FAKE</span> publiczny opis','result__snippet')+anchor(y),[(x,'36 MiB'),(y,'72 MiB')]),[x,y],['36 MiB','72 MiB'])
x='https://u04-1.example.org/Guide';alias='https://U04-1.EXAMPLE.ORG:443/Guide';y='https://u04-1.example.org/guide';z='https://www.u04-1.example.org/Guide';U04=make('U04','Nover',(anchor(x)+anchor(alias)+anchor(y)+anchor(z),[(x,'24 MiB'),(y,'48 MiB'),(z,'96 MiB')]),[x,y,z],['24 MiB','48 MiB','96 MiB'])
x=uri('U05',1);U05=make('U05','Orel',('<a class=result__a href='+x+'>Instrukcja bufora</a>',[(x,'18 MiB')]),[x],['18 MiB'])
x=uri('U06',1);U06=make('U06','Pyral',('<div aria-hidden="true"><div>'+anchor(x)+'</div></div><article class="result--sponsored">'+anchor(x)+'</article>',[(x,'900 MiB')]),[],[],True)
CASES=(U01,U02,U03,U04,U05,U06)
