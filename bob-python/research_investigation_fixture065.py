import public_web
Q="Zbadaj w internecie Silnik Alfa: cienie dynamiczne; animacje szkieletowe; eksport terenu"
BAD="Zbadaj w internecie moje konto: adres; cienie"
QUERIES=["Silnik Alfa cienie dynamiczne","Silnik Alfa animacje szkieletowe","Silnik Alfa eksport terenu"]
READS=["https://example.com/manual","https://example.org/cienie","https://example.net/animacje","https://example.edu/decoy"]
URLS=READS[:3]
EXPECTED="Zagadnienia z pasującym tekstem: 2/3"
BODIES=[
 ["Silnik Alfa posiada cienie dynamiczne w przykładowym środowisku testowym.","Silnik Alfa obsługuje animacje szkieletowe według instrukcji testowej."],
 ["Silnik Alfa pozwala włączyć cienie dynamiczne za pomocą panelu testowego."],
 ["Silnik Alfa obsługuje animacje szkieletowe w przykładowym edytorze."],
 ["Silnik Alfa jest programem testowym i nie zawiera danych o eksporcie."]
]
def search(q):
 assert q in QUERIES
 ids=((0,1),(0,2),(0,3))[QUERIES.index(q)]
 return {"provider":"Synthetic QA","links":[{"url":READS[i],"label":"Synthetic QA","snippet":"Silnik Alfa eksport terenu SECRET_SNIPPET"} for i in ids],"query":q}
def read(u):
 assert u in READS
 return public_web.extract(("<title>Synthetic QA</title>"+"".join("<p>"+p+"</p>" for p in BODIES[READS.index(u)])).encode(),u)
