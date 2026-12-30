package pl.localagent.ai;
import java.io.File;
import java.util.Locale;
import java.util.regex.*;
import org.json.*;

final class SketchResize060 {
    static final String HELP="Podaj nazwę części i trzy wymiary, np. „Zmień wymiary części uchwyt szkicu 3D na 16x5x3 cm”.";
    static final String BAD="Nie zmieniłem części: nie potwierdziłem stabilnego podparcia, wolnego miejsca lub prawidłowych wymiarów.";
    static final double EPS=1e-8;
    static final String N=SketchParts060.NUM;
    static final Pattern PAT=Pattern.compile("(?:zmien|ustaw) wymiary czesci ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d na "+N+"\\s*[x×]\\s*"+N+"\\s*[x×]\\s*"+N+"\\s*(mm|cm|m)");
    static String[] request(String text){
        String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
        Matcher m=PAT.matcher(t);
        if(m.matches())return new String[]{m.group(1),m.group(2),m.group(3),m.group(4),m.group(5)};
        if((t.startsWith("zmien wymiary czesci ")||t.startsWith("ustaw wymiary czesci "))&&t.contains("szkicu 3d"))return new String[]{"help"};
        return null;
    }
    static double overlap(double[] a,double[] b){return Math.min(a[1],b[1])-Math.max(a[0],b[0]);}
    static boolean flat(JSONObject p)throws Exception{return (p.getString("shape").equals("box")||p.getString("shape").equals("cylinder"))&&!SketchParts060.rotated(p);}
    static JSONObject resized(JSONObject source,String name,JSONArray size)throws Exception{
        JSONObject result=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=result.getJSONArray("parts");
        double[] s=CreativeProtocol.vector(size,.015,4);double min=Math.min(s[0],Math.min(s[1],s[2]));
        JSONObject part=null;int index=-1;
        for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);if(p.getString("name").equalsIgnoreCase(name)){if(part!=null)throw new IllegalArgumentException(BAD);part=p;index=i;}}
        if(part==null||!flat(part)||part.getDouble("bevel")>min*.45)throw new IllegalArgumentException(BAD);
        if(SketchEdit059.same(part.get("size"),size))throw new IllegalArgumentException("Część ma już te wymiary.");
        double[][] original=SketchParts060.bounds(part);double z0=original[2][0];
        if(z0<-EPS)throw new IllegalArgumentException(BAD);
        part.put("size",size);part.getJSONArray("position").put(2,z0+s[2]/2);
        double[][] next=SketchParts060.bounds(part);boolean supported=Math.abs(z0)<=EPS;
        for(int i=0;i<parts.length();i++){
            if(i==index)continue;
            JSONObject other=parts.getJSONObject(i);double[][] b=SketchParts060.bounds(other);
            if(overlap(next[0],b[0])>EPS&&overlap(next[1],b[1])>EPS&&overlap(next[2],b[2])>EPS)throw new IllegalArgumentException(BAD);
            if(Math.abs(b[2][0]-original[2][1])<=EPS&&overlap(original[0],b[0])>EPS&&overlap(original[1],b[1])>EPS)throw new IllegalArgumentException(BAD);
            if(Math.abs(b[2][1]-z0)<=EPS&&flat(other)){
                JSONArray pos=part.getJSONArray("position"),op=other.getJSONArray("position"),os=other.getJSONArray("size");
                double dx=pos.getDouble(0)-op.getDouble(0),dy=pos.getDouble(1)-op.getDouble(1),hx=os.getDouble(0)/2-other.getDouble("bevel"),hy=os.getDouble(1)/2-other.getDouble("bevel");
                if(hx>EPS&&hy>EPS&&(other.getString("shape").equals("box")?Math.abs(dx)<hx&&Math.abs(dy)<hy:Math.pow(dx/hx,2)+Math.pow(dy/hy,2)<1))supported=true;
            }
        }
        if(!supported)throw new IllegalArgumentException(BAD);
        return CreativeProtocol.validate(result);
    }
    static String dimensions(JSONArray s)throws Exception{
        StringBuilder b=new StringBuilder();for(int i=0;i<3;i++){if(i>0)b.append(" × ");b.append(String.format(Locale.ROOT,"%.4f",s.getDouble(i)*100).replaceAll("0+$","").replaceAll("\\.$","").replace('.',','));}return b+" cm";
    }
    static String difference(JSONObject before,JSONObject after)throws Exception{
        JSONArray a=before.getJSONArray("parts"),b=after.getJSONArray("parts");
        if(!before.getString("name").equals(after.getString("name"))||!SketchEdit059.same(before.get("materials"),after.get("materials"))||a.length()!=b.length())return null;
        int n=-1;for(int i=0;i<a.length();i++)if(!SketchEdit059.same(a.get(i),b.get(i))){if(n!=-1)return null;n=i;}
        if(n<0)return null;
        JSONObject x=a.getJSONObject(n),y=b.getJSONObject(n);
        try{if(!SketchEdit059.same(resized(before,x.getString("name"),y.getJSONArray("size")),after))return null;}catch(Exception invalid){return null;}
        return "Zmieniono wymiary części "+x.getString("name")+" z "+dimensions(x.getJSONArray("size"))+" na "+dimensions(y.getJSONArray("size"))+".";
    }
    static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
        if(c.length==1&&c[0].equals("help"))return new SketchPreview059.Result(HELP,null,null);
        JSONObject old=SketchPreview059.latest(history);
        if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
        try{
            LocalBlender059.bytes(old);String previous=LocalBlender059.revision(old);
            JSONObject before=CreativeProtocol.validate(old.getJSONObject("recipe"));
            double divisor=c[4].equals("mm")?1000:c[4].equals("cm")?100:1;JSONArray s=new JSONArray();for(int i=1;i<=3;i++)s.put(Double.parseDouble(c[i].replace(',','.'))/divisor);
            JSONObject after=resized(before,c[0],s);String change=difference(before,after);
            if(change==null)return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
            SketchPreview059.Result r=SketchPreview059.present(previews,after,"studio",change+" Zachowałem pozostałe części i poprzednią wersję. To przybliżony szkic.");
            if(r.anchor!=null)r.anchor.put("previous_sketch",previous);
            return r;
        }catch(IllegalArgumentException ex){return new SketchPreview059.Result(ex.getMessage()==null?BAD:ex.getMessage(),null,null);}
        catch(Exception ex){return new SketchPreview059.Result(BAD,null,null);}
    }
}
