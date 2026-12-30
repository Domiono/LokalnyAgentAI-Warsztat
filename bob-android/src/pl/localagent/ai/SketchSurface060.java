package pl.localagent.ai;
import java.io.File;
import java.util.*;
import java.util.regex.*;
import org.json.*;

final class SketchSurface060 {
    static final String BAD="Nie zmieniłem części: nie rozpoznaję jej nazwy, materiału lub koloru albo brakuje wolnego miejsca na materiał.";
    static final String HELP="Wpisz np. „Zmień materiał części podstawa szkicu 3D na drewno” lub „Zmień kolor części uchwyt szkicu 3D na #905020”.";
    static final Pattern PAT=Pattern.compile("(?:zmien|ustaw) (material|kolor) czesci ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d na (.+)");
    static String[] request(String text){
        String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
        Matcher m=PAT.matcher(t);if(m.matches())return new String[]{m.group(1),m.group(2),m.group(3)};
        if((t.startsWith("zmien material czesci ")||t.startsWith("ustaw material czesci ")||t.startsWith("zmien kolor czesci ")||t.startsWith("ustaw kolor czesci "))&&t.contains("szkicu 3d"))return new String[]{"help"};
        return null;
    }
    static String surface(String word){switch(word){case "drewno":return "wood";case "metal":return "metal";case "kamien":return "stone";case "tkanina":case "tkanine":return "fabric";case "jednolity":return "solid";default:return null;}}
    static String label(String word){switch(word){case "wood":return "drewno";case "metal":return "metal";case "stone":return "kamień";case "fabric":return "tkanina";case "solid":return "jednolity";default:return null;}}
    static JSONObject material(JSONObject recipe,String id)throws Exception{
        JSONArray mats=recipe.getJSONArray("materials");for(int i=0;i<mats.length();i++){JSONObject m=mats.getJSONObject(i);if(m.getString("id").equals(id))return m;}throw new IllegalArgumentException(BAD);
    }
    static JSONObject modify(JSONObject source,String name,String kind,Object value)throws Exception{
        JSONObject r=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=r.getJSONArray("parts"),mats=r.getJSONArray("materials");
        JSONObject p=null;for(int i=0;i<parts.length();i++){JSONObject x=parts.getJSONObject(i);if(x.getString("name").equalsIgnoreCase(name)){if(p!=null)throw new IllegalArgumentException(BAD);p=x;}}
        if(p==null)throw new IllegalArgumentException(BAD);
        JSONObject old=material(r,p.getString("material")),n=new JSONObject(old.toString());String oid=old.getString("id");
        if(kind.equals("material")){
            if(!(value instanceof String)||label((String)value)==null)throw new IllegalArgumentException(BAD);
            String v=(String)value;if(v.equals(old.getString("texture")))throw new IllegalArgumentException("Część ma już ten materiał.");
            n.put("texture",v).put("roughness",v.equals("metal")?.4:.72).put("metallic",v.equals("metal")?.65:0.);
        }else if(kind.equals("kolor")){
            if(SketchEdit059.same(value,old.get("color")))throw new IllegalArgumentException("Część ma już ten kolor.");
            n.put("color",value);
        }else throw new IllegalArgumentException(BAD);
        int uses=0;for(int i=0;i<parts.length();i++)if(parts.getJSONObject(i).getString("material").equals(oid))uses++;
        if(uses==1){for(int i=0;i<mats.length();i++)if(mats.getJSONObject(i).getString("id").equals(oid)){mats.put(i,n);break;}}
        else{
            if(mats.length()>=8)throw new IllegalArgumentException(BAD);
            Set<String> used=new HashSet<>();for(int i=0;i<mats.length();i++)used.add(mats.getJSONObject(i).getString("id").toLowerCase(Locale.ROOT));
            String id=null;for(int i=1;i<=8;i++)if(!used.contains("part_mat_"+i)){id="part_mat_"+i;break;}
            if(id==null)throw new IllegalArgumentException(BAD);
            n.put("id",id);mats.put(n);p.put("material",id);
        }
        return CreativeProtocol.validate(r);
    }
    static String difference(JSONObject before,JSONObject after)throws Exception{
        JSONArray a=before.getJSONArray("parts"),b=after.getJSONArray("parts");
        if(!before.getString("name").equals(after.getString("name"))||a.length()!=b.length())return null;
        String found=null;
        for(int i=0;i<a.length();i++){
            JSONObject x=a.getJSONObject(i),y=b.getJSONObject(i);String name=x.getString("name");
            if(!name.equals(y.getString("name")))return null;
            JSONObject old=material(before,x.getString("material")),n=material(after,y.getString("material"));
            for(String kind:new String[]{"material","kolor"}){
                Object value=kind.equals("material")?n.getString("texture"):n.getJSONArray("color");
                Object previous=kind.equals("material")?old.getString("texture"):old.getJSONArray("color");
                if(SketchEdit059.same(value,previous))continue;
                boolean match=false;try{match=SketchEdit059.same(modify(before,name,kind,value),after);}catch(Exception invalid){}
                if(match){if(found!=null)return null;found= "Zmieniono "+(kind.equals("material")?"materiał":kind)+" części "+name+" na "+(kind.equals("material")?label((String)value):SketchEdit059.hex((JSONArray)value))+".";}
            }
        }
        return found;
    }
    static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
        if(c.length==1)return new SketchPreview059.Result(HELP,null,null);
        JSONObject old=SketchPreview059.latest(history);if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
        try{
            LocalBlender059.bytes(old);String previous=LocalBlender059.revision(old);
            JSONObject before=CreativeProtocol.validate(old.getJSONObject("recipe"));
            Object v;if(c[0].equals("material"))v=surface(c[2]);else{
                JSONArray srgb=(JSONArray)MaterialChat059.controlValue("color",c[2]),named=TemplatePreset.namedColor(c[2]);v=named!=null?named:SketchEdit059.linear(srgb);
            }
            if(v==null)return new SketchPreview059.Result(BAD,null,null);
            JSONObject after=modify(before,c[1],c[0],v);String change=difference(before,after);
            if(change==null)return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
            SketchPreview059.Result r=SketchPreview059.present(previews,after,"studio",change+" Zachowałem pozostałe części i poprzednią wersję. To przybliżony szkic materiału.");
            if(r.anchor!=null)r.anchor.put("previous_sketch",previous);
            return r;
        }catch(IllegalArgumentException ex){return new SketchPreview059.Result(ex.getMessage()!=null&&ex.getMessage().startsWith("Część ma już")?ex.getMessage():BAD,null,null);}
        catch(Exception ex){return new SketchPreview059.Result(BAD,null,null);}
    }
}
