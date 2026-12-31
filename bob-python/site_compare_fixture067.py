import public_web
Q="Porównaj cennik wynajmu na example.com i example.org"
Q_ASCII="Porownaj cennik wynajmu na example.com i example.org"
ROOTS=["https://example.com","https://example.org"]
URLS=[ROOTS[0]+"/cennik067",ROOTS[1]+"/cennik067"]
READS=[ROOTS[0],URLS[0],ROOTS[1],URLS[1]]
EXPECTED="Porównuję publiczne witryny example.com i example.org."
BODY=["Cennik wynajmu urządzenia testowego wynosi 25 zł za dobę w fikcyjnym przykładzie.","Cennik wynajmu urządzenia testowego wynosi 45 zł za dobę w fikcyjnym przykładzie."]
def read(u):
 if u in ROOTS:
  foreign=ROOTS[1-ROOTS.index(u)]
  return public_web.extract(("<title>Synthetic QA</title><p>Strona główna przykładowego publicznego serwisu testowego.</p><nav><a href='/cennik067'>Cennik wynajmu</a><a href='"+foreign+"/obcy'>Cennik wynajmu innej domeny</a><a href='/konto'>Konto</a></nav>").encode(),u+"/")
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
