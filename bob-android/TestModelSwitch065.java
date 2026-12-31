package pl.localagent.ai;
import java.io.IOException;

public final class TestModelSwitch065 {
    public static void main(String[] args)throws Exception{
        if(!ModelSwitch065.releaseBeforeCheck(true,false,true,false))throw new AssertionError("different model requires releasing old");
        if(!ModelSwitch065.releaseBeforeCheck(true,true,false,true))throw new AssertionError("not ready process must stop");
        if(!ModelSwitch065.releaseBeforeCheck(true,true,true,false))throw new AssertionError("missing target must stop");
        if(ModelSwitch065.releaseBeforeCheck(true,true,true,true))throw new AssertionError("no need to reload current ready model");
        if(ModelSwitch065.releaseBeforeCheck(false,false,false,false))throw new AssertionError("no process to release");
        long gib=1024L*1024*1024;
        ModelSwitch065.requireRam(5*gib,ModelProfiles.BIELIK_SMALL.size);
        reject(5*gib,ModelProfiles.BIELIK_LARGE.size);
        reject(5*gib,ModelProfiles.BIELIK_COMPACT.size);
        ModelSwitch065.requireRam(8*gib,ModelProfiles.BIELIK_LARGE.size);
        reject(gib,ModelProfiles.BIELIK_SMALL.size);
        System.out.println("PASS: release only wrong/stale process, recheck after release and after delayed consent using real profile estimates");
    }
    static void reject(long free,long size)throws Exception{
        try{ModelSwitch065.requireRam(free,size);throw new AssertionError("Unsafe transfer");}
        catch(IOException expected){if(!expected.getMessage().contains("Poprzedni wybór modelu zachowany"))throw expected;}
    }
}
