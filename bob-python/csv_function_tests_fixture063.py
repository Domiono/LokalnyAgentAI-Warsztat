ROWS="a;b;expected\n"+"\n".join(f"{i*2};2;{i}" for i in range(1,15))+"\n10;2;6\n10;0;0\n"
FILES={"Math.py":b"def ratio(a, b):\n    return a / b\n","Tests.csv":ROWS.encode(),"Bad.csv":b"a;b;expected\n1;2;=SUM(1)\n"}
Q="Przetestuj funkcje w pliku Math.py z testami z pliku Tests.csv"
BAD="Przetestuj funkcje w pliku Math.py z testami z pliku Bad.csv"
EXPECTED="14/16 zaliczone; błędne wyniki 1; dzielenie przez zero 1; niepotwierdzone 0"
