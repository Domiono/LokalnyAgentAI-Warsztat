"""Small bounded line diff of two selected text files; no writes, redacted snippets."""
import re
from project_read import scrub
PATH=r"([A-Za-z0-9_./-]{1,160}\.[A-Za-z0-9]{1,8})"
def request(text):
    m=re.fullmatch(r"(?iu)(?:pokaż|pokaz)\s+różnice\s+tekstowe\s+plików\s+"+PATH+r"\s+(?:i|oraz)\s+"+PATH+r"[?!]?",text.strip())
    if not m:m=re.fullmatch(r"(?iu)(?:pokaż|pokaz)\s+roznice\s+tekstowe\s+plikow\s+"+PATH+r"\s+(?:i|oraz)\s+"+PATH+r"[?!]?",text.strip())
    return tuple(m.groups()) if m else None
def report(a,b):
    if any("-----BEGIN " in x and "PRIVATE KEY-----" in x for x in (a,b)):return "Plik może zawierać prywatny klucz; nie pokazuję treści."
    def lines(s):
        if not s:return []
        rows=re.split(r"\r\n|\r|\n",s)
        return rows[:-1] if s.endswith(("\r","\n")) else rows
    x,y=lines(a),lines(b)
    if len(x)>400 or len(y)>400:return "Porównanie tekstowe ograniczam do 400 wierszy w każdym pliku. Użyj krótszych modułów."
    n,m=len(x),len(y);dp=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n-1,-1,-1):
        for j in range(m-1,-1,-1):dp[i][j]=1+dp[i+1][j+1] if x[i]==y[j] else max(dp[i+1][j],dp[i][j+1])
    i=j=removed=added=0;preview=[]
    while i<n or j<m:
        if i<n and j<m and x[i]==y[j]:i+=1;j+=1;continue
        if i<n and (j==m or dp[i+1][j]>=dp[i][j+1]):
            removed+=1
            if len(preview)<20:preview.append(f"- A:{i+1}: {scrub(x[i])[:120]}")
            i+=1
        else:
            added+=1
            if len(preview)<20:preview.append(f"+ B:{j+1}: {scrub(y[j])[:120]}")
            j+=1
    out=f"Różnice tekstowe: usunięte z A {removed}; dodane w B {added}; wspólne wiersze {dp[0][0]}."
    if preview:out+="\n"+"\n".join(preview)
    if added+removed>20:out+="\nPokazano pierwszych 20 zmian."
    return out+"\nPorównuję treść wierszy, nie zakończenia linii ani układ plików binarnych. Nie uruchamiam ani nie zmieniam kodu."
def run(w,req):
    a,b=req
    if a==b:raise ValueError("Wybierz dwa różne pliki.")
    return report(w.read(a),w.read(b))
