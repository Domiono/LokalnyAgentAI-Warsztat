FILES={
 "a.gd":'extends Node\r\nfunc _ready():\r\n\tpush_error("Brak pliku")\r\n',
 "b.py":'def run():\r\n    print("Brak pliku") # selected\r\n    print("Brak pliku") # leave unchanged\r\n    return 3\r\n',
 "c.py":'message = "Brak pliku"\n',
}
EXPECTED=FILES["b.py"].replace('print("Brak pliku") # selected','print("File missing") # selected')
