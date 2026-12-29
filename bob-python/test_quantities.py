from grounded_math import rental,resolution
S=[{"id":"S1","excerpts":["Doba — 47 zł","Kaucja zwrotna — 180 zł","Jedna porcja proszku — 13 zł","Nie oferujemy dowozu"]}]
def check(question, total, prior=""):
    result=rental(S,question,prior)
    if total is None: assert result is None, (question,result)
    else: assert f"Łącznie przy odbiorze: {total} zł" in result, (question,result)
q="Ile zapłacę za dwie doby z jedną porcją proszku i kaucją?"
check(q,287)
check("Ile zapłacę za 2 doby z jedną porcją proszku i kaucją?",287)
check("Ile za dobę z jedną porcją proszku i kaucją?",240)
check("a bez proszku?",274,q)
check("Ile za trzy doby z dwiema porcjami proszku i kaucją?",347)
check("Ile za doby z jedną porcją proszku i kaucją?",None)
check("Ile za 2 lub 3 doby z jedną porcją proszku i kaucją?",None)
check("Ile za 1,5 doby z jedną porcją proszku i kaucją?",None)
check("Ile za 0 dób z jedną porcją proszku i kaucją?",None)
check("Ile za 60 dni z jedną porcją proszku i kaucją?",None)
check("a bez proszku przez 2 dni?",None,q)
check("Ile za -2 doby z jedną porcją proszku i kaucją?",None)
check("Ile za 2 doby z jedną porcją proszku dziennie i kaucją?",None)
G=[{"id":"S1","excerpts":["In scenes that are bottlenecked by the GPU (rather than by the CPU), decreasing the resolution scale can improve performance significantly."]}]
r=resolution(G,"Czy 75% czy 60% skali rozdzielczości 1920x1080 usunie FPS?")
assert '1440×810' in r and '1152×648' in r and '64%' in r and '43,75%' in r,r
assert resolution(G,"Czy 75% z 1920x1080 czy 2560x1440 poprawi FPS?") is None
print("PASS: 13 explicit/ambiguous quantity cases, scale comparison, ambiguous dimensions")
