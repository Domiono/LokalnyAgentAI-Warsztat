import public_web,research
Q="Co to jest C++?"
Q2="Co to jest C#?"
NEXT="Wedlug tych zrodel C++ standard"
QUERIES=["c++","c#"]
URLS=["https://example.com/lang-csharp069","https://example.org/lang-cpp069","https://example.net/lang-cpp-broken069"]
BODY=["C# jest językiem fikcyjnego przykładu w publicznym artykule testowym.",
      "C++ jest językiem opisanym w fikcyjnym publicznym artykule testowym.",
      "C+++ jest błędnie zapisanym oznaczeniem w fikcyjnym artykule testowym."]
EXTRA="C++ standard jest opisany w kolejnym fikcyjnym fragmencie tej dokumentacji."
EXPECTED=BODY[1]
def search(q):
 assert q in QUERIES,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED C++ C#"} for u in URLS]}
def html(i):
 return "<title>Synthetic QA</title><p>"+BODY[i]+"</p>"+("<p>"+EXTRA+"</p>" if i==1 else "")+"<p hidden>UNVERIFIED C++ C# standard</p>"
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
