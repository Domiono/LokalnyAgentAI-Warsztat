package pl.localagent.ai;
import java.io.*;
import java.util.*;
/** Bounded HTTPS response headers, including longer standard CSP headers. */
final class PublicHttpHeaders {
 static final class Invalid extends IOException {
  Invalid(String message){super(message);}
 }
 static final int LINE_CAP=16*1024,TOTAL_CAP=64*1024,COUNT_CAP=100;
 static String line(InputStream in,int max)throws IOException{
  ByteArrayOutputStream out=new ByteArrayOutputStream();
  while(true){
   int c=in.read();
   if(c<0)throw new EOFException();
   if(c=='\r'){
    if(in.read()!='\n')throw new Invalid("Nieprawidłowy koniec wiersza HTTP.");
    break;
   }
   if(c=='\n')break;
   if(out.size()>=max)throw new Invalid("Za długi nagłówek HTTP.");
   out.write(c);
  }
  return out.toString("ISO-8859-1");
 }
 static Map<String,String> read(InputStream in)throws IOException{
  Map<String,String> headers=new HashMap<>();int total=0;
  for(int j=0;j<COUNT_CAP;j++){
   String row=line(in,LINE_CAP);total+=row.length()+2;if(total>TOTAL_CAP)throw new Invalid("Nagłówki przekraczają limit.");
   if(row.isEmpty())return headers;
   int split=row.indexOf(':');if(split<1)throw new Invalid("Nieprawidłowy nagłówek HTTP.");
   String key=row.substring(0,split).toLowerCase(Locale.ROOT),value=row.substring(split+1).trim();
   if(!key.matches("[a-z0-9!#$%&'*+.^_`|~-]+"))throw new Invalid("Nieprawidłowa nazwa nagłówka.");
   String old=headers.putIfAbsent(key,value);
   if(old!=null){
    if(Arrays.asList("content-length","transfer-encoding","location","content-type","content-encoding").contains(key))throw new Invalid("Niejednoznaczny nagłówek.");
    if(Arrays.asList("cache-control","age","date","pragma","vary","set-cookie").contains(key))headers.put(key,old+","+value);
   }
  }
  throw new Invalid("Za dużo nagłówków.");
 }
}
