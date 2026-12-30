package pl.localagent.ai;

/** Regression corpus paired with test_writing059.py. No model or filesystem calls. */
public final class TestWriting059 {
    private static final String[] WRITING = {
        "Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach.",
        "Napisz opis lasu w pięciu słowach.",
        "Bob, czy możesz mi napisać jedno zdanie o lesie?",
        "Hej Bobie, mógłbyś napisać dla mnie trzy zdania o górach?",
        "Napisz po polsku dwa krótkie zdania o morzu.",
        "Napisz jedno zdanie.",
        "Napisz w pięciu słowach opis lasu.",
        "Napisz w jednym zdaniu opis rzeki.",
        "Napisz trzy albo cztery zdania o wiośnie.",
        "Napisz 5 zdań o psach.",
        "Napisz dwa lub trzy krótkie zdania.",
        "Napisz dokładnie pięć zdań.",
        "Ułóż mi krótką bajkę.",
        "Opowiedz mi na dobranoc bajkę o smoku.",
        "Stwórz prosty opis zdjęcia.",
        "Czy mogłabyś napisać mi grzeczną wiadomość do klienta?",
        "Pomóż mi napisać wiadomość o opóźnieniu.",
        "Napisz e-mail do klienta.",
        "Napisz SMS do znajomego.",
        "Napisz mi maila z podziękowaniem.",
        "Zredaguj odpowiedź na wiadomość.",
        "Napiszesz dla mnie opowiadanie?",
        "Napisz o lesie.",
        "Napisz mi coś o zmierzchu.",
        "Napisz wiersz o kodowaniu.",
        "Napisz artykuł jak sprawdzić składnię pliku app.py.",
        "Przygotuj profesjonalne ogłoszenie o szkoleniu.",
        "Wymyśl nowe życzenia na urodziny.",
        "Napisz list do kolegi.",
        "Zredaguj tekst: Nie będzie mnie w domu.",
        "Sparafrazuj ten tekst: Naprawdę warto.",
        "Streść poniższy tekst: Za górami...",
        "Przygotuj zwięzłe podsumowanie.",
        "Napisz formalną notatkę.",
        "Wymyśl dialog dwóch osób.",
        "Sformułuj krótkie zaproszenie.",
        "Opowiedz mi historię o wyspie.",
        "Napisz krótkie opowiadanie o grze 3D.",
        "NAPISZ   MI\nJEDNO   ZDANIE.",
        "Napisz tekst o projektowaniu aplikacji."
    };
    private static final String[] OTHER = {
        "Napisz funkcję zwracającą tekst.",
        "Napisz funkcję w Pythonie, która zwraca jedno zdanie.",
        "Napisz krótki skrypt, który pokaże opis lasu.",
        "Napisz program do liczenia słów.",
        "Napisz do pliku.",
        "Napisz do pliku app.py funkcję dodawania.",
        "Napisz w pliku main.gd nową funkcję.",
        "Napisz tekst do pliku notes.txt.",
        "Napisz jedno krótkie zdanie do pliku wynik.txt.",
        "Napisz zdanie i zapisz jako a.txt.",
        "Napisz mail i wyślij go.",
        "Napisz artykuł i opublikuj go.",
        "Napisz wiersz kodu.",
        "Napisz trzy wiersze kodu w Pythonie.",
        "Napisz wiersz poleceń.",
        "Napisz wiersz 12 w pliku foo.py.",
        "Napisz listę funkcji projektu.",
        "Napisz mi kod.",
        "Napisz testy.",
        "Napisz opis.py",
        "Utwórz plik opis.md.",
        "Stwórz teksturę cegły.",
        "Stwórz portret.",
        "Stwórz model 3D.",
        "Sprawdź składnię pliku app.py.",
        "Zaprogramuj dialog w Pythonie.",
        "Popraw ten kod.",
        "Czy umiesz napisać skrypt?",
        "Nie napisz tego.",
        "Usuń wiersz w pliku.",
        "Zapisz tekst.",
        "Pokaż opis.",
        "Pamiętasz tamto zdanie?",
        "Zapisz rozmowę jako TXT.",
        "Przetłumacz skrypt na C++.",
        "Napisz do mnie kiedy skończysz.",
        "Napisz mail.py.",
        "Co robi ten kod?"
    };
    private static final String[] FOLLOW = {
        "A teraz w pięciu słowach.",
        "Tylko dwa zdania.",
        "Jeszcze krócej proszę.",
        "Napisz krócej.",
        "Zrób to prościej.",
        "Bardziej naturalnie.",
        "Napisz to inaczej.",
        "Bez wstępu.",
        "Napisz od nowa.",
        "Kontynuuj historię.",
        "Popraw to.",
        "Co było dalej?",
        "Skróć tekst.",
        "Rozwiń opis.",
        "Jeszcze jedna.",
        "Teraz w 5 słowach."
    };

    private static int checked;
    private static void check(boolean ok, String text) {
        if (!ok) throw new AssertionError(text);
        checked++;
    }

    public static void main(String[] args) {
        for (String text : WRITING) check(NaturalChat.writing(text), text);
        for (String text : OTHER) {
            check(!NaturalChat.writing(text), text);
            check(!NaturalChat.writingFollowup(text, "writing"), text);
        }
        for (String text : FOLLOW) {
            check(NaturalChat.writingFollowup(text, "writing"), text);
            for (String kind : new String[]{null, "", "web", "patch", "project_read"})
                check(!NaturalChat.writingFollowup(text, kind), text);
        }
        System.out.println("PASS TestWriting059 checks=" + checked);
    }
}
