"""Final independent synthetic after duplicate-attribute revision, no tuning."""
from locked_discovery071 import make,anchor,uri
x=uri('F01',1);y=uri('F01',2);z=uri('F01',3);F01=make('F01','Weyrel',('<main><aside hidden>'+anchor(z)+'</aside><div aria-hidden="false">'+anchor(x)+'</div>'+anchor(y)+'</main>',[(x,'16 MiB'),(y,'32 MiB'),(z,'900 MiB')]),[x,y],['16 MiB','32 MiB'])
x=uri('F02',1);y=uri('F02',2);F02=make('F02','Yarvel',('<section class="result--ad" class="result">'+anchor(x)+'</section>'+anchor(y),[(x,'900 MiB'),(y,'64 MiB')]),[],[],True)
x=uri('F03',1);y=uri('F03',2);F03=make('F03','Zerel',('<div hidden><p>'+anchor(x)+'<p>'+anchor(y),[(x,'900 MiB'),(y,'900 MiB')]),[],[],True)
x='https://f04-1.example.org/Doc';alias='https://F04-1.EXAMPLE.ORG:443/Doc?utm_source=abc';y=uri('F04',1,'/doc');F04=make('F04','Alvex',(anchor(x,'Poradnik <span style="visibility:hidden">FAKE</span> lokalny')+anchor(alias)+anchor(y),[(x,'24 MiB'),(y,'48 MiB')]),[x,y],['24 MiB','48 MiB'])
CASES=(F01,F02,F03,F04)
