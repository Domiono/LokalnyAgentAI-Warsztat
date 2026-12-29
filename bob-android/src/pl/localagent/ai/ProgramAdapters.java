package pl.localagent.ai;
import org.json.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.io.*;

/** Static file inspection through the user-selected document tree. No executable access. */
public final class ProgramAdapters {
    public interface Source {
        InputStream open(String relative)throws Exception;
        boolean exists(String relative)throws Exception;
        long size(String relative)throws Exception;
        JSONArray list()throws Exception;
    }
    private final Source source;
    public ProgramAdapters(Source source){this.source=source;}
    private String text(String path,int max)throws Exception{
        try(InputStream in=source.open(path)){if(in==null)throw new IOException("Nie otwarto pliku.");ByteArrayOutputStream o=new ByteArrayOutputStream();byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){if(o.size()+n>max)throw new IOException("Plik zbyt duży.");o.write(b,0,n);}return new String(o.toByteArray(),StandardCharsets.UTF_8);}
    }
    private JSONObject ref(String path)throws Exception{
        String state="non_project_reference";
        if(path.startsWith("uid://"))state="uid_requires_engine";
        else if(path.startsWith("res://")){try{state=source.exists(path.substring(6))?"exists":"missing";}catch(Exception e){state="excluded_or_invalid";}}
        return new JSONObject().put("path",path).put("status",state);
    }
    public JSONObject godot()throws Exception{
        String config=text("project.godot",200000);String section="";JSONObject out=new JSONObject(),settings=new JSONObject();JSONArray autos=new JSONArray();
        for(String raw:config.split("\\r?\\n")){String line=raw.trim();if(line.isEmpty()||line.startsWith(";")||line.startsWith("#"))continue;if(line.startsWith("[")&&line.endsWith("]")){section=line.substring(1,line.length()-1);continue;}int i=line.indexOf('=');if(i<0)continue;String k=line.substring(0,i).trim(),v=line.substring(i+1).trim();if(v.startsWith("\"")&&v.endsWith("\""))v=v.substring(1,v.length()-1);
            if(section.equals("autoload")&&autos.length()<50)autos.put(new JSONObject().put("name",k).put("reference",ref(v.startsWith("*")?v.substring(1):v)));
            else if(Arrays.asList("config_version","config/name","run/main_scene","renderer/rendering_method","renderer/rendering_method.mobile").contains(k))settings.put(section.isEmpty()?k:section+"/"+k,v);
        }
        JSONArray paths=source.list();JSONObject counts=new JSONObject();for(int i=0;i<paths.length();i++){String p=paths.getString(i);int at=p.lastIndexOf('.');if(at<0)continue;String e=p.substring(at).toLowerCase(Locale.ROOT);if(Arrays.asList(".gd",".tscn",".tres",".cs",".glb",".gltf",".blend",".png",".jpg",".webp").contains(e))counts.put(e,counts.optInt(e)+1);}
        String main=settings.optString("application/run/main_scene");return out.put("tool","godot_static").put("settings",settings).put("main_scene",main.isEmpty()?new JSONObject().put("status","not_declared"):ref(main)).put("autoload",autos).put("asset_counts",counts).put("scan_limited",paths.length()>=100).put("note","Odczyt statyczny; Godot nie został uruchomiony.");
    }
    public JSONObject scene(String path)throws Exception{
        if(!path.endsWith(".tscn")&&!path.endsWith(".tres"))throw new IOException("Wybierz .tscn lub .tres.");String body=text(path,200000);JSONArray refs=new JSONArray();int nodes=0,missing=0;
        Pattern p=Pattern.compile("\\bpath=\"([^\"]+)\"");
        for(String s:body.split("\\r?\\n")){String line=s.trim();if(line.startsWith("[node "))nodes++;if(line.startsWith("[ext_resource")&&refs.length()<100){Matcher m=p.matcher(line);if(m.find()){JSONObject x=ref(m.group(1));if(x.optString("status").equals("missing"))missing++;refs.put(x);}}}
        return new JSONObject().put("tool","godot_scene_static").put("path",path).put("node_declarations",nodes).put("external_resources",refs).put("missing",missing).put("note","Jawne tekstowe odwołania; scena nie została uruchomiona.");
    }
    private static byte[] read(InputStream in,int size)throws IOException{byte[] b=new byte[size];int pos=0,read;while(pos<size&&(read=in.read(b,pos,size-pos))>0)pos+=read;if(pos!=size)throw new IOException("Niepełny plik.");return b;}
    private static JSONObject at(JSONArray a,int i){return i>=0&&i<a.length()&&a.optJSONObject(i)!=null?a.optJSONObject(i):new JSONObject();}
    private static JSONArray arr(JSONObject o,String key){JSONArray a=o.optJSONArray(key);return a==null?new JSONArray():a;}
    public JSONObject glb(String p)throws Exception{
        if(!p.toLowerCase(Locale.ROOT).endsWith(".glb"))throw new IOException("Wybierz GLB.");long size=source.size(p);
        JSONObject d;long declared;
        try(InputStream in=source.open(p)){
            if(in==null)throw new IOException("Brak pliku.");ByteBuffer h=ByteBuffer.wrap(read(in,12)).order(ByteOrder.LITTLE_ENDIAN);
            if(h.getInt()!=0x46546c67||h.getInt()!=2)throw new IOException("Nie jest GLB 2.0.");declared=Integer.toUnsignedLong(h.getInt());if(size>=0&&declared!=size)throw new IOException("Niezgodny rozmiar GLB.");
            ByteBuffer ch=ByteBuffer.wrap(read(in,8)).order(ByteOrder.LITTLE_ENDIAN);long n=Integer.toUnsignedLong(ch.getInt());if(ch.getInt()!=0x4e4f534a||n>2000000||n%4!=0||n+20>declared)throw new IOException("Niedozwolony fragment JSON.");
            d=new JSONObject(new String(read(in,(int)n),StandardCharsets.UTF_8).trim());
        }
        JSONArray meshes=arr(d,"meshes"),accessors=arr(d,"accessors");long tris=0,verts=0,primitives=0,other=0;JSONArray external=new JSONArray();
        for(int i=0;i<Math.min(meshes.length(),10000);i++){JSONArray ps=arr(at(meshes,i),"primitives");for(int j=0;j<Math.min(ps.length(),1000);j++){JSONObject x=at(ps,j);primitives++;if(primitives>100000)throw new IOException("Za dużo prymitywów.");JSONObject attrs=x.optJSONObject("attributes");JSONObject pos=at(accessors,attrs==null?-1:attrs.optInt("POSITION",-1));long count=Math.max(0,pos.optLong("count"));verts+=count;long n=x.has("indices")?Math.max(0,at(accessors,x.optInt("indices",-1)).optLong("count")):count;int mode=x.optInt("mode",4);if(mode==4)tris+=n/3;else if(mode==5||mode==6)tris+=Math.max(0,n-2);else other++;}}
        for(String type:new String[]{"buffers","images"}){JSONArray a=arr(d,type);for(int i=0;i<Math.min(a.length(),100);i++){String u=at(a,i).optString("uri");if(!u.isEmpty()&&!u.startsWith("data:")&&external.length()<25)external.put(new JSONObject().put("kind",type).put("uri",u.substring(0,Math.min(300,u.length()))));}}
        return new JSONObject().put("tool","glb_metadata").put("file_bytes",declared).put("meshes",meshes.length()).put("primitives",primitives).put("vertices_referenced",verts).put("triangle_count_estimate",tris).put("non_triangular_primitives",other).put("nodes",arr(d,"nodes").length()).put("materials",arr(d,"materials").length()).put("textures",arr(d,"textures").length()).put("skins",arr(d,"skins").length()).put("animations",arr(d,"animations").length()).put("external_references",external).put("note","Metadane JSON; nie render ani weryfikacja rzeczywistej topologii. Nie pobrano zewnętrznych URI.");
    }
    public JSONObject blend(String p)throws Exception{
        if(!p.toLowerCase(Locale.ROOT).endsWith(".blend"))throw new IOException("Wybierz blend.");try(InputStream in=source.open(p)){if(in==null)throw new IOException("Brak pliku.");byte[] header=read(in,12);String s=new String(header,StandardCharsets.US_ASCII);JSONObject x=new JSONObject().put("tool","blend_header");if(!s.startsWith("BLENDER"))return x.put("status","unknown_or_compressed").put("note","Wyeksportuj GLB do analizy.");return x.put("version",s.substring(9)).put("file_bytes",source.size(p)).put("note","Tylko nagłówek, bez uruchamiania Blendera.");}
    }
    public JSONObject syntax(String path)throws Exception{
        if(path.endsWith(".json")){
            try{String s=text(path,80000);new JSONTokener(s).nextValue();return new JSONObject().put("syntax","ok").put("executed",false);}
            catch(JSONException e){return new JSONObject().put("syntax","error").put("message",e.getMessage()).put("executed",false);}
        }
        return new JSONObject().put("syntax","requires_runner").put("note","Na telefonie nie ma lokalnego interpretera Python; użyj testów CI.").put("executed",false);
    }
}
