"""Locked unfamiliar Polish documentation goals and synthetic public search results.
Expected visible source locations are independent fixture labels, not parser input."""
from dataclasses import dataclass
from urllib.parse import quote
import html
@dataclass(frozen=True)
class Case:
 id:str;question:str;label:str;search:str;pages:tuple;expected_urls:tuple;expected_values:tuple;hold:bool=False

def anchor(u,label='Dokumentacja',cls='result__a'):
 return '<a class="'+cls+'" href="'+html.escape(u,quote=True)+'">'+label+'</a>'
def uri(id,i,path='/docs'):return 'https://'+id.lower()+'-'+str(i)+'.example.org'+path
def source(label,value):return '<html><body><main><p>'+label+': '+value+'.</p></main></body></html>'
def make(id,name,decorated,expected,values,hold=False):
 label='Parametry bufora '+name;question='Jakie są parametry bufora '+name+'?';pages=tuple((u,source(label,v)) for u,v in decorated[1]);return Case(id,question,label,decorated[0],pages,tuple(expected),tuple(values),hold)
def simple(id,name,wrapper):
 hidden=[uri(id,i) for i in range(1,6)];ok=[uri(id,6),uri(id,7)];search=''.join(wrapper(anchor(x),i) for i,x in enumerate(hidden))+''.join(anchor(x) for x in ok)
 return make(id,name,(search,[(x,'900 MiB') for x in hidden]+[(ok[0],'64 MiB'),(ok[1],'96 MiB')]),ok,('64 MiB','96 MiB'))
D01=simple('D01','Aerox',lambda a,i:'<div hidden><span>'+a+'</span></div>')
D02=simple('D02','Beral',lambda a,i:('<div aria-hidden="true"><section>'+a+'</section></div>' if i%2 else '<div style="visibility: hidden">'+a+'</div>'))
D03=simple('D03','Cavrel',lambda a,i:'<section class="result result--ad">'+a+'</section>')
# First five raw URLs are spellings of the same single resource identity.
x='https://d04-1.example.org';aliases=[x,x+'/',x+':443','https://D04-1.EXAMPLE.ORG/',x+':443/'];ok=[uri('D04',2),uri('D04',3)];D04=make('D04','Deron',(''.join(anchor(u) for u in aliases+ok),[(x,'32 MiB'),(ok[0],'64 MiB'),(ok[1],'96 MiB')]),[x,*ok],['32 MiB','64 MiB','96 MiB'])
x=uri('D05',1);y=uri('D05',2);D05=make('D05','Evara',(anchor(x,'Instrukcja <span hidden>UKRYTY FAKE</span> bufory')+anchor(x,'NIEZALEZNY FAKE','result__snippet').replace('<a ','<a aria-hidden="true" ')+anchor(y),[(x,'20 MiB'),(y,'40 MiB')]),[x,y],['20 MiB','40 MiB'])
x=uri('D06',1);y=uri('D06',2);du=uri('D06',9);D06=make('D06','Feron',('<template>'+anchor(du)+'</template><!-- '+anchor(du)+' --><script>"'+anchor(du)+'"</script>'+anchor(x)+anchor(y),[(x,'16 MiB'),(y,'24 MiB'),(du,'900 MiB')]),[x,y],['16 MiB','24 MiB'])
x=uri('D07',1,'/Manual');y=uri('D07',1,'/manual');z=uri('D07',2);D07=make('D07','Garel',(anchor(x)+anchor(y)+anchor(z),[(x,'24 MiB'),(y,'48 MiB'),(z,'96 MiB')]),[x,y,z],['24 MiB','48 MiB','96 MiB'])
x=uri('D08',1);y=uri('D08',2);wrapped='//duckduckgo.com/l/?uddg='+quote(x+'?utm_source=abc',safe='')+'&rut=1';D08=make('D08','Horel',(anchor(wrapped)+anchor(x)+anchor(x+':443')+anchor(y),[(x,'12 MiB'),(y,'24 MiB')]),[x,y],['12 MiB','24 MiB'])
x=uri('D09',1);D09=make('D09','Ivaron',('<div style="display: none">'+anchor(x)+'</div><a hidden class="result__a" href="'+x+'">Inne</a>',[(x,'900 MiB')]),[],[],True)
x=uri('D10',1);D10=make('D10','Jorvel',('<form id="challenge-form">CAPTCHA</form>'+anchor(x),[(x,'900 MiB')]),[],[],True)
CASES=(D01,D02,D03,D04,D05,D06,D07,D08,D09,D10)
