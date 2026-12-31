package pl.localagent.ai;
import java.io.*;
public class AxialBore068Parity{
 public static void main(String[] args)throws Exception{
  BufferedReader in=new BufferedReader(new InputStreamReader(System.in,"UTF-8"));String line;
  while((line=in.readLine())!=null){AxialBore068.Cmd c=AxialBore068.request(line);if(c==null){System.out.println("null");continue;}
   StringBuilder b=new StringBuilder(c.color);for(double[] r:c.p)b.append(";").append(r[0]).append(",").append(r[1]).append(",").append(r[2]);System.out.println(b);}
 }
}
