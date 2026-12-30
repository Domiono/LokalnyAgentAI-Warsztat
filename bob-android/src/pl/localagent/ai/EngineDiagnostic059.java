package pl.localagent.ai;

import java.io.*;
import java.util.Locale;
import java.nio.charset.StandardCharsets;

/** Fixed startup advice only. Never return filenames, prompt fragments or raw runtime logs. */
final class EngineDiagnostic059 {
    static final int LIMIT=16384;
    static final String RAM="Brakuje pamięci na uruchomienie. Zwolnij RAM lub wybierz mniejszy model.";
    static final String CORRUPT="Nie rozpoznałem formatu wag. Sprawdź kompletność pobranego pliku GGUF.";
    static final String CONFLICT="Port lokalny jest zajęty. Spróbuj włączyć model ponownie.";
    static final String GENERIC="Sprawdź model, pamięć i zgodność silnika.";
    static String hint(File path){
        if(!path.isFile())return GENERIC;
        try(RandomAccessFile f=new RandomAccessFile(path,"r")){
            int size=(int)Math.min(f.length(),LIMIT);
            byte[] data=new byte[size];
            f.seek(f.length()-size);
            f.readFully(data);
            String s=new String(data,StandardCharsets.UTF_8).toLowerCase(Locale.ROOT);
            if(s.contains("address already in use")||s.contains("eaddrinuse"))return CONFLICT;
            if(s.contains("out of memory")||s.contains("failed to allocate")||s.contains("cannot allocate memory")
                    ||s.contains("std::bad_alloc"))return RAM;
            if(s.contains("invalid magic")||s.contains("unexpected end of file")||s.contains("invalid gguf"))return CORRUPT;
        }catch(IOException|SecurityException ignored){}
        return GENERIC;
    }
}
