FILES={'list.csv':'Kod;Nazwa;Opis\r\n"001";"Łódź";"=1+2"\r\n"002";"Test ""A""";"linia 1\r\nlinia 2"\r\n'.encode(),'bad.csv':b'a;a\n1;2\n','existing.json':b'{"existing":true}'}
EXPECTED=[{"Kod":"001","Nazwa":"Łódź","Opis":"=1+2"},{"Kod":"002","Nazwa":'Test "A"',"Opis":"linia 1\nlinia 2"}]
