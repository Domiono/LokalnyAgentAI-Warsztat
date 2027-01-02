package pl.localagent.ai;

import java.io.File;
import java.io.IOException;
import java.util.Objects;

/** Explicit idle setup control only. Never resolves or signals a numeric PID. */
final class ExplicitModelStop074 {
    interface Current {
        Process owner();
        File selected();
        boolean unavailable();
    }
    interface Stop {void run() throws Exception;}
    static final String HELD="Nie potwierdziłem zwolnienia procesu modelu. Wybrany model pozostaje bez zmian; nie uruchamiam drugiego.";
    static void confirm(Process owner,File selected,Current current,Stop stop)throws Exception {
        if(current.unavailable()||current.owner()!=owner||!Objects.equals(selected,current.selected()))throw new IOException(HELD);
        stop.run();
        if((owner!=null&&owner.isAlive())||current.owner()!=null||!Objects.equals(selected,current.selected()))throw new IOException(HELD);
    }
    static boolean retryFresh(boolean closed,boolean hidden,long requested,long current,File expected,File selected){
        return !closed&&!hidden&&requested==current&&Objects.equals(expected,selected);
    }
}
