package pl.localagent.ai;
import java.io.*;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicBoolean;
import org.json.*;

public final class TestModelStop059 {
    static int checks;
    static void expect(boolean ok) { checks++; if (!ok) throw new AssertionError("case "+checks); }
    static class Standin extends Process {
        volatile int calls;
        public void destroy(){calls++;}
        public Process destroyForcibly(){destroy();return this;}
        public InputStream getInputStream(){return null;}
        public OutputStream getOutputStream(){return null;}
        public InputStream getErrorStream(){return null;}
        public int exitValue(){return 0;}
        public int waitFor(){return 0;}
    }
    static JSONObject row(String role,String text)throws Exception{
        return new JSONObject().put("role",role).put("content",text);
    }
    public static void main(String[] args)throws Exception{
        Standin a=new Standin(), b=new Standin();
        ModelStop059 stop=new ModelStop059(a);
        expect(!stop.request(b));stop.check();
        expect(stop.request(a));expect(!stop.request(a));
        try {stop.check();throw new AssertionError();}catch(InterruptedException expected){expect(true);}
        expect(stop.finish() && a.calls==1 && b.calls==0);
        ModelStop059 finished=new ModelStop059(b);
        expect(!finished.finish() && !finished.request(b) && b.calls==0);
        JSONObject marker=row("assistant", ModelStop059.MESSAGE)
                .put("anchor",new JSONObject().put("kind",ModelStop059.KIND));
        JSONArray history=new JSONArray().put(row("user","first")).put(row("assistant","answer"))
                .put(row("user","aborted")).put(marker).put(row("user","next"));
        JSONArray kept=ModelStop059.context(history);
        expect(kept.length()==3 && history.length()==5 && !kept.toString().contains("aborted"));
        expect(!ChatProtocol.conversation(kept).toString().contains(ModelStop059.MESSAGE));
        expect(ModelStop059.context(new JSONArray().put(marker)).length()==0);
        expect(ModelStop059.context(new JSONArray().put(row("user","reset").put("context_reset",true)).put(marker)).length()==1);
        for(int i=0;i<80;i++){
            Standin p=new Standin();
            ModelStop059 ticket=new ModelStop059(p);
            CountDownLatch gate=new CountDownLatch(1);
            AtomicBoolean accepted=new AtomicBoolean();
            Thread stopper=new Thread(()->{
                try {gate.await();}catch(InterruptedException ex){throw new AssertionError();}
                accepted.set(ticket.request(p));
            });
            stopper.start();gate.countDown();
            if(i%2==0)Thread.yield();
            boolean stopped=ticket.finish();stopper.join();
            expect(stopped==accepted.get() && p.calls==(stopped?1:0));
            expect(!ticket.request(p) && !ticket.request(b) && b.calls==0);
        }
        System.out.println("PASS "+checks+" checks of process ownership, late cancellation, history and races");
    }
}
