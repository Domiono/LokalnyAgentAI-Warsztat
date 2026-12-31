from python_local_import_fixture064 import FILES as BASE,Q as REPAIR,EXPECTED as REPAIR_EXPECTED
FILES={**BASE,'other.py':b"import requests as r, json\nfrom requests.auth import AuthBase\n# import rates_new\ntext='import rates_new'\nfrom .requests import foo\nvalue=__import__('requests')\n"}
STEPS=[
 ("Zapamietaj zakaz importu rates_new w tym projekcie","Zapamiętałem zakaz importu rates_new"),
 ("Zapamietaj zakaz importu requests w tym projekcie","Zapamiętałem zakaz importu requests"),
 ("Sprawdz plik other.py wedlug zapamietanych zakazow importu","2 jawnych naruszeń; niepotwierdzone konstrukcje 2"),
 ("Sprawdz plik main.py wedlug zapamietanych zakazow importu","0 jawnych naruszeń; niepotwierdzone konstrukcje 0"),
 (REPAIR,REPAIR_EXPECTED),
 ("Sprawdz poprawke wedlug zapamietanych zakazow importu","przed 0, po 1; nowe jawne naruszenia 1"),
 ("Usun zakaz importu rates_new w tym projekcie","Usunąłem zakaz importu rates_new"),
 ("Sprawdz poprawke wedlug zapamietanych zakazow importu","przed 0, po 0; nowe jawne naruszenia 0"),
 ("Usun zakaz importu requests w tym projekcie","Usunąłem zakaz importu requests"),
 ("Sprawdz poprawke wedlug zapamietanych zakazow importu","Nie mam zapamiętanych zakazów"),
]
