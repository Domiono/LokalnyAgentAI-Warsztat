package pl.localagent.ai;

import java.util.concurrent.Callable;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;

/** One cooperative stop signal per running research request. No global worker interruption. */
final class ResearchStop059 {
    static final String MESSAGE = "Odczyt przerwany. Nie zapisałem niepełnej odpowiedzi. "
        + "Do wcześniejszych odczytów wrócisz poleceniem „Wróć do ostatniego wyszukiwania”.";
    private static final ThreadLocal<ResearchStop059> CURRENT = new ThreadLocal<>();
    private static final int RUNNING = 0, STOPPING = 1, FINISHED = 2;
    private final AtomicInteger state = new AtomicInteger(RUNNING);
    private ResearchCheckpoint068 publicCapture068;
    static void publicCheckpoint068(String q){ResearchStop059 run=CURRENT.get();if(run!=null)run.publicCapture068=new ResearchCheckpoint068(q);}
    static void rememberPublic068(org.json.JSONObject source){ResearchStop059 run=CURRENT.get();if(run!=null&&run.publicCapture068!=null)run.publicCapture068.remember(source);}
    org.json.JSONObject partial068(){return publicCapture068==null?null:publicCapture068.anchor();}

    static final class Cancelled extends RuntimeException {
        Cancelled() { super(MESSAGE); }
    }

    /** Returns true only for the first click, never after completion. */
    boolean request() { return state.compareAndSet(RUNNING, STOPPING); }

    /** On the UI thread, either publish one completed result or discard it. */
    boolean finish() { return state.getAndSet(FINISHED) == RUNNING; }

    static void check() {
        ResearchStop059 run = CURRENT.get();
        if (run != null && run.state.get() != RUNNING) throw new Cancelled();
    }

    /** Prevent a delayed preview from an old request being shown as a new one. */
    static void deliver(Consumer<Runnable> queue, Runnable display) {
        ResearchStop059 run = CURRENT.get();
        check();
        queue.accept(() -> {
            if (run == null || run.state.get() == RUNNING) display.run();
        });
    }

    <T> T execute(Callable<T> operation) throws Exception {
        if (CURRENT.get() != null) throw new IllegalStateException("Zagnieżdżona praca badawcza.");
        CURRENT.set(this);
        try {
            check();
            T result = operation.call();
            check();
            return result;
        } finally {
            CURRENT.remove();
        }
    }
}
