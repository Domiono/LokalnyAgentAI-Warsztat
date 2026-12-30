ORIGINAL=b'extends Node\nconst UI_SPEED: float = 2.5 # menu animation\nconst OTHER = 2.5\nfunc _ready():\n\tpass\n'
ORIGINAL=ORIGINAL.replace(b'\n',b'\r\n')
EXPECTED=ORIGINAL.replace(b'UI_SPEED: float = 2.5',b'UI_SPEED: float = 3.5')
