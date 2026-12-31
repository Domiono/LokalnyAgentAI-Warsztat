import public_web
Q="Przeszukaj internet Silnik Delta dokumentacja"
FOLLOW="Wedlug tych zrodel eksport SVG licencja MIT"
MISSING="Wedlug tych zrodel eksport SVG licencja MIT szyfrowanie"
WIDE="Wedlug tych zrodel eksport SVG licencja MIT animacje szkieletowe tekstury PBR"
EXPECTED="razem dopasowano 4/4"
URLS=["https://example.com/delta-docs069","https://example.org/delta-notes069"]
QUERIES=["Silnik Delta dokumentacja"]
BODY=[["Silnik Delta dokumentacja opisuje eksport SVG w fikcyjnym środowisku testowym.",
       "Silnik Delta dokumentacja wyjaśnia licencja MIT w fikcyjnym środowisku testowym.",
       "Silnik Delta dokumentacja opisuje animacje szkieletowe w fikcyjnym środowisku testowym.",
       "Silnik Delta dokumentacja wyjaśnia tekstury PBR w fikcyjnym środowisku testowym.",
       "Silnik Delta dokumentacja zawiera eksport licencja animacje tekstury w fikcyjnym indeksie."],
      ["Silnik Delta dokumentacja opisuje autonomiczne ustawienia przykładowego interfejsu."]]
def search(q):
 assert q in QUERIES,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED szyfrowanie"} for u in URLS]}
def html(i):
 return "<title>Synthetic QA</title><p hidden>UNVERIFIED szyfrowanie</p>"+''.join("<p>"+x+"</p>" for x in BODY[i])
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
