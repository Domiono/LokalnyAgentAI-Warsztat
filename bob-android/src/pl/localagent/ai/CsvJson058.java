package pl.localagent.ai;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class CsvJson058{
 static final int LIMIT=80000,OUT=512*1024;
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:zamień|zamien|przekształć|przeksztalc|przekonwertuj|konwertuj)\\s+(?:CSV\\s+)?([A-Za-z0-9_./-]{1,160}\\.csv)\\s+(?:do|na)\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.json)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static final class Result{final byte[] data;final int rows,cols;Result(byte[] a,int b,int c){data=a;rows=b;cols=c;}}
 static Result convert(byte[] raw)throws Exception{
  if(raw.length==0||raw.length>LIMIT)throw new IllegalArgumentException("limit");
  String text=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();if(text.indexOf(0)>=0)throw new IllegalArgumentException("nul");
  int candidates=0;List<List<String>> rows=null;
  for(char sep:new char[]{',',';','\t'})try{List<List<String>> r=CsvCheck053.parse(text,sep);if(r.size()<2||r.get(0).size()<2)continue;boolean same=true;for(List<String> row:r)if(row.size()!=r.get(0).size()){same=false;break;}if(same){rows=r;candidates++;}}catch(IllegalArgumentException ignored){}
  if(candidates!=1)throw new IllegalArgumentException("separator/shape");
  List<String> header=rows.get(0);Set<String> seen=new HashSet<>();
  for(String h:header){String key=h.replaceAll("^[\\s\\p{Z}]+|[\\s\\p{Z}]+$","").toLowerCase(Locale.ROOT);if(key.isEmpty()||!seen.add(key)||Arrays.asList("__proto__","prototype","constructor").contains(key)||h.length()>160||h.matches("(?s).*\\p{Cntrl}.*"))throw new IllegalArgumentException("header");}
  java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();out.write(new byte[]{'[','\n'});
  for(int i=1;i<rows.size();i++){JSONObject obj=new JSONObject();for(int j=0;j<header.size();j++)obj.put(header.get(j),rows.get(i).get(j));byte[] b=obj.toString().getBytes(StandardCharsets.UTF_8);if(out.size()+b.length+4>OUT)throw new IllegalArgumentException("output cap");if(i>1)out.write(new byte[]{',','\n'});out.write(b);}
  out.write(new byte[]{'\n',']','\n'});
  return new Result(out.toByteArray(),rows.size()-1,header.size());
 }
}
