"""Fresh synthetic ordinary UI gate; no model, project, or private user data."""
STEPS=(
 ("Zapamietaj, ze lubie zielone kubki.","Zapamiętałem",["lubie zielone kubki."]),
 ("Zapamietaj, ze mam na imie Iga.","Zapamiętałem",["mam na imie Iga.","lubie zielone kubki."]),
 ("Jak mam na imie?","Masz na imię Iga.",["mam na imie Iga.","lubie zielone kubki."]),
 ("Skad o tym wiesz?","Skorzystałem z Twojej notatki „mam na imie Iga”.",["mam na imie Iga.","lubie zielone kubki."]),
 ("Zamiast tego, zapamietaj, ze mam na imie Lena.","Poprawiłem pamięć",["mam na imie Lena.","lubie zielone kubki."]),
 ("Jakie jest moje imie?","Masz na imię Lena.",["mam na imie Lena.","lubie zielone kubki."]),
 ("Pokaz mi te notatke.","Skorzystałem z Twojej notatki „mam na imie Lena”.",["mam na imie Lena.","lubie zielone kubki."]),
 ("Zamiast tego, zapamietaj, ze moj kot ma na imie Puszek.","Niczego nie zmieniłem",["mam na imie Lena.","lubie zielone kubki."]),
 ("Zapamietaj, ze nazywam sie Lena.","Zapamiętałem",["nazywam sie Lena.","mam na imie Lena.","lubie zielone kubki."]),
 ("Jak mam na imie?","Masz na imię Lena.",["nazywam sie Lena.","mam na imie Lena.","lubie zielone kubki."]),
 ("Skad o tym wiesz?","Nie mogę wskazać jednej aktualnej notatki.",["nazywam sie Lena.","mam na imie Lena.","lubie zielone kubki."]),
 ("Zamiast tego, zapamietaj, ze mam na imie Tosia.","Niczego nie zmieniłem",["nazywam sie Lena.","mam na imie Lena.","lubie zielone kubki."]),
 ("Usun zapamietane informacje","Usunąłem zapamiętane informacje",[]),
 ("Zapamietaj, ze mam na imie Emil.","Zapamiętałem",["mam na imie Emil."]),
 ("Zapamietaj, ze nie mam na imie Emil.","Zapamiętałem",["nie mam na imie Emil.","mam na imie Emil."]),
 ("Jak mam na imie?","Mam zapisane różne imiona.",["nie mam na imie Emil.","mam na imie Emil."]),
 ("Skad o tym wiesz?","Nie mogę wskazać jednej aktualnej notatki.",["nie mam na imie Emil.","mam na imie Emil."]),
 ("Zamiast tego, zapamietaj, ze mam na imie Igor.","Niczego nie zmieniłem",["nie mam na imie Emil.","mam na imie Emil."]),
 ("Usun zapamietane informacje","Usunąłem zapamiętane informacje",[]),
 ("Zapamietaj, ze mam na imie Ola.","Zapamiętałem",["mam na imie Ola."]),
 ("Jak mam na imie?","Masz na imię Ola.",["mam na imie Ola."]),
)
# Explicit stale-state QA injection occurs after the previous visible answer:
# change ONLY saved synthetic owner note while leaving old anchored history.
STALE_NOTES=["mam na imie Ewa."]
STALE=(
 ("Skad o tym wiesz?","Nie mogę wskazać jednej aktualnej notatki.",STALE_NOTES),
 ("Zamiast tego, zapamietaj, ze mam na imie Ula.","Niczego nie zmieniłem",STALE_NOTES),
 ("Jak mam na imie?","Masz na imię Ewa.",STALE_NOTES),
 ("Zacznijmy od nowa","Zaczynamy od nowa",STALE_NOTES),
 ("Zamiast tego, zapamietaj, ze mam na imie Ula.","Niczego nie zmieniłem",STALE_NOTES),
)
EMPTY=(
 ("Jak mam na imie?","Nie mam zapisanego imienia.",[]),
 ("Skad o tym wiesz?","Nie mogę wskazać jednej aktualnej notatki.",[]),
 ("Zamiast tego, zapamietaj, ze mam na imie Ula.","Niczego nie zmieniłem",[]),
)
def fact(q):return q in ("Jak mam na imie?","Jakie jest moje imie?","Skad o tym wiesz?","Pokaz mi te notatke.")
