"""Synthetic story and model boundary; this fixture does not measure model quality."""
import json,re
import writing_revision066 as w
START="Napisz krótką bajkę o Lenie i latarni."
P1="Lena szla wzdluz jeziora, kiedy zobaczyla stara latarnie."
P2="W srodku znalazla malego kota. Razem weszli po schodach."
P3="Nad ranem latarnia zgasla, a Lena wrocila do domu samotnie."
DRAFT="\n\n".join((P1,P2,P3))
Q1="Zmien zakonczenie, zeby bylo bardziej pogodne"
R1="Nad ranem Lena zabrała kota do domu. Od tej pory razem oglądali wschody słońca."
V1="\n\n".join((P1,P2,R1))
Q2="Zrob pierwszy akapit bardziej tajemniczy"
R2="Lena szła wzdłuż jeziora, gdy w oddali zamigotało tajemnicze światło starej latarni."
V2="\n\n".join((R2,P2,R1))
QB="Przeredaguj akapit 2, zeby byl krotszy"
BAD=V2 # deliberately whole story return, must not be accepted as one paragraph
Q3="Dodaj wiecej dialogow"
R3="Lena szła nad jezioro. „Co to za światło?” spytała. W latarni znalazła kota. „Wracamy razem!” powiedziała."
MIXED="Zmien zakonczenie i zapisz jako plik"
CASES=[(Q1,DRAFT,"akapit 3",R1),(Q2,V1,"akapit 1",R2),(QB,V2,"akapit 2",BAD),(Q3,V2,"całość",R3)]
class Writer:
 def __init__(self):self.calls=[];self.writing_calls=[]
 def write_text(self,messages):
  if messages[0]["content"] not in (w.SYSTEM,w.PART_SYSTEM):
   self.writing_calls.append(messages)
   assert START in messages[-1]["content"],messages
   return DRAFT
  idx=len(self.calls);assert idx<len(CASES),messages
  q,body,scope,out=CASES[idx]
  n=0 if scope=="całość" else int(scope.split()[-1])
  assert messages==w.messages(body,n,q),messages
  self.calls.append(messages)
  return out
 def complete(self,*arg):raise AssertionError("Unexpected code/tool request")
