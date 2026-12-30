"""Synthetic local source for navigation. Never touches a user's project."""


def create(folder):
    with (folder / "mathdemo.py").open("x", encoding="utf-8", newline="\n") as out:
        out.write("def dodaj(a, b):\n"
                  "    return a + b\n"
                  "# Przeglad trzeciego wiersza\n"
                  "def pomnoz(x, y):\n"
                  "    return x * y\n"
                  "# Koniec przykladu\n")
