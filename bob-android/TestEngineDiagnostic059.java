package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;

public class TestEngineDiagnostic059 {
    static int checks=0;
    static void check(boolean ok){if(!ok)throw new AssertionError(checks);checks++;}
    public static void main(String[] args)throws Exception{
        File temp=System.getProperty("java.vm.name","").contains("Dalvik")?new File("/data/local/tmp"):null;
        File log=File.createTempFile("bob-diagnostic-",".log",temp);
        try{
            for(String[] pair:new String[][]{
                    {"out of memory",EngineDiagnostic059.RAM},{"std::bad_alloc",EngineDiagnostic059.RAM},
                    {"cannot allocate memory",EngineDiagnostic059.RAM},{"failed to allocate",EngineDiagnostic059.RAM},
                    {"invalid magic",EngineDiagnostic059.CORRUPT},{"unexpected end of file",EngineDiagnostic059.CORRUPT},
                    {"Address already in use",EngineDiagnostic059.CONFLICT},{"EADDRINUSE",EngineDiagnostic059.CONFLICT},
                    {"unknown",EngineDiagnostic059.GENERIC}}){
                try(FileOutputStream file=new FileOutputStream(log)){
                    file.write("invalid gguf".getBytes(StandardCharsets.UTF_8));
                    file.write(new byte[50000]);
                    file.write(("PRIVATE_QA "+pair[0]+" do not copy").getBytes(StandardCharsets.UTF_8));
                }
                check(EngineDiagnostic059.hint(log).equals(pair[1]));
                check(!EngineDiagnostic059.hint(log).contains("PRIVATE_QA"));
            }
        }finally{check(log.delete());}
        check(EngineDiagnostic059.hint(log).equals(EngineDiagnostic059.GENERIC));
        System.out.println("PASS limited runtime diagnostics "+checks);
    }
}
