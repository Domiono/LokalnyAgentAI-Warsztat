package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
public class TextureLight068Parity{
 public static void main(String[] args)throws Exception{
  for(int i=0;i<args.length;i+=2){byte[] data=Files.readAllBytes(Paths.get(args[i]));
   try{TextureLight068.Result r=TextureLight068.convert(data);Files.write(Paths.get(args[i+1]),r.data);System.out.println("OK "+r.before+" "+r.after);}catch(IOException e){System.out.println("HOLD");}}
 }
}
