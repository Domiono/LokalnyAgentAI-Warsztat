package pl.localagent.ai;
import java.io.IOException;
/** Consecutive severe system pressure while starting only. */
final class StartupPressure066{
    static final long FLOOR=384L*1024*1024, INTERVAL=750;
    static final String MESSAGE="Przerwałem ładowanie modelu: dwa kolejne pomiary wykazały bardzo mało wolnego RAM-u. Zamknij inne aplikacje i spróbuj ponownie. Nie zmieniam wybranego modelu ani jego pliku.";
    static final String UNCERTAIN="Przerwałem ładowanie przy małej pamięci, ale nie potwierdziłem zwolnienia procesu modelu. Zamknij inne aplikacje i sprawdź stan pamięci.";
    static final class Pressure extends IOException{Pressure(){super(MESSAGE);}}
    private long first=-1;
    boolean observe(long now,long available,boolean systemLow)throws Pressure{
        // Android confirms pressure through both measured bytes and OS flag.
        if(!systemLow||available<0||available>FLOOR){first=-1;return false;}
        if(first<0)first=now;
        else if(now-first>=INTERVAL)throw new Pressure();
        return true;
    }
}
