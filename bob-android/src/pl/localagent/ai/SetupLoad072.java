package pl.localagent.ai;

/** Setup-only admission; never applies to active inference or temporary coding. */
final class SetupLoad072 {
    static boolean hiddenPressure(StartupCancel066 ticket,Process current,boolean hidden,boolean critical){
        return hidden&&critical&&ticket!=null&&ticket.requestCooperative(current);
    }
    static boolean mayReplay(boolean activated,boolean closed,boolean hidden,long requested,long current){
        return activated&&!closed&&!hidden&&requested==current;
    }
}
