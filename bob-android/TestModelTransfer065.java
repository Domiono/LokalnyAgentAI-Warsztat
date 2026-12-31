package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.*;

public final class TestModelTransfer065 {
    private static final byte[] DATA=new byte[300000];
    static{for(int i=0;i<DATA.length;i++)DATA[i]=(byte)(i%251);System.arraycopy(new byte[]{'G','G','U','F'},0,DATA,0,4);}
    private static final int CUT=120000;
    static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte v:b)s.append(String.format(Locale.ROOT,"%02x",v&255));return s.toString();}
    static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
    static class Server implements AutoCloseable{
        private final ServerSocket server;
        private final Thread worker;
        volatile Throwable failure;
        final URL url;
        Server(String expectedRange,int status,String extraHeaders,int from,int to,int reportedLength)throws IOException{
            server=new ServerSocket(0,1,InetAddress.getByName("127.0.0.1"));
            server.setSoTimeout(10000);url=new URL("http://127.0.0.1:"+server.getLocalPort()+"/fixture");
            worker=new Thread(()->{
                try(Socket client=server.accept()){
                    client.setSoTimeout(10000);
                    BufferedReader r=new BufferedReader(new InputStreamReader(client.getInputStream(),StandardCharsets.US_ASCII));
                    String request=r.readLine();
                    need(request!=null&&request.startsWith("GET /fixture"),"wrong request");
                    String range=null,line;
                    while((line=r.readLine())!=null&&!line.isEmpty()){
                        if(line.toLowerCase(Locale.ROOT).startsWith("range:"))range=line.substring(6).trim();
                    }
                    need(Objects.equals(range,expectedRange),"range "+range);
                    OutputStream out=client.getOutputStream();
                    String headers="HTTP/1.1 "+status+(status==206?" Partial Content":" OK")+"\r\nConnection: close\r\nContent-Length: "+reportedLength+"\r\n"+extraHeaders+"\r\n";
                    out.write(headers.getBytes(StandardCharsets.US_ASCII));
                    if(extraHeaders.contains("wrong")){out.flush();return;}
                    out.write(DATA,from,to-from);out.flush();
                }catch(Throwable e){failure=e;}
            },"fixture-download");worker.start();
        }
        public void close()throws Exception{
            worker.join(12000);
            server.close();
            if(worker.isAlive())throw new AssertionError("Server hung");
            if(failure!=null)throw new AssertionError("HTTP fixture failure",failure);
        }
    }
    public static void main(String[] args)throws Exception{
        File parent=new File("/data/local/tmp");
        if(!parent.isDirectory())parent=new File(System.getProperty("java.io.tmpdir"));
        File root=Files.createTempDirectory(parent.toPath(),"models-resume-065-").toFile();
        File target=new File(root,"test.gguf"),part=ModelTransfer065.partial(target);
        String sha=hex(MessageDigest.getInstance("SHA-256").digest(DATA));String range="bytes="+CUT+"-";
        String content="Content-Range: bytes "+CUT+"-"+(DATA.length-1)+"/"+DATA.length+"\r\n";
        try{
            try(Server first=new Server(null,200,"",0,CUT,DATA.length)){
                reject(target,first.url,sha);
            }
            need(!target.exists()&&part.isFile(),"incomplete not published");
            // HTTP stack may read in smaller pieces, but all sent bytes should
            // have reached the temporary file before EOF.
            need(part.length()==CUT,"prefix "+part.length());
            try(Server second=new Server(range,206,content,CUT,DATA.length,DATA.length-CUT)){
                ModelTransfer065.download(target,second.url,DATA.length,sha,null);
            }
            need(!part.exists()&&Arrays.equals(Files.readAllBytes(target.toPath()),DATA),"resumed exact file");
            Files.delete(target.toPath());
            Files.write(part.toPath(),Arrays.copyOf(DATA,CUT));
            try(Server ignores=new Server(range,200,"",0,DATA.length,DATA.length)){
                ModelTransfer065.download(target,ignores.url,DATA.length,sha,null);
            }
            need(Arrays.equals(Files.readAllBytes(target.toPath()),DATA),"restart without duplication");
            Files.delete(target.toPath());
            byte[] prefix=Arrays.copyOf(DATA,CUT);
            Files.write(part.toPath(),prefix);
            try(Server malformed=new Server(range,206,"Content-Range: wrong\r\n",CUT,DATA.length,DATA.length-CUT)){
                reject(target,malformed.url,sha);
            }
            need(Arrays.equals(Files.readAllBytes(part.toPath()),prefix)&&!target.exists(),"malformed response held");
            prefix[10]=99;Files.write(part.toPath(),prefix);
            try(Server corrupt=new Server(range,206,content,CUT,DATA.length,DATA.length-CUT)){
                reject(target,corrupt.url,sha);
            }
            need(!part.exists()&&!target.exists(),"SHA mismatch not published");
            Files.write(part.toPath(),DATA);
            ModelTransfer065.download(target,new URL("http://127.0.0.1:1/never"),DATA.length,sha,null);
            need(Arrays.equals(Files.readAllBytes(target.toPath()),DATA),"complete prefix publishes without network");
            reject(target,new URL("http://127.0.0.1:1/never"),sha);
            need(Arrays.equals(Files.readAllBytes(target.toPath()),DATA),"existing target preserved");
            System.out.println("PASS: actual loopback interrupted HTTP transfer "+CUT+" B retained, resumed only "+(DATA.length-CUT)+" B, exact SHA, full fallback, invalid range/corrupt prefix held, completed offline");
        }finally{
            File[] files=root.listFiles();if(files!=null)for(File f:files)Files.deleteIfExists(f.toPath());Files.deleteIfExists(root.toPath());
        }
    }
    static void reject(File target,URL url,String sha)throws Exception{
        try{ModelTransfer065.download(target,url,DATA.length,sha,null);throw new AssertionError("Unexpected publish");}
        catch(IOException expected){}
    }
}
