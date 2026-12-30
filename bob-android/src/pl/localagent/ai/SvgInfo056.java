package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
import org.xmlpull.v1.*;
import android.util.Xml;
final class SvgInfo056{
 static final int LIMIT=512*1024;
 static final String NUM="[+-]?(?:[0-9]{1,9}(?:\\.[0-9]{1,9})?|\\.[0-9]{1,9})(?:[eE][+-]?[0-9]{1,2})?";
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|przeanalizuj)\\s+(?:plik\\s+svg|metadane\\s+svg)\\s+([A-Za-z0-9_./-]{1,160}\\.svg)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String size(String s){return s!=null&&s.matches(NUM+"(?:px|pt|pc|mm|cm|in|em|ex|%)?")?s:"niepotwierdzony";}
 static String box(String s){if(s!=null){String[] p=s.trim().split("[ ,\\t\\r\\n]+");if(p.length==4&&java.util.Arrays.stream(p).allMatch(x->x.matches(NUM))&&Double.parseDouble(p[2])>0&&Double.parseDouble(p[3])>0)return String.join(" ",p);}return "niepotwierdzony";}
 static String report(String text)throws Exception{
  if(text.isEmpty()||text.indexOf(0)>=0||Pattern.compile("<!DOCTYPE|<!ENTITY",Pattern.CASE_INSENSITIVE).matcher(text).find())throw new IOException("declaration");
  XmlPullParser x=Xml.newPullParser();x.setFeature(XmlPullParser.FEATURE_PROCESS_NAMESPACES,true);x.setFeature(XmlPullParser.FEATURE_PROCESS_DOCDECL,false);x.setInput(new StringReader(text));
  int count=0,external=0,internal=0,embedded=0,empty=0,active=0,events=0,styles=0;String w=null,h=null,b=null;
  for(int e=x.getEventType();e!=XmlPullParser.END_DOCUMENT;e=x.nextToken()){
   if(e==XmlPullParser.DOCDECL)throw new IOException("declaration");
   if(e!=XmlPullParser.START_TAG)continue;
   if(++count>5000||x.getDepth()>65)throw new IOException("complexity");
   String tag=x.getName();if(count==1){if(!"svg".equals(tag)||!"http://www.w3.org/2000/svg".equals(x.getNamespace()))throw new IOException("root");w=x.getAttributeValue(null,"width");h=x.getAttributeValue(null,"height");b=x.getAttributeValue(null,"viewBox");}
   if(tag.equals("script")||tag.equals("foreignObject"))active++;if(tag.equals("style"))styles++;
   for(int i=0;i<x.getAttributeCount();i++){String k=x.getAttributeName(i),v=x.getAttributeValue(i).trim();if(k.toLowerCase(java.util.Locale.ROOT).startsWith("on"))events++;if(k.equals("style"))styles++;if(!k.equals("href")&&!k.equals("src"))continue;if(v.startsWith("#"))internal++;else if(v.toLowerCase(java.util.Locale.ROOT).startsWith("data:"))embedded++;else if(!v.isEmpty())external++;else empty++;}
  }
  if(count==0)throw new IOException("root");
  return "SVG: szerokość "+size(w)+", wysokość "+size(h)+"; viewBox "+box(b)+". Elementy "+count+".\nOdwołania href/src: wewnętrzne "+internal+", poza dokumentem "+external+", osadzone data "+embedded+", puste "+empty+".\nElementy script/foreignObject "+active+"; atrybuty on* "+events+"; style/CSS "+styles+".\nTylko metadane XML, bez renderowania, otwierania adresów ani interpretacji CSS. To nie jest ocena bezpieczeństwa SVG.";
 }
}
