package pl.localagent.ai;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Small multi-file review. SAF provider does not promise atomic transactions.
 * Save every original before the first write, verify each write and best-effort
 * rollback only bytes known to be ours. Keep a recoverable private backup. */
final class GroupChanges {
    static final class Change {
        final String path;
        String assetFrom063,assetTo063,projectExamples065,codingGroupGoal068,codingGroupMarker068,codingGroupAfter068,javaImportGoal069,javaImportMarker069,javaImportAfter069;
        final byte[] original,replacement;
        Change(String path,String original,String replacement)throws IOException{
            if(path==null||path.isEmpty()||replacement==null||replacement.trim().isEmpty()||original.trim().equals(replacement.trim()))throw new IOException("Nieprawidłowa lub pusta zmiana.");
            this.path=path;this.original=original.getBytes(StandardCharsets.UTF_8);
            if(original.contains("\r\n")&&!original.replace("\r\n","").contains("\n"))replacement=replacement.replace("\r\n","\n").replace("\n","\r\n");
            this.replacement=replacement.getBytes(StandardCharsets.UTF_8);
            if(this.original.length>80000||this.replacement.length>80000)throw new IOException("Plik zbyt duży.");
        }
    }
    interface Store {
        byte[] read(String path)throws Exception;
        void write(String path,byte[] content)throws Exception;
        String backup(List<Change> changes)throws Exception;
    }
    static void validate(List<Change> changes)throws IOException{
        if(changes.size()<2||changes.size()>3)throw new IOException("Wybierz 2–3 pliki.");
        Set<String> seen=new HashSet<>();long bytes=0;
        for(Change c:changes){if(!seen.add(c.path.toLowerCase(Locale.ROOT)))throw new IOException("Powtórzony plik.");bytes+=c.original.length;}
        if(bytes>4000)throw new IOException("Grupa przekracza 4 KB źródeł.");
    }
    static void check(Store store,Change c)throws Exception{
        if(!Arrays.equals(c.original,store.read(c.path)))throw new IOException("Konflikt: "+c.path+" zmienił się po odczycie.");
    }
    interface Guard{void verify()throws Exception;}
    static String apply(Store store,List<Change> changes)throws Exception{return apply(store,changes,null,null);}
    static String apply(Store store,List<Change> changes,Guard before,Guard after)throws Exception{
        validate(changes);for(Change c:changes)check(store,c);
        String id=store.backup(changes);
        List<Change> attempted=new ArrayList<>();
        try{
            for(Change c:changes)check(store,c);
            if(before!=null)before.verify();
            for(Change c:changes){
                check(store,c);attempted.add(c);
                store.write(c.path,c.replacement);
                if(!Arrays.equals(c.replacement,store.read(c.path)))throw new IOException("Weryfikacja zapisu nie powiodła się.");
            }
            if(after!=null)after.verify();
        }catch(Exception failure){
            List<String> unresolved=new ArrayList<>();
            Collections.reverse(attempted);
            for(Change c:attempted){
                try{
                    byte[] now=store.read(c.path);
                    if(Arrays.equals(now,c.original))continue;
                    if(!Arrays.equals(now,c.replacement))throw new IOException("Nieznany stan pliku.");
                    store.write(c.path,c.original);
                    if(!Arrays.equals(c.original,store.read(c.path)))throw new IOException("Nie potwierdzono cofnięcia.");
                }catch(Exception rollback){unresolved.add(c.path);}
            }
            if(!unresolved.isEmpty())throw new IOException("Nie udało się całkowicie cofnąć zapisu: "+unresolved+". Zachowano kopię "+id+"; użyj Podgląd kopii grupy.",failure);
            throw new IOException("Grupa nie została zapisana. Cofnięto wykonane zmiany. Kopia "+id+". "+failure.getMessage(),failure);
        }
        return id;
    }
}
