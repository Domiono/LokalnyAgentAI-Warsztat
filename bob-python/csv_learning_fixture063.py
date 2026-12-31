FILES={"Math.py":b"def add(a,b):\n    return a + b\n","Tests.csv":b"a;b;expected\n1;2;3\n2;4;6\n3;0;3\n","Conflict.csv":b"a;b;expected\n1;2;4\n","TooMany.csv":b"a;b;expected\n"+b"".join(f"{i};2;{i+2}\n".encode() for i in range(13))}
Q="Zapamietaj testy funkcji w pliku Math.py z pliku Tests.csv"
CONFLICT="Zapamietaj testy funkcji w pliku Math.py z pliku Conflict.csv"
TOOMANY="Zapamietaj testy funkcji w pliku Math.py z pliku TooMany.csv"
REPEAT="Powtorz testy w Math.py"
NEW=b"def add(a,b):\n    return a - b\n"
