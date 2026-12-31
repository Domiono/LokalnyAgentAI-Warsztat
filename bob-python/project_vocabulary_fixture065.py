OLD=b"extends CharacterBody3D\nvar speed = 5\nfunc move():\n    position.x += speed\n"
CHANGED=OLD.replace(b"speed = 5",b"speed = 7")
OTHER=b"extends Node\nvar speed = 9\n"
SAVE="Nazwij plik Player.gd jako sterowanie gracza"
RANGE="Pokaz wiersze 1-2 w pliku sterowanie gracza"
NEXT="Pokaz nastepne 2 wiersze"
READ="Pokaz plik sterowanie gracza"
REPLACE="Zmien plik Other.gd jako sterowanie gracza"
REMOVE="Usun nazwe modulu sterowanie gracza"
