import public_web
URLS=["https://example.com/atlas-first","https://example.org/atlas-second","https://example.net/atlas-third","https://example.edu/atlas-fourth","https://example.io/atlas-alias","https://example.io/atlas-final"]
QUERY="silnik Atlas masa"
Q=f"Porownaj strony {URLS[0]} i {URLS[1]} pod katem {QUERY}"
Q2=f"Porownaj strony {URLS[2]} i {URLS[3]} pod katem {QUERY}"
Q3=f"Porownaj strony {URLS[4]} i {URLS[5]} pod katem {QUERY}"
RETRY="Sprobuj ponownie brakujacego zrodla"
BODY="Silnik Atlas masa w fikcyjnej dokumentacji testowej wynosi 5 kg."
PARTIAL="Masa innego urządzenia opisana w fikcyjnej dokumentacji wynosi 9 kg."
INCOMPLETE="porównanie jest niepełne."
SHARED="Powtórzony tekst:"
def fixture():
 reads=[]
 def read(u):
  reads.append(u)
  if u==URLS[0] and reads.count(u)==1:raise OSError("synthetic blocked")
  actual=URLS[5] if u==URLS[4] else u
  return public_web.extract(("<p>"+(PARTIAL if u==URLS[3] else BODY)+"</p>").encode(),actual)
 return reads,read
