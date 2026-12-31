"""Warm ordinary-turn admission only; never interrupt already sent inference."""
MESSAGE=("Nie wysłałem pytania do modelu: dwa kolejne pomiary wykazały bardzo mało wolnego RAM-u. "
         "Zwolniłem model z pamięci. Zamknij inne aplikacje i wyślij pytanie ponownie. Nie zmieniam wybranego modelu.")
UNCERTAIN=("Nie wysłałem pytania przy bardzo małej pamięci. Nie potwierdziłem zwolnienia procesu modelu. "
           "Sprawdź stan RAM-u przed ponowną próbą; wybrany model pozostaje bez zmian.")
CANCELLED="Przerwano sprawdzanie pamięci przed wysłaniem pytania do modelu. Nie wysłałem pytania."
class WarmPressure(ValueError):pass
