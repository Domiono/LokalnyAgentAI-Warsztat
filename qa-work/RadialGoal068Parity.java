package pl.localagent.ai;
import java.io.*;
public class RadialGoal068Parity{
 public static void main(String[] args)throws Exception{
  BufferedReader in=new BufferedReader(new InputStreamReader(System.in,"UTF-8"));String line;
  while((line=in.readLine())!=null){RadialGoal068.Cmd c=RadialGoal068.request(line);if(c==null){System.out.println("null");continue;}
   StringBuilder b=new StringBuilder(c.color);for(double[] r:c.profile)b.append(";").append(r[0]).append(",").append(r[1]);System.out.println(b);}
 }
}
