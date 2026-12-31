package pl.localagent.ai;
import org.json.*;

/** Restore only current-history research, never search again or cross reset. */
final class ResearchResume054 {
    static final String HINT = "\nJeśli chcesz sprawdzić wcześniejsze odczyty, napisz „Wróć do ostatnich potwierdzonych źródeł”.";

    static boolean confirmedOnly(String text) {
        return ResearchPolicy.fold(text).matches(
            "(?:wroc do ostatnich potwierdzonych zrodel|pokaz ostatnie potwierdzone zrodla)[.!?]*");
    }

    static boolean requested(String text) {
        return confirmedOnly(text)||ResearchPolicy.fold(text).matches(
            "(?:wroc do ostatniego (?:researchu|wyszukiwania)|wznow ostatni research|pokaz ostatni research)[.!?]*");
    }

    private static boolean emptyAttempt(JSONObject anchor) {
        // Never skip an incomplete history record or a partial successful read.
        Object round=anchor.opt("research_round");
        if(!(Integer.valueOf(1).equals(round)||Long.valueOf(1L).equals(round)))return false;
        for(String key:new String[]{"sources","read_sources","research_seen","research_all"}) {
            JSONArray rows=anchor.optJSONArray(key);
            if(rows==null||rows.length()!=0)return false;
        }
        return true;
    }

    static ResearchBundle054.Result latest(JSONArray history)throws JSONException {
        return latest(history,false);
    }

    static ResearchBundle054.Result latest(JSONArray history,boolean confirmed)throws JSONException {
        boolean skipped=false;
        for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--) {
            JSONObject row=history.optJSONObject(i);
            if(row==null)continue;
            if(row.optBoolean("context_reset",false))break;
            if(!"assistant".equals(row.optString("role")))continue;
            JSONObject a=row.optJSONObject("anchor");
            if(a==null||!"research".equals(a.optString("kind")))continue;
            if(!(a.opt("research_query") instanceof String))break;
            if(a.optBoolean(ResearchCheckpoint068.KEY)){
                ResearchBundle054.Result kept=ResearchCheckpoint068.result(a);
                if(kept.evidence!=null)return new ResearchBundle054.Result("Przywróciłem ukończone odczyty przerwanego researchu, bez internetu.\n"+kept.text,kept.evidence);
                break;
            }
            if(confirmed&&emptyAttempt(a)) {
                skipped=true;
                continue;
            }
            if(ResearchBundle054.rows(a.optJSONArray("research_all"),null,a.getString("research_query")).length()==0)
                break;
            ResearchBundle054.Result bundle=ResearchBundle054.combine(a);
            JSONArray sources=bundle.evidence==null?null:bundle.evidence.optJSONArray("read_sources");
            if(sources==null||sources.length()==0)break;
            String label;
            if(skipped)label="Przywróciłem wcześniejsze źródła. Ostatnia próba nie dała odczytu. "
                +"Te fragmenty mogą dotyczyć innego pytania.";
            else if(confirmed)label="Przywróciłem ostatnie potwierdzone odczyty z historii rozmowy.";
            else label="Wróciłem do ostatniego zachowanego researchu.";
            return new ResearchBundle054.Result(label+"\n"+bundle.text,bundle.evidence);
        }
        return new ResearchBundle054.Result("Nie ma potwierdzonego researchu do wznowienia w bieżącej historii.",null);
    }
}
