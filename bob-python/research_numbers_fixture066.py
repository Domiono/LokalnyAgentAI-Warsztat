import public_web
Q='Jak działa Silnik Theta 3.12?'
QUERY='silnik theta 3.12'
URLS=['https://example.com/a','https://example.org/b','https://example.net/c','https://example.edu/d']
SELECTED=[URLS[-1]]
EXPECTED='odrzucono 3 stron bez takiego fragmentu'
BODY=[
 'Silnik Theta 3.11 działa jako przykładowy mechanizm przetwarzania danych.',
 'Silnik Theta 3.12.1 działa jako przykładowy mechanizm przetwarzania danych.',
 'Silnik Theta 13.12 działa jako przykładowy mechanizm przetwarzania danych.',
 'Silnik Theta 3.12 działa jako przykładowy mechanizm przetwarzania danych.'
]
def search(q):
 assert q==QUERY,q
 return {'provider':'Synthetic QA','query':q,'links':[{'url':u,'label':QUERY,'snippet':'UNVERIFIED 9999'} for u in URLS]}
def read(u):
 return public_web.extract(('<title>'+QUERY+'</title><p hidden>Silnik Theta 3.12 UNVERIFIED 9999</p><p>'+BODY[URLS.index(u)]+'</p>').encode(),u)
