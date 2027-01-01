"""New synthetic standards-derived cases, independent blind fixture text not consulted."""
from locked_discovery071 import make,anchor,uri

def ad(u,rel,txt='Promowana instrukcja',cls='result__a'):
 return '<a rel="'+rel+'" class="'+cls+'" href="'+u+'">'+txt+'</a>'
def sample(i,name,markup,keep,values,hold=False):
 return make(i,name,(markup,[(uri(i,n),v) for n,v in values]),[uri(i,n) for n in keep],[v for n,v in values if n in keep],hold)
def u(i,n):return uri(i,n)
R01=sample('R01','Oltrex','<article inert="false"><div><nav>'+anchor(u('R01',1))+'</nav></div></article>'+anchor(u('R01',2)),[2],[(1,'900 MiB'),(2,'42 MiB')])
R02=sample('R02','Virdo',anchor(u('R02',1),'Jawny <span inert>UKRYTY FAKE</span> podręcznik')+anchor(u('R02',1),'FAKE','result__snippet').replace('<a ','<a inert="" ')+anchor(u('R02',2)),[1,2],[(1,'33 MiB'),(2,'66 MiB')])
R03=sample('R03','Telve',''.join(ad(u('R03',n),rel) for n,rel in [(1,'ugc\tSPONSORED\r\nnoopener'),(2,'Sponsored'),(3,'nofollow')])+anchor(u('R03',4)),[3,4],[(1,'900 MiB'),(2,'900 MiB'),(3,'17 MiB'),(4,'31 MiB')])
R04=sample('R04','Sovrim',ad(u('R04',1),'sponsored')+ad(u('R04',2),'noreferrer SPONSORED ugc'),[],[(1,'900 MiB'),(2,'900 MiB')],True)
R05=sample('R05','Perlon','<main inert><div><span>'+anchor(u('R05',1))+'</span></div></main>',[],[(1,'900 MiB')],True)
R06=sample('R06','Kavolt','<div data-inert="true">'+ad(u('R06',1),'unsponsored')+'</div><div rel="sponsored">'+anchor(u('R06',2))+'</div>'+ad(u('R06',3),'nofollow noreferrer'),[1,2,3],[(1,'10 MiB'),(2,'20 MiB'),(3,'30 MiB')])
R07=sample('R07','Morjin',anchor(u('R07',1),'Źródło zwykłe')+ad(u('R07',1),'ugc sponsored','UKRYTY FAKE','result__snippet')+ad(u('R07',2),'SPONSORED')+anchor(u('R07',3)),[1,3],[(1,'21 MiB'),(2,'900 MiB'),(3,'63 MiB')])
R08=sample('R08','Ferval','<div inert>'+anchor(u('R08',1))+'</div>'+''.join(ad(u('R08',n),'sponsored noopener') for n in range(2,6))+''.join(anchor(u('R08',n)) for n in (6,7)),[6,7],[(1,'900 MiB'),(2,'900 MiB'),(3,'900 MiB'),(4,'900 MiB'),(5,'900 MiB'),(6,'50 MiB'),(7,'100 MiB')])
CASES=(R01,R02,R03,R04,R05,R06,R07,R08)
