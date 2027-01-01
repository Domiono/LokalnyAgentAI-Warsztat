package pl.localagent.ai;
import java.util.*;
import org.json.*;
import java.io.IOException;
/** Exact, host-only context dependency; not an authority grant or payload metadata. */
final class RequiredContext072 {
    static final String MESSAGE="Nie przekazałem pytania do modelu, bo potrzebuje poprzedniego tekstu lub wyniku w pełnej postaci. Podaj krótszy fragment i ponów pytanie albo zadaj samodzielne pytanie.";
    static final class Held extends IOException {Held(){super(MESSAGE);}}
    static final class Requirement {
        private final List<String> roles,contents;
        private Requirement(List<String> r,List<String> c){roles=Collections.unmodifiableList(new ArrayList<>(r));contents=Collections.unmodifiableList(new ArrayList<>(c));}
        static Requirement fromHost(JSONArray rows)throws Exception{
            if(rows==null||rows.length()<3||rows.length()>12)throw new Held();
            List<String> r=new ArrayList<>(),c=new ArrayList<>();int chars=0;
            for(int i=0;i<rows.length();i++){
                JSONObject row=rows.optJSONObject(i);
                if(row==null||row.length()!=2||!(row.opt("role") instanceof String)||!(row.opt("content") instanceof String))throw new Held();
                String role=row.getString("role"),text=row.getString("content");
                if(!Arrays.asList("user","assistant").contains(role)||text.isEmpty())throw new Held();
                chars+=text.length();r.add(role);c.add(text);
            }
            if(chars>32000||!"user".equals(r.get(0))||!"assistant".equals(r.get(r.size()-2))||!"user".equals(r.get(r.size()-1)))throw new Held();
            return new Requirement(r,c);
        }
        void check(JSONObject body)throws Exception{
            JSONArray rows=body==null?null:body.optJSONArray("messages");
            if(rows==null||rows.length()<roles.size())throw new Held();
            int start=rows.length()-roles.size();
            for(int i=0;i<roles.size();i++){
                JSONObject row=rows.optJSONObject(start+i);
                if(row==null||row.length()!=2||!(row.opt("role") instanceof String)||!(row.opt("content") instanceof String)
                  ||!roles.get(i).equals(row.getString("role"))||!contents.get(i).equals(row.getString("content")))throw new Held();
            }
        }
    }
    static JSONObject bounded(JSONObject body,int capacity,ContextWindow059.Counter counter,Requirement required)throws Exception{
        if(required==null)return ContextWindow059.fit(body,capacity,counter);
        if(capacity<1024||capacity>32768)throw new Held();
        required.check(body);
        JSONObject out;
        try{out=ContextWindow059.fit(body,capacity,counter);}
        catch(IOException e){if(ContextWindow059.LIMIT_MESSAGE.equals(e.getMessage())||ContextWindow059.COUNT_MESSAGE.equals(e.getMessage()))throw new Held();throw e;}
        required.check(out);
        return out;
    }
}
