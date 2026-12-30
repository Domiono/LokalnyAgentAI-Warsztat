package pl.localagent.ai;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.zip.DataFormatException;
import java.util.zip.DeflaterOutputStream;

/** Public-document index boundaries, UTF-8, corruption and cooperative cancellation. */
public final class TestInventory059 {
    static final String ROOT="https://docs.example.org/en/";
    static final String HEADER="# Sphinx inventory version 2\n# Project: example\n# Version: 1\n"
        +"# The remainder of this file is compressed using zlib.\n";
    static final String BEGIN="guide std:doc -1 guide.html#start ";
    static final String ROW=BEGIN+"Łódź glTF model";
    static final String OTHER="export std:label -1 guide.html#further Export textures";
    static final String FINAL="last std:doc -1 last.html -";

    static byte[] encode(String data,int extra)throws Exception {
        ByteArrayOutputStream bytes=new ByteArrayOutputStream();
        bytes.write(HEADER.getBytes(StandardCharsets.UTF_8));
        try(DeflaterOutputStream zip=new DeflaterOutputStream(bytes)){
            zip.write(data.getBytes(StandardCharsets.UTF_8));
            byte[] filler=new byte[16384];
            Arrays.fill(filler,(byte)'x');
            for(int i=0;i<extra;i+=filler.length)zip.write(filler,0,Math.min(extra-i,filler.length));
        }
        return bytes.toByteArray();
    }

    static void denied(byte[] raw)throws Exception {
        try {
            OfficialDocs.parse(ROOT,raw);
            throw new AssertionError("invalid index accepted");
        } catch(IOException|DataFormatException expected) {}
    }

    static String fill(int n,char c) {
        char[] result=new char[n];
        Arrays.fill(result,c);
        return new String(result);
    }

    public static void main(String[] args)throws Exception {
        byte[] raw=encode(fill(65534-BEGIN.length(),'x')+"\n"+ROW+"\r\n"+OTHER+"\r"
            +ROW.replace("Łódź","wrong")+"\n"+"outside std:doc -1 ../other.html Outside root\n"+FINAL,0);
        List<OfficialDocs.Row> records=OfficialDocs.parse(ROOT,raw);
        if(records.size()!=3||!records.get(0).label.equals("Łódź glTF model")
                ||!records.get(1).url.equals(ROOT+"guide.html")||!records.get(2).label.equals("last"))
            throw new AssertionError("line boundaries or duplicate handling");
        if(!OfficialDocs.parse(ROOT+"new/",raw).get(0).url.equals(ROOT+"new/guide.html"))
            throw new AssertionError("crossed roots");
        raw=encode(ROW+fill(150000,'x')+"\n"+FINAL,0);
        if(!OfficialDocs.parse(ROOT,raw).get(0).name.equals("last"))throw new AssertionError("oversized line");
        raw=encode(fill(99999,'\n')+ROW+"\n"+FINAL,0);
        records=OfficialDocs.parse(ROOT,raw);
        if(records.size()!=1||!records.get(0).name.equals("guide"))throw new AssertionError("entry limit");
        denied(Arrays.copyOf(raw,raw.length-4));
        denied(Arrays.copyOf(raw,raw.length+1));
        raw[raw.length-1]^=1;
        denied(raw);
        denied(encode(ROW+"\n"+fill(100000,'\n'),OfficialDocs.INFLATED));
        AtomicInteger checks=new AtomicInteger();
        try {
            OfficialDocs.parse(ROOT,encode(ROW+"\n",500000),()->{
                if(checks.incrementAndGet()==4)throw new ResearchStop059.Cancelled();
            });
            throw new AssertionError("not cancelled");
        } catch(ResearchStop059.Cancelled expected) {}
        if(checks.get()!=4)throw new AssertionError("continued after cancellation");
        System.out.println("PASS: bounded Sphinx index, split UTF-8, distinct labels, corrupt tail and cancellation");
    }
}
