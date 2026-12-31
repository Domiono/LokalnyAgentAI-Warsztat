FILES={"Price.py":b"def discount(a,b):\n    return a*(1-b)\n","Tests.csv":b"a;b;expected\n100;20;80\n200;10;180\n100;0;100\n100;1;0\n"}
Q="Przetestuj poprawke z testami z pliku Tests.csv"
PREP="Popraw rabat w pliku Price.py zeby 20 oznaczalo 20 procent"
EXPECTED="przed 2/4, po 3/4; poprawione 2; regresje 1; niepotwierdzone 0"
