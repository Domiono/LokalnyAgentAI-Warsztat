package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.*;
import java.nio.charset.*;
import java.time.*;
import java.time.format.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
import org.xmlpull.v1.*;
final class PublicFeed058 {
 static final int CAP=512*1024;
 static final String ATOM="http://www.w3.org/2005/Atom";
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:przeczytaj|odczytaj|sprawdź|sprawdz|pokaż|pokaz)\\s+(?:kanał\\s+|kanal\\s+)?(?:RSS|Atom)(?:\\s+z)?\\s+(https://[^\\s<>\\x22\\x27]+)").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String plain(String s,int n){s=s==null?"":s.replaceAll("<[^>]{0,2000}>"," ").replaceAll("\\s+"," ").trim();return s.substring(0,Math.min(n,s.length()));}
 static String date(String s){if(s==null||s.length()>80)return "";try{ZonedDateTime d=s.matches("\\d{4}-\\d{2}-\\d{2}T[^\\s]{1,60}")?OffsetDateTime.parse(s).toZonedDateTime():ZonedDateTime.parse(s,DateTimeFormatter.RFC_1123_DATE_TIME);return d.getYear()>=1900&&d.getYear()<=2100?d.toOffsetDateTime().format(DateTimeFormatter.ISO_OFFSET_DATE_TIME):"";}catch(Exception e){return "";}}
 static JSONObject parse(byte[] raw,String url)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");String text=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();
  if(text.startsWith("\ufeff"))text=text.substring(1);
  if(text.indexOf(0)>=0||Pattern.compile("<!\\s*(?:DOCTYPE|ENTITY)",Pattern.CASE_INSENSITIVE).matcher(text).find())throw new IOException("DTD");
  XmlPullParser x=XmlPullParserFactory.newInstance().newPullParser();x.setFeature(XmlPullParser.FEATURE_PROCESS_NAMESPACES,true);x.setFeature(XmlPullParser.FEATURE_PROCESS_DOCDECL,false);x.setInput(new StringReader(text));
  int event=x.getEventType(),items=0,depth=0,entryDepth=0,fieldDepth=0,nodes=0;boolean root=false,channel=false,atom=false;String title="",label="",target="",date="",updated="",field=null;StringBuilder buf=new StringBuilder();JSONArray links=new JSONArray();Set<String> seen=new HashSet<>();
  while(event!=XmlPullParser.END_DOCUMENT){
   if(event==XmlPullParser.DOCDECL)throw new IOException("DTD");
   if(event==XmlPullParser.START_TAG){depth=x.getDepth();if(depth>32||++nodes>20000)throw new IOException("depth");String name=x.getName(),ns=x.getNamespace();boolean correct=atom?ATOM.equals(ns):ns==null||ns.isEmpty();
    if(depth==1){root=true;atom="feed".equals(name)&&ATOM.equals(ns);if(!atom&&!("rss".equals(name)&&(ns==null||ns.isEmpty())))throw new IOException("feed");}
    else if(!atom&&depth==2&&"channel".equals(name)&&correct)channel=true;
    else if((atom&&depth==2&&"entry".equals(name)&&correct)||(!atom&&channel&&depth==3&&"item".equals(name)&&correct)){entryDepth=depth;label=target=date=updated="";items++;}
    else if(entryDepth>0&&depth==entryDepth+1&&correct){
     if(atom&&name.equals("link")){String rel=x.getAttributeValue(null,"rel"),u=x.getAttributeValue(null,"href");if(target.isEmpty()&&(rel==null||rel.equals("alternate"))&&u!=null&&u.length()<=600)target=u;}
     else if(Arrays.asList("title",atom?"published":"pubDate",atom?"updated":"link").contains(name)){field=name;fieldDepth=depth;buf.setLength(0);}
    }else if(entryDepth==0&&correct&&name.equals("title")&&((atom&&depth==2)||(!atom&&channel&&depth==3))){field="feed-title";fieldDepth=depth;buf.setLength(0);}
   }else if((event==XmlPullParser.TEXT||event==XmlPullParser.CDSECT||event==XmlPullParser.ENTITY_REF)&&field!=null&&buf.length()<1000){String v=x.getText();if(v==null)throw new IOException("entity");buf.append(v,0,Math.min(v.length(),1000-buf.length()));}
   else if(event==XmlPullParser.END_TAG){
    depth=x.getDepth();
    if(field!=null&&depth==fieldDepth){String v=buf.toString().trim();switch(field){case "feed-title":title=plain(v,100);break;case "title":label=plain(v,160);break;case "link":target=v;break;case "published":case "pubDate":date=v;break;case "updated":updated=v;break;}field=null;}
    if(entryDepth>0&&depth==entryDepth){
     if(items<=60&&links.length()<5&&!label.isEmpty()&&!target.isEmpty()&&target.length()<=600)try{
      URI link=new URI(url).resolve(target.trim());PublicWeb.validate(link);
      if(seen.add(link.toString())){String d=date(date.isEmpty()?updated:date);links.put(new JSONObject().put("url",link.toString()).put("label",label).put("snippet",(d.isEmpty()?"Brak potwierdzonej daty. ":"Data zadeklarowana w kanale: "+d+". ")+"Tylko metadane; nie odczytałem artykułu."));}
     }catch(Exception ignored){}
     entryDepth=0;field=null;
    }
    if(!atom&&depth==2&&"channel".equals(x.getName()))channel=false;
   }
   event=x.nextToken();
  }
  if(!root||links.length()==0)throw new IOException("no entries");
  return new JSONObject().put("query",url).put("links",links).put("provider",(atom?"Atom":"RSS")+" — publiczny kanał "+(title.isEmpty()?"bez tytułu":title)+" (kolejność kanału, do 5 pozycji)").put("scope","feed");
 }
 static synchronized JSONObject fetch(String address)throws Exception{
  PublicWeb.validate(new URI(address));long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(address);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.Feed r=PublicWeb.readFeed(address);JSONObject result=parse(r.data,r.url);
  if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(address,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
 }
}
