"""Synthetic PCM exact frame fixtures for real UI gates."""
import struct
from measurement_follow_fixture067 import FILES as FIX
def pcm(samples,channels=1,rate=8000):
 data=struct.pack("<"+"h"*len(samples),*samples)
 return b"RIFF"+struct.pack("<I",36+len(data))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,channels,rate,rate*channels*2,channels*2,16)+b"data"+struct.pack("<I",len(data))+data
FILES={"Nagranie.wav":pcm([0,0,1200,0,-8,32767,0,0,0]),"Dane.csv":FIX["Dane.csv"],"Stereo.wav":pcm([0,0,1,-2,0,0],2),"nagranie-bez-ciszy.wav":b"occupied sentinel"}
EXPECTED=pcm([1200,0,-8,32767]);STEREO=pcm([1,-2],2)
OUT="nagranie-bez-ciszy-2.wav";TAMPER=b"changed synthetic copy, never rewrite"
PRE=[("Sprawdź Nagranie.wav i Dane.csv","2/2 ma odczyt"),("Usuń ciszę z początku i końca","Tak, zrób kopię"),("Tak, zrób kopię i wyślij","Nie potwierdziłem jednego lokalnego celu"),("Tak, zrób kopię","Zapisano nową kopię WAV "+OUT)]
CONTROL=[("I jak idzie?","Zapis kopii WAV został wcześniej potwierdzony"),("Sprawdź zapis kopii WAV","Sprawdziłem istniejącą kopię WAV "+OUT)]
POST=[("Sprawdź Nagranie.wav i Stereo.wav","2/2 ma odczyt"),("Wytnij ciszę z obu brzegów jako Wynik.wav","Które wcześniejsze nagranie przyciąć?"),("2 i wyślij","Nie potwierdziłem jednego lokalnego celu"),("2","Zapisano nową kopię WAV Wynik.wav")]
