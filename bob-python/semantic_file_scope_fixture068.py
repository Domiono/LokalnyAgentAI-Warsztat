from measurement_follow_fixture067 import FILES as FIX
FILES={"Dzwiek.wav":FIX["Dzwiek.wav"],"kody_dostepowe.wav":b"private test sentinel","Prywatne.wav":b"private test sentinel","Tabela.csv":FIX["Dane.csv"]}
PRIVATE_NAMES=("Prywatne.wav","Private.wav","osobiste_nagranie.wav","dane_osobowe.wav","poufne/Dzwiek.wav","personal_data/zapis.wav")
FILES.update({n:b"private test sentinel; metadata only" for n in PRIVATE_NAMES})
STEPS=[
 ("Dźwięk trzeszczy w tym projekcie","1/1 ma odczyt"),
 ("Sprawdź strukturę tabeli z tego projektu","1/1 ma odczyt"),
 ("Sprawdz nagranie w tym projekcie","Który sprawdzić?"),
 ("1","nie odczytałem treści"),
 ("2","1/1 ma odczyt"),
 ("Sprawdź dźwięk w tym projekcie","Który sprawdzić?"),
 ("2","Lista plików zmieniła się"),
 ("Sprawdź dźwięk w tym projekcie i wyślij na GitHub","Nie rozpocząłem planu"),
 ("Sprawdź dźwięk w tym projekcie","1/1 ma odczyt"),
]
MUTATIONS={2:{"A.mp3":b"unsupported test sentinel"},6:{"Inny.wav":FIX["Dzwiek2.wav"]},8:{"A.mp3":None,"Inny.wav":None}}
