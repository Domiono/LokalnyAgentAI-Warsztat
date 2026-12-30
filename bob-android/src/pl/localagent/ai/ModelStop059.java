package pl.localagent.ai;

import org.json.JSONArray;
import org.json.JSONObject;

/** One conversational turn. Only the process captured at its start may be stopped. */
final class ModelStop059 {
    static final String KIND = "interrupted_generation";
    static final String MESSAGE = "Odpowiedź przerwana. Model został zwolniony z pamięci. "
            + "Włączę go przy kolejnym pytaniu, które wymaga modelu.";
    static final String UNCERTAIN = "Odpowiedź przerwana. Nie potwierdziłem zwolnienia modelu. "
            + "Sprawdź stan pamięci przed następnym pytaniem.";

    private final Process owner;
    private boolean cancelled, complete;

    ModelStop059(Process owner) {
        if (owner == null) throw new IllegalArgumentException("Brak lokalnego procesu.");
        this.owner = owner;
    }

    synchronized boolean request(Process current) {
        if (owner != current || cancelled || complete) return false;
        cancelled = true;
        // A blocking HTTP read on the worker can take minutes. Stop only the
        // engine for this text turn, then confirm exit on the worker thread.
        try { owner.destroyForcibly(); } catch (RuntimeException ignored) {
            try { owner.destroy(); } catch (RuntimeException ignoredAgain) { }
        }
        return true;
    }

    synchronized void check() throws InterruptedException {
        if (cancelled) throw new InterruptedException(MESSAGE);
    }

    synchronized boolean finish() {
        complete = true;
        return cancelled;
    }

    // Interrupted text stays in visible history, never in the next model prompt.
    static JSONArray context(JSONArray source) {
        JSONArray kept = new JSONArray();
        for (int i = 0; i < source.length(); i++) {
            JSONObject row = source.optJSONObject(i);
            if (row == null) continue;
            JSONObject anchor = row.optJSONObject("anchor");
            if ("assistant".equals(row.optString("role")) && anchor != null
                    && KIND.equals(anchor.optString("kind"))) {
                JSONObject previous = kept.optJSONObject(kept.length() - 1);
                if (previous != null && "user".equals(previous.optString("role"))
                        && !previous.optBoolean("context_reset", false)) kept.remove(kept.length() - 1);
                continue;
            }
            kept.put(row);
        }
        return kept;
    }
}
