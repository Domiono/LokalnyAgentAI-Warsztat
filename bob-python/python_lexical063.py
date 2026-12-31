"""Bounded Python lexical check: delimiters and string endings, no execution."""
import re
from project_audit052 import read_bytes
BAD="Nie potwierdziłem odczytu pliku Python."
def request(t):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz)\s+(?:nawiasy\s+i\s+napisy|typowe\s+błędy|typowe\s+bledy)\s+w\s+pliku\s+(?:Python\s+)?([A-Za-z0-9_./-]{1,140}\.py)[?!]?",t.strip())
 return m[1] if m else None
def scan(s):
 if not isinstance(s,str) or len(s)>80000 or s.count("\n")>5000 or "\0" in s:return ("held",0,"zakres lub kodowanie")
 s=s.replace("\r\n","\n").replace("\r","\n")
 if s.count("\n")>5000:return ("held",0,"zakres lub kodowanie")
 stack=[];i=0;line=1;quote=None;triple=False;start=0
 while i<len(s):
  c=s[i]
  if quote:
   if c=="\\":
    if i+1<len(s):
     if s[i+1]=="\n":line+=1
     elif s[i+1]=="\r" and i+2<len(s) and s[i+2]=="\n":line+=1;i+=1
    i+=2;continue
   if triple and s.startswith(quote*3,i):quote=None;i+=3;continue
   if not triple and c==quote:quote=None;i+=1;continue
   if c in "\r\n" and not triple:return ("error",start,"niezamknięty napis")
   if c=="\n":line+=1
   i+=1;continue
  if c=="#":
   next=s.find("\n",i)
   if next<0:break
   i=next;continue
  if c in "'\"":
   # f-strings may contain nested replacement fields/quotes, including Python 3.12 forms.
   k=i
   while k>0 and s[k-1].isalpha():k-=1
   prefix=s[k:i].lower()
   if prefix in ("f","fr","rf","t","tr","rt"):return ("held",line,"f-string lub t-string")
   quote=c;start=line;triple=s.startswith(c*3,i);i+=3 if triple else 1;continue
  if c in "([{":
   if len(stack)>=256:return ("held",line,"limit zagnieżdżenia")
   stack.append((c,line))
  elif c in ")]}":
   if not stack or stack[-1][0]!={")":"(","]":"[","}":"{"}[c]:return ("error",line,"niedopasowany nawias "+c)
   stack.pop()
  elif c=="\\":
   if i+1<len(s) and s[i+1]=="\n":line+=1;i+=2;continue
   if s[i+1:i+3]=="\r\n":line+=1;i+=3;continue
   return ("held",line,"nietypowa kontynuacja wiersza")
  if c=="\n":line+=1
  i+=1
 if quote:return ("error",start,"niezamknięty napis")
 if stack:return ("error",stack[-1][1],"niezamknięty nawias "+stack[-1][0])
 return ("ok",0,"")
def report(s):
 status,line,detail=scan(s)
 if status=="error":out=f"Rozpoznany błąd leksykalny Python: wiersz {line}, {detail}."
 elif status=="held":out=f"Kontrola leksykalna Python niepełna: {detail}"+(f" (wiersz {line})" if line else "")+"."
 else:out="Kontrola leksykalna Python: nie wykryłem niedomkniętych nawiasów ani napisów."
 return out+" To nie pełny parser Pythona; nie potwierdza poprawności składni, wcięć ani wykonania. Nie uruchomiłem kodu i nie zmieniłem pliku."
def run(chat,path):
 try:return report(read_bytes(chat.s.w,path).decode("utf-8-sig"))
 except (OSError,ValueError,TypeError,UnicodeError):return BAD
