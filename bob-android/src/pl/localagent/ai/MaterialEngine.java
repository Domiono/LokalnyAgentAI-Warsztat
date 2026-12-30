package pl.localagent.ai;
import org.json.*;
import java.util.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.zip.*;

/** Procedural tileable texture maps. Pure Java; no model code or network. */
final class MaterialEngine {
    static double clamp(double x){return Math.max(0,Math.min(1,x));}
    static int byteValue(double x){return (int)Math.round(clamp(x)*255);}
    static final class Maps{
        final int n;
        final byte[] color,normal,rough,height;
        Maps(int n){this.n=n;color=new byte[n*n*3];normal=new byte[n*n*3];rough=new byte[n*n];height=new byte[n*n];}
    }
    static void edges(byte[] buf,int n,int channels){
        int stride=n*channels;for(int y=0;y<n;y++)System.arraycopy(buf,y*stride,buf,y*stride+stride-channels,channels);
        System.arraycopy(buf,0,buf,(n-1)*stride,stride);
    }
    static boolean edgesEqual(byte[] buf,int n,int channels){
        int stride=n*channels;for(int i=0;i<stride;i++)if(buf[i]!=buf[(n-1)*stride+i])return false;
        for(int y=0;y<n;y++)for(int j=0;j<channels;j++)if(buf[y*stride+j]!=buf[y*stride+stride-channels+j])return false;return true;
    }
    static Maps generate(JSONObject recipe)throws Exception {
        JSONObject r=MaterialProtocol.validate(recipe);
        int n=r.getInt("resolution"),period=n-1,seed=r.getInt("seed");
        int scale=(int)Math.round(r.getDouble("scale"));
        double[] base=CreativeProtocol.vector(r.getJSONArray("color"),0,1);
        SurfaceDetail059 detail=new SurfaceDetail059(r.getString("kind"),n,scale,seed,r.getDouble("roughness"));
        Maps maps=new Maps(n);
        // Keep the first two scanlines for the seam. Cycle the other three
        // through previous/current/next instead of allocating n*n floats.
        float[][] rows=new float[5][n+1];
        float[] previous=null,current=null;
        for(int y=0;y<period;y++) {
            checkInterrupted();
            float[] following=rows[y<2?y:2+(y-2)%3];
            for(int x=0;x<period;x++) {
                detail.sample(x,y);
                int i=y*n+x;
                following[x+1]=(float)clamp(detail.height);
                double tone=Math.max(0,Math.min(1.3,detail.tone));
                for(int j=0;j<3;j++)maps.color[i*3+j]=(byte)byteValue(base[j]*tone);
                maps.rough[i]=(byte)byteValue(detail.roughness);
                maps.height[i]=(byte)byteValue(following[x+1]);
            }
            following[0]=following[period];
            following[n]=following[1];
            if(y>=2)normalRow(maps,y-1,previous,current,following);
            previous=current;
            current=following;
        }
        normalRow(maps,0,current,rows[0],rows[1]);
        normalRow(maps,period-1,previous,current,rows[0]);
        edges(maps.color,n,3);edges(maps.normal,n,3);
        edges(maps.rough,n,1);edges(maps.height,n,1);
        return maps;
    }

    private static void normalRow(Maps maps,int y,float[] previous,float[] current,float[] following) {
        int i=y*maps.n*3;
        for(int x=1;x<maps.n;x++) {
            double dx=((double)current[x+1]-current[x-1])*2.4;
            double dy=((double)following[x]-previous[x])*2.4;
            double mag=Math.sqrt(dx*dx+dy*dy+1);
            maps.normal[i++]=(byte)byteValue(.5-.5*dx/mag);
            maps.normal[i++]=(byte)byteValue(.5+.5*dy/mag);
            maps.normal[i++]=(byte)byteValue(.5+.5/mag);
        }
    }

    private static void chunk(DataOutputStream out,String type,byte[] data,int offset,int size)throws IOException {
        byte[] tag=type.getBytes(StandardCharsets.US_ASCII);
        CRC32 crc=new CRC32();
        crc.update(tag);crc.update(data,offset,size);
        out.writeInt(size);out.write(tag);out.write(data,offset,size);out.writeInt((int)crc.getValue());
    }

    static byte[] png(int n,byte[] map,int channels)throws IOException {
        // Compress straight into bounded IDAT chunks. A second full compressed
        // image and its toByteArray() copy are unnecessary on a phone.
        int capacity=map.length>=1024*1024?map.length+8192:Math.min(65536,map.length);
        ByteArrayOutputStream bytes=new ByteArrayOutputStream(capacity);
        DataOutputStream out=new DataOutputStream(bytes);
        out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});
        ByteArrayOutputStream header=new ByteArrayOutputStream();
        DataOutputStream h=new DataOutputStream(header);
        h.writeInt(n);h.writeInt(n);h.writeByte(8);h.writeByte(channels==3?2:0);
        h.writeByte(0);h.writeByte(0);h.writeByte(0);
        chunk(out,"IHDR",header.toByteArray(),0,13);
        OutputStream chunks=new OutputStream(){
            @Override public void write(byte[] raw,int offset,int size)throws IOException {
                if(size>0)chunk(out,"IDAT",raw,offset,size);
            }
            @Override public void write(int value)throws IOException {
                write(new byte[]{(byte)value},0,1);
            }
        };
        try(DeflaterOutputStream zip=new DeflaterOutputStream(new BufferedOutputStream(chunks,65536))) {
            for(int y=0;y<n;y++) {
                checkInterrupted();
                zip.write(0);
                zip.write(map,y*n*channels,n*channels);
            }
        }
        chunk(out,"IEND",new byte[0],0,0);
        out.flush();
        return bytes.toByteArray();
    }

    private static void checkInterrupted() throws InterruptedIOException {
        if(Thread.interrupted()) throw new InterruptedIOException("Anulowano zapis materiału.");
    }

    private static void writeChecked(Path target, byte[] bytes) throws IOException {
        try (FileOutputStream stream = new FileOutputStream(target.toFile())) {
            stream.write(bytes);
            stream.getFD().sync();
        }
        byte[] chunk = new byte[16384];
        int offset = 0;
        try (InputStream stream = Files.newInputStream(target)) {
            int read;
            while ((read = stream.read(chunk)) != -1) {
                checkInterrupted();
                if (offset+read > bytes.length) throw new IOException("Nieprawidłowy rozmiar zapisu.");
                for (int j=0; j<read; j++) {
                    if (chunk[j]!=bytes[offset+j]) throw new IOException("Niezgodny zapis materiału.");
                }
                offset += read;
            }
        }
        if (offset!=bytes.length) throw new IOException("Niepełny zapis materiału.");
    }

    static void writeMaps(File dir, Maps m, JSONObject report) throws Exception {
        checkInterrupted();
        Path target = dir.toPath().toAbsolutePath();
        if (Files.exists(target) || Files.isSymbolicLink(target))
            throw new IOException("Katalog materiału już istnieje.");
        String[] names = {"basecolor.png", "normal.png", "roughness.png", "height.png"};
        byte[][] maps = {m.color, m.normal, m.rough, m.height};
        Path stage = Files.createTempDirectory(target.getParent(), ".pbr-");
        boolean published = false;
        try {
            for (int i=0; i<4; i++) {
                checkInterrupted();
                int channels = i<2 ? 3 : 1;
                if (!edgesEqual(maps[i], m.n, channels)) throw new IOException("Niezgodny brzeg.");
                writeChecked(stage.resolve(names[i]), png(m.n, maps[i], channels));
            }
            report.put("maps", new JSONArray(Arrays.asList(names)))
                    .put("edge_continuity", "exact duplicated boundary on all 4 maps");
            writeChecked(stage.resolve("report.json"), report.toString(2).getBytes(StandardCharsets.UTF_8));
            checkInterrupted();
            // The sibling directory stays on the same filesystem. Never replace
            // an existing material; an interrupted write must remain retryable.
            Files.move(stage, target);
            published = true;
        } finally {
            if (!published) {
                for (String name : names) Files.deleteIfExists(stage.resolve(name));
                Files.deleteIfExists(stage.resolve("report.json"));
                Files.deleteIfExists(stage);
            }
        }
    }

    static void write(File dir,JSONObject recipe)throws Exception{
        Maps m=generate(recipe);
        JSONObject report=new JSONObject().put("recipe",recipe).put("generator","periodic-059").put("note","Proceduralne materiały, nie fotografie. Basecolor sRGB; normal/roughness/height w danych liniowych. Normal tangent OpenGL +Y.");
        writeMaps(dir,m,report);
    }
}
