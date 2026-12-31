package pl.localagent.ai;
import java.util.function.IntFunction;
import java.util.function.Predicate;

/** The bounded visible history may reuse its plain-text rows on a single append. */
final class ChatAppendReuse065 {
    static final int VISIBLE=24;
    static final int FALLBACK=-1;
    static int plan(Object rendered,Object previous,int before,int after,int children,
                    IntFunction<Object> beforeRow,IntFunction<Object> afterRow,Predicate<Object> plain){
        if(rendered!=previous||before<1||before>40||after!=Math.min(40,before+1))return FALLBACK;
        int previousVisible=Math.min(VISIBLE,before),nextVisible=Math.min(VISIBLE,after);
        if(children!=previousVisible)return FALLBACK;
        int overlap=nextVisible-1,previousStart=before-previousVisible;
        int priorOverlap=before-overlap,drop=priorOverlap-previousStart,nextStart=after-nextVisible;
        if(drop<0||drop>1)return FALLBACK;
        // Don't reuse complex rows (controls, source links, anchors, images,
        // reset markers) whose visibility or callbacks may depend on recency.
        for(int i=previousStart;i<before;i++)if(!plain.test(beforeRow.apply(i)))return FALLBACK;
        if(!plain.test(afterRow.apply(after-1)))return FALLBACK;
        for(int i=0;i<overlap;i++)if(beforeRow.apply(priorOverlap+i)!=afterRow.apply(nextStart+i))return FALLBACK;
        return drop;
    }
}
