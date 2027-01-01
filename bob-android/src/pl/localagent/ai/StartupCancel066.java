package pl.localagent.ai;
import java.io.IOException;

/** Ticket for one cold conversation startup, before a concrete process exists. */
final class StartupCancel066 {
    private Process owner;
    private boolean cancelled, complete, cooperative;
    synchronized void bind(Process process)throws IOException{
        if(process==null||owner!=null||complete)throw new IOException("Nieprawidłowy proces ładowania.");
        owner=process;
        if(cancelled){if(!cooperative)destroy(owner);throw new IOException(ModelStop059.MESSAGE);}
    }
    synchronized boolean request(Process current){
        if(cancelled||complete||(owner!=null&&owner!=current))return false;
        cancelled=true;
        if(owner!=null)destroy(owner);
        return true;
    }
    /** Setup-only signal: never stop a Process on the caller/UI thread. */
    synchronized boolean requestCooperative(Process current){
        if(cancelled||complete||(owner!=null&&owner!=current))return false;
        cooperative=true;cancelled=true;return true;
    }
    synchronized void check()throws IOException{if(cancelled)throw new IOException(ModelStop059.MESSAGE);}
    synchronized boolean finish(){complete=true;return cancelled;}
    private static void destroy(Process process){try{process.destroyForcibly();}catch(RuntimeException e){try{process.destroy();}catch(RuntimeException ignored){}}}
}
