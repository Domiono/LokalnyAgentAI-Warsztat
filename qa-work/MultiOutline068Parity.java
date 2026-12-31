package pl.localagent.ai;
import java.io.*;
public class MultiOutline068Parity{
 public static void main(String[] args)throws Exception{
  BufferedReader in=new BufferedReader(new InputStreamReader(System.in,"UTF-8"));String line;
  while((line=in.readLine())!=null){MultiOutline068.Cmd c=MultiOutline068.request(line);if(c==null){System.out.println("null");continue;}
   try{MultiOutline068.Slabs s=MultiOutline068.dissect(c.loops);System.out.println(s.faces.size()+":"+s.boundary.size()+":"+s.area+":"+c.h);}catch(Exception e){System.out.println("HOLD");}}
 }
}
