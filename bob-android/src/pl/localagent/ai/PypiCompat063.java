package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class PypiCompat063{
 static final String BAD="Nie potwierdziłem porównania wersji w PyPI. Podaj publiczny pakiet, dwie wersje liczbowe i wersję Pythona.";
 static final String V="(?:0|[1-9][0-9]{0,3})(?:\\.(?:0|[1-9][0-9]{0,3})){1,2}";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+(?:wersje\\s+)?pakietu\\s+("+PypiInfo059.NAME+")\\s+("+V+")\\s+i\\s+("+V+")\\s+dla\\s+Pythona\\s+("+V+")\\s+w\\s+PyPI[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4)}:null;}
 static int[] ver(String v)throws Exception{if(!v.matches(V))throw new IOException(BAD);String[] p=v.split("\\.");int[] n=new int[3];for(int i=0;i<p.length;i++)n[i]=Integer.parseInt(p[i]);return n;}
 static int cmp(int[] a,int[] b){for(int i=0;i<3;i++)if(a[i]!=b[i])return Integer.compare(a[i],b[i]);return 0;}
 static Boolean compatible(String req,String target)throws Exception{
  if(req==null||req.isEmpty()||req.length()>120)return null;int[] val=ver(target);String[] clauses=req.split(",",-1);if(clauses.length>12)return null;boolean ok=true;
  for(String c:clauses){Matcher m=Pattern.compile("\\s*(>=|<=|==|!=|~=|>|<)\\s*("+V+")(\\.\\*)?\\s*").matcher(c);if(!m.matches())return null;
   String op=m.group(1),v=m.group(2);int[] n=ver(v);int d=cmp(val,n),part=v.split("\\.").length;boolean pass;
   if(m.group(3)!=null){if(!op.equals("==")&&!op.equals("!="))return null;boolean same=true;for(int i=0;i<part;i++)same&=val[i]==n[i];pass=op.equals("==")?same:!same;}
   else if(op.equals("~=")){int[] upper=part==2?new int[]{n[0]+1,0,0}:new int[]{n[0],n[1]+1,0};pass=d>=0&&cmp(val,upper)<0;}
   else switch(op){case ">=":pass=d>=0;break;case "<=":pass=d<=0;break;case "==":pass=d==0;break;case "!=":pass=d!=0;break;case ">":pass=d>0;break;default:pass=d<0;}
   ok&=pass;
  }return ok;
 }
 static class Meta{String req;int wheels;Meta(String r,int w){req=r;wheels=w;}}
 static Meta parse(byte[] raw,String name,String version)throws Exception{
  if(raw.length>PypiInfo059.CAP)throw new IOException(BAD);JSONObject d=new JSONObject(new String(raw,StandardCharsets.UTF_8)),i=d.getJSONObject("info");
  if(!PypiInfo059.check(i.getString("name")).equals(PypiInfo059.check(name))||!version.equals(i.getString("version")))throw new IOException(BAD);
  Object value=i.opt("requires_python");String req=null;if(value!=null&&value!=JSONObject.NULL){if(!(value instanceof String)||!((String)value).matches("[0-9A-Za-z .<>=!~,*+()_-]{0,120}"))throw new IOException(BAD);req=(String)value;}
  JSONArray urls=d.getJSONArray("urls");if(urls.length()>300)throw new IOException(BAD);int wheels=0;for(int j=0;j<urls.length();j++){JSONObject u=urls.optJSONObject(j);if(u!=null&&Boolean.FALSE.equals(u.opt("yanked"))&&"bdist_wheel".equals(u.optString("packagetype")))wheels++;}
  return new Meta(req,wheels);
 }
 static Meta read(String name,String version)throws Exception{
  String key=PypiInfo059.check(name);ver(version);String host="pypi.org";PublicWeb.checkCooldown(host);
  HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+host+"/pypi/"+key+"/"+version+"/json").openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.63 public PyPI release");
  try{int status=c.getResponseCode();if(status==429)PublicWeb.rateLimit(host,c.getHeaderField("Retry-After"));String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(status!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException(BAD);try(InputStream in=c.getInputStream()){return parse(ArtifactPhoto.readBounded(in,PypiInfo059.CAP),name,version);}}finally{c.disconnect();}
 }
 static class Result{String answer;JSONArray links;Result(String a,JSONArray l){answer=a;links=l;}}
 static Result compare(String[] cmd)throws Exception{
  String name=cmd[0],key=PypiInfo059.check(name),target=cmd[3];int[] n=ver(target);ver(cmd[1]);ver(cmd[2]);if(cmd[1].equals(cmd[2]))throw new IOException(BAD);
  JSONArray links=new JSONArray();List<String> lines=new ArrayList<>();
  for(int j=1;j<=2;j++){String v=cmd[j];try{
   Meta m=read(name,v);Boolean ok=compatible(m.req,target);String state=ok==null?"niepotwierdzona zgodność":ok?"zgodna deklaracja":"niezgodna deklaracja";
   String detail=v+": "+state+"; requires-python "+(m.req==null||m.req.isEmpty()?"nie podano":m.req)+"; aktywne wheel "+m.wheels+".";
   String url="https://pypi.org/project/"+key+"/"+v+"/";links.put(new JSONObject().put("label",key+" "+v).put("url",url).put("snippet",detail));lines.add(detail+" [S"+links.length()+"]");
  }catch(PublicWeb.RateLimit e){lines.add(v+": odczyt wstrzymany przez limit PyPI.");break;}catch(Exception e){lines.add(v+": nie potwierdziłem metadanych wydania.");}}
  String answer="Porównałem deklaracje dla Python "+n[0]+"."+n[1]+"."+n[2]+"; potwierdzone wydania "+links.length()+"/2.\n"+String.join("\n",lines)+"\nNie sprawdzam zgodności ABI, systemu operacyjnego, zależności ani instalacji. To deklaracje wydawcy, nie pełny test uruchomienia.";
  for(int i=0;i<links.length();i++)answer+="\n[S"+(i+1)+"] "+links.getJSONObject(i).getString("url");return new Result(answer,links);
 }
}
