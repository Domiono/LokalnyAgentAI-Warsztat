package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;

public class TestDocxXmlGuard076{
 static void need(boolean b){if(!b)throw new AssertionError();}
 static byte[] unhex(String s){need(s.length()%2==0);byte[] b=new byte[s.length()/2];for(int i=0;i<b.length;i++){int x=Character.digit(s.charAt(i*2),16),y=Character.digit(s.charAt(i*2+1),16);need(x>=0&&y>=0);b[i]=(byte)(x*16+y);}return b;}
 static boolean guard(byte[] b){try{DocxXmlGuard076.checked(b);return true;}catch(Exception e){return false;}}
 public static void main(String[] args)throws Exception{
  need(args.length==4);int pos=0,neg=0;
  for(String row:Files.readAllLines(Paths.get(args[0]))){String[] x=row.split("\t",-1);need(x.length==4);boolean expected=Boolean.parseBoolean(x[1]);boolean actual=guard(unhex(x[3]));if(actual!=expected)throw new AssertionError(x[0]);if(actual)pos++;else neg++;}
  System.out.println("PASS JVM actual lexical guard "+pos+" allowed + "+neg+" hostile held (not full XML or Android parser)");
  for(int i=1;i<args.length;i++){int count=0;try(ZipInputStream z=new ZipInputStream(Files.newInputStream(Paths.get(args[i])))){ZipEntry e;while((e=z.getNextEntry())!=null){if(!e.getName().endsWith(".xml")&&!e.getName().endsWith(".rels"))continue;ByteArrayOutputStream b=new ByteArrayOutputStream();byte[] part=new byte[8192];int n;while((n=z.read(part))!=-1){need(b.size()+n<=DocxXmlGuard076.XML_BYTES);b.write(part,0,n);}need(guard(b.toByteArray()));count++;}}System.out.println("PASS synthetic fixture "+i+" exact XML parts lexical-compatible "+count);}
  need(DocxXmlGuard076.entity("amp").equals("&"));need(DocxXmlGuard076.entity("#x1F600").equals(new String(Character.toChars(0x1f600))));
 }
}
