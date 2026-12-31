package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.net.*;
import javax.net.ssl.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
final class AmbientPbr066 {
 static final String BAD="Nie pobrałem potwierdzonego materiału ambientCG. Podaj identyfikator materiału, np. Concrete034; wymagana kompletna wersja 1K JPG z mapami Color, NormalGL i Roughness. Serwer może być chwilowo niedostępny. Żadne pliki projektu nie zostały zmienione.",HOST="ambientcg.com",CDN="acg-download.struffelproductions.com";
 static final int CAP=16*1024*1024,OUTCAP=8*1024*1024,METACAP=80000;
 static final Pattern ID=Pattern.compile("[A-Za-z][A-Za-z0-9]{2,45}");
 static final Map<String,String> ROLES=new HashMap<>();static{ROLES.put("Color","basecolor.jpg");ROLES.put("NormalGL","normal_gl.jpg");ROLES.put("Roughness","roughness.jpg");ROLES.put("Displacement","height.jpg");ROLES.put("Metalness","metallic.jpg");ROLES.put("AmbientOcclusion","ao.jpg");ROLES.put("Opacity","opacity.jpg");}
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:pobierz|sprowadź|sprowadz|zaimportuj)\\s+(?:materiał|material|tekstury PBR)\\s+ambientCG\\s+([A-Za-z][A-Za-z0-9]{2,45})[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String path(String url,String asset,String stage)throws Exception{
  URI p=new URI(url);String host=p.getHost();need("https".equals(p.getScheme())&&host!=null&&host.equals(p.getRawAuthority())&&p.getUserInfo()==null&&p.getPort()==-1&&p.getRawFragment()==null);
  if(stage.equals("meta"))need(HOST.equals(host)&&"/api/v2/full_json".equals(p.getRawPath())&&("id="+asset+"&include=downloadData").equals(p.getRawQuery()));
  else if(HOST.equals(host))need("/get".equals(p.getRawPath())&&("file="+asset+"_1K-JPG.zip").equals(p.getRawQuery()));
  else if(CDN.equals(host))need(p.getRawQuery()==null&&p.getRawPath().matches("/file/ambientCG-Web/download/"+Pattern.quote(asset)+"_[A-Za-z0-9_-]{1,100}/"+Pattern.quote(asset)+"_1K-JPG\\.zip"));
  else throw new IOException(BAD);
  return host;
 }
 static byte[] fetch(String url,String asset,String stage,int cap)throws Exception{
  long deadline=System.nanoTime()+70000000000L;
  for(int step=0;step<3;step++){
   String host=path(url,asset,stage);PublicWeb.checkCooldown(host);
   boolean seen=false;for(InetAddress addr:InetAddress.getAllByName(host))if(addr instanceof Inet4Address){need(PublicWeb.publicIP(addr));seen=true;}need(seen);
   ResearchStop059.check();need(System.nanoTime()<deadline);
   HttpsURLConnection c=(HttpsURLConnection)new URL(url).openConnection(Proxy.NO_PROXY);
   c.setInstanceFollowRedirects(false);c.setConnectTimeout(20000);c.setReadTimeout(20000);c.setUseCaches(false);c.setRequestMethod("GET");c.setRequestProperty("User-Agent","BobAI/0.66 ambientCG material import");c.setRequestProperty("Accept",stage.equals("meta")?"application/json":"application/zip,application/octet-stream");c.setRequestProperty("Accept-Encoding","identity");
   try{int status=c.getResponseCode();
    if(Arrays.asList(301,302,303,307,308).contains(status)&&stage.equals("zip")){String loc=c.getHeaderField("Location");need(loc!=null);url=new URI(url).resolve(loc).toString();continue;}
    if(status==429)PublicWeb.rateLimit(host,c.getHeaderField("Retry-After"));
    String enc=c.getContentEncoding(),type=c.getContentType();need(status==200&&(enc==null||enc.equalsIgnoreCase("identity"))&&type!=null);type=type.split(";")[0].toLowerCase(Locale.ROOT);
    need(stage.equals("meta")?type.equals("application/json"):Arrays.asList("application/zip","application/x-zip-compressed","application/octet-stream").contains(type));
    long expected=c.getContentLengthLong();need(expected<=cap);byte[] raw;try(InputStream in=PublicWeb.bounded(c.getInputStream(),deadline)){raw=ArtifactPhoto.readBounded(in,cap);}need(expected<0||raw.length==expected);return raw;
   }finally{c.disconnect();}
  }throw new IOException(BAD);
 }
 static class Meta{String asset,method,url;int size;Meta(String a,String m,String u,int s){asset=a;method=m;url=u;size=s;}}
 static Meta metadata(byte[] raw,String requested)throws Exception{
  need(raw.length<=METACAP);String s=new String(raw,StandardCharsets.UTF_8);JsonFormat052.validate(s);JSONObject root=new JSONObject(s);JSONArray a=root.getJSONArray("foundAssets");need(a.length()==1);JSONObject r=a.getJSONObject(0);String asset=r.getString("assetId");need(ID.matcher(asset).matches()&&asset.equalsIgnoreCase(requested)&&"Material".equals(r.getString("dataType")));
  JSONArray links=r.getJSONObject("downloadFolders").getJSONObject("default").getJSONObject("downloadFiletypeCategories").getJSONObject("zip").getJSONArray("downloads");JSONObject match=null;
  for(int i=0;i<links.length();i++){JSONObject v=links.getJSONObject(i);if("1K-JPG".equals(v.optString("attribute"))&&(asset+"_1K-JPG.zip").equals(v.optString("fileName"))){need(match==null);match=v;}}
  need(match!=null);Object x=match.get("size");need(x instanceof Integer||x instanceof Long);long size=((Number)x).longValue();String url=match.getString("downloadLink");need(size>=1&&size<=CAP&&url.equals("https://"+HOST+"/get?file="+asset+"_1K-JPG.zip"));String method=r.optString("creationMethod","unknown");if(!method.matches("[A-Za-z0-9_]{1,40}"))method="unknown";return new Meta(asset,method,url,(int)size);
 }
 static class Result{byte[] archive,png;String answer;}
 static Result convert(byte[] raw,Meta meta)throws Exception{
  need(raw.length==meta.size&&raw.length<=CAP);Map<String,byte[]> maps=new TreeMap<>();Set<String> seen=new HashSet<>();byte[] preview=null;int total=0,all=0,width=0,height=0,count=0;
  try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(raw))){
   ZipEntry e;while((e=zip.getNextEntry())!=null){ResearchStop059.check();need(++count<=64);String name=e.getName();need(seen.add(name)&&!e.isDirectory()&&name.matches("[A-Za-z0-9_.-]{1,150}")&&!name.equals(".")&&!name.equals(".."));
    Matcher m=Pattern.compile(Pattern.quote(meta.asset)+"_1K-JPG_([A-Za-z]+)\\.jpg").matcher(name);String role=m.matches()?ROLES.get(m.group(1)):null;boolean keep=role!=null||name.equals(meta.asset+".png");
    ByteArrayOutputStream o=keep?new ByteArrayOutputStream():null;byte[] buf=new byte[8192];int n,entry=0;
    while((n=zip.read(buf))!=-1){ResearchStop059.check();entry+=n;all+=n;need(entry<=CAP&&all<=32*1024*1024);if(keep){need(total+n<=OUTCAP);total+=n;o.write(buf,0,n);}}
    zip.closeEntry();
    if(!keep)continue;byte[] b=o.toByteArray();need(b.length>=16);
    if(role!=null){need(!maps.containsKey(role)&&b[b.length-2]==(byte)255&&b[b.length-1]==(byte)217);
     JpegInfo056.Geometry g=JpegInfo056.inspect(new ByteArrayInputStream(b));need(Math.max(g.w,g.h)==1024&&Math.min(g.w,g.h)>=16&&g.p==8&&(g.c==1||g.c==3)&&(g.ori==null||g.ori==1));need(width==0||width==g.w&&height==g.h);width=g.w;height=g.h;
     Bitmap bitmap=BitmapFactory.decodeByteArray(b,0,b.length);need(bitmap!=null);try{need(bitmap.getWidth()==width&&bitmap.getHeight()==height);}finally{bitmap.recycle();}
     maps.put(role,b);
    }else{PngAlpha056.Decoded g=PngAlpha056.decode(b);need(g.w>=1&&g.h>=1&&g.w<=1024&&g.h<=1024);preview=b;}
   }
  }
  need(count>=3&&maps.keySet().containsAll(Arrays.asList("basecolor.jpg","normal_gl.jpg","roughness.jpg"))&&preview!=null);
  JSONArray list=new JSONArray();for(Map.Entry<String,byte[]> e:maps.entrySet())list.put(new JSONObject().put("name",e.getKey()).put("sha256",ArtifactPhoto.sha(e.getValue())).put("width",width).put("height",height));
  String source="https://ambientcg.com/a/"+meta.asset;
  JSONObject report=new JSONObject().put("provider","ambientCG").put("asset",meta.asset).put("source",source).put("license","CC0").put("license_url","https://docs.ambientcg.com/license/").put("creation_method",meta.method).put("variant","1K-JPG").put("dimensions_px",new JSONArray().put(width).put(height)).put("source_zip_sha256",ArtifactPhoto.sha(raw)).put("maps",list).put("notes","Provider original JPG map bytes, 8-bit JPEG and ZIP CRC checked; NormalGL selected (not NormalDX). Preview from provider. No bundled scene files. No claim image generation or measured material realism.");
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){for(Map.Entry<String,byte[]> e:maps.entrySet())GlbFit062.zip(zip,e.getKey(),e.getValue());GlbFit062.zip(zip,"preview.png",preview);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
  Result result=new Result();result.archive=bytes.toByteArray();need(result.archive.length<=OUTCAP);result.png=preview;result.answer="Pobrałem materiał "+meta.asset+" z ambientCG (CC0), "+width+" × "+height+", "+maps.size()+" map PBR. ZIP zawiera oryginalne mapy JPG, w tym kolor, NormalGL i roughness, oraz podgląd od dostawcy. Bez plików scen. To gotowy rzeczywisty materiał, nie obraz wygenerowany przez Boba. Źródło: "+source;return result;
 }
 static Result run(String asset)throws Exception{
  need(ID.matcher(asset).matches());Meta meta=metadata(fetch("https://"+HOST+"/api/v2/full_json?id="+asset+"&include=downloadData",asset,"meta",METACAP),asset);return convert(fetch(meta.url,meta.asset,"zip",CAP),meta);
 }
}
