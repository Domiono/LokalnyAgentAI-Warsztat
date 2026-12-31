FILES={"main.py":b"from old_rates import calc, total # local module\nprint(calc(2))\n","rates_new.py":b"def calc(x):\n    return x * 2\ndef total(xs):\n    return sum(xs)\n","unrelated.py":b"def calc(x):\n    return x\n","requirements.txt":b"# no packages\n"}
Q="Napraw brakujacy lokalny import old_rates w main.py"
EXPECTED="Znalazłem jeden lokalny plik rates_new.py z definicjami: calc, total"
CHANGED=FILES["main.py"].replace(b"old_rates",b"rates_new")
