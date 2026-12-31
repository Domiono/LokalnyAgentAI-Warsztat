package pl.localagent.ai;

import java.io.IOException;
import java.util.Locale;

/** Explicit model choice: recheck genuinely available memory before transfer. */
final class ModelSwitch065 {
    static boolean releaseBeforeCheck(boolean ownedProcessAlive,boolean sameTarget,boolean ready,boolean targetPresent){
        return ownedProcessAlive&&!(sameTarget&&ready&&targetPresent);
    }
    static void requireRam(long free,long size)throws IOException{
        if(!ModelProfiles.fitsRam(free,size)){
            throw new IOException(String.format(Locale.ROOT,
                    "Za mało wolnego RAM-u: %.2f GiB, potrzeba ok. %.2f GiB. Poprzedni wybór modelu zachowany.",
                    Math.max(0,free)/1073741824.0,ModelProfiles.estimatedRam(size)/1073741824.0));
        }
    }
}
