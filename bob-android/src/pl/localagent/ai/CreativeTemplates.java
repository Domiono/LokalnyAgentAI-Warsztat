package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
import org.json.*;

final class CreativeTemplates {
    static final String[] KINDS={"bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet"};
    static JSONObject schema()throws Exception{
        return CreativeProtocol.object(new JSONObject().put("kind",CreativeProtocol.type("string").put("enum",new JSONArray(Arrays.asList(KINDS)))).put("width",CreativeProtocol.num(.12,12)).put("depth",CreativeProtocol.num(.12,5)).put("height",CreativeProtocol.num(.15,8)).put("primary_color",CreativeProtocol.vec(0,1)).put("secondary_color",CreativeProtocol.vec(0,1)).put("surface",CreativeProtocol.type("string").put("enum",new JSONArray(Arrays.asList(CreativeProtocol.TEXTURES)))));
    }
    static JSONArray vec(double... a){JSONArray out=new JSONArray();for(double x:a)try{out.put(x);}catch(JSONException e){throw new IllegalArgumentException(e);}return out;}
    static void add(JSONArray parts,String name,double x,double y,double z,double w,double d,double h,String mat,String shape)throws Exception{
        w=Math.max(.015,w);d=Math.max(.015,d);h=Math.max(.015,h);
        parts.put(new JSONObject().put("name",name).put("shape",shape).put("position",vec(x,y,z)).put("size",vec(w,d,h)).put("rotation",vec(0,0,0)).put("material",mat).put("bevel",shape.equals("box")?Math.min(.008,Math.min(w,Math.min(d,h))*.18):0));
    }
    static void box(JSONArray a,String n,double x,double y,double z,double w,double d,double h,String mat)throws Exception{add(a,n,x,y,z,w,d,h,mat,"box");}
    static JSONObject expand(JSONObject spec)throws Exception{
        CreativeProtocol.keys(spec,"kind","width","depth","height","primary_color","secondary_color","surface");
        String k=spec.getString("kind"),surface=spec.getString("surface");
        if(!Arrays.asList(KINDS).contains(k)||!Arrays.asList(CreativeProtocol.TEXTURES).contains(surface))throw new IOException("Nieobsługiwany rodzaj.");
        double w=CreativeProtocol.number(spec.get("width"),.12,12),d=CreativeProtocol.number(spec.get("depth"),.12,5),h=CreativeProtocol.number(spec.get("height"),.15,8);
        CreativeProtocol.vector(spec.getJSONArray("primary_color"),0,1);CreativeProtocol.vector(spec.getJSONArray("secondary_color"),0,1);
        JSONArray mats=new JSONArray().put(new JSONObject().put("id","primary").put("color",spec.getJSONArray("primary_color")).put("texture",surface).put("roughness",.72).put("metallic",surface.equals("metal")?.65:0)).put(new JSONObject().put("id","secondary").put("color",spec.getJSONArray("secondary_color")).put("texture","metal").put("roughness",.45).put("metallic",.65));
        JSONArray p=new JSONArray();
        switch(k){
            case "stool":case "table":case "bench":{
                double top=Math.max(.025,Math.min(.07,h*.09)),height=k.equals("bench")?Math.max(.28,h*.52):h;
                if(k.equals("bench"))for(int i=0;i<3;i++)box(p,"seat_"+i,0,-d/2+(i+.5)*d/3,height-top/2,w,d/3*.95,top,"primary");
                else box(p,"top",0,0,height-top/2,w,d,top,"primary");
                double leg=Math.max(.025,Math.min(.085,Math.min(w,d)*.13));int i=0;
                for(double x:new double[]{-w*.37,w*.37})for(double y:new double[]{-d*.36,d*.36})box(p,"leg_"+i++,x,y,(height-top)/2,leg,leg,height-top,"secondary");
                if(k.equals("bench")){double bh=Math.max(.15,h-height);i=0;for(double x:new double[]{-w*.37,w*.37})box(p,"back_support_"+i++,x,d*.40,height+bh/2,leg,leg,bh+top,"secondary");
                    for(i=0;i<2;i++)box(p,"back_board_"+i,0,d*.40,height+(i+.5)*bh/2,w,.045,bh*.45,"primary");}break;}
            case "crate":
                box(p,"body",0,0,h/2,w,d,h,"primary");box(p,"strap_0",-w*.34,0,h/2,w*.09,d+.02,h+.02,"secondary");box(p,"strap_1",w*.34,0,h/2,w*.09,d+.02,h+.02,"secondary");break;
            case "cabinet":
                box(p,"body",0,0,h/2,w,d,h,"primary");int i=0;for(double x:new double[]{-w*.25,w*.25}){box(p,"door_"+i,x,-d/2-.015,h/2,w*.48,.03,h*.94,"primary");box(p,"handle_"+i++,x+w*.1,-d/2-.045,h*.53,.024,.04,Math.min(.14,h*.15),"secondary");}break;
            case "planter":
                add(p,"pot",0,0,h/2,w,d,h,"primary","cylinder");add(p,"rim",0,0,h*.93,w*1.04,d*1.04,Math.max(.035,h*.13),"secondary","cylinder");break;
            case "bollard":
                add(p,"pole",0,0,h/2,w,d,h,"primary","cylinder");add(p,"cap",0,0,h,w*1.04,d*1.04,Math.max(.025,h*.09),"secondary","sphere");break;
            case "streetlamp":
                double pole=Math.max(.055,Math.min(.2,w*.10));add(p,"pole",0,0,h*.46,pole,pole,h*.92,"secondary","cylinder");add(p,"base",0,0,.07,pole*2.7,pole*2.7,.14,"secondary","cylinder");
                box(p,"arm",w*.23,0,h*.86,w*.5,pole,pole,"secondary");box(p,"light_housing",w*.46,0,h*.86,w*.32,Math.max(d*.45,pole*2),Math.max(.04,h*.045),"primary");break;
            case "fence":
                double t=Math.max(.035,Math.min(.12,d));box(p,"post_0",-w*.46,0,h/2,t,t,h,"secondary");box(p,"post_1",w*.46,0,h/2,t,t,h,"secondary");box(p,"rail_0",0,0,h*.35,w,t,t,"primary");box(p,"rail_1",0,0,h*.8,w,t,t,"primary");break;
            default:throw new IOException("Nieznany szablon.");
        }
        return CreativeProtocol.validate(new JSONObject().put("name",k).put("materials",mats).put("parts",p));
    }
    static JSONObject request(String task,String error)throws Exception{
        if(task.length()<3||task.length()>1200)throw new IOException("Opisz prosty rekwizyt (3–1200 znaków).");
        String prompt="Dobierz parametry jednego cywilnego rekwizytu 3D z dostępnych rodzajów. Zwróć dokładnie JSON schematu. bench=ławka, stool=stołek, table=stół, crate=skrzynia, planter=donica, bollard=słupek, streetlamp=latarnia, fence=ogrodzenie, cabinet=szafka. Wymiary w metrach, wysokość ławki obejmuje oparcie. Kolory RGB 0–1. surface wybierz wood/stone/metal/fabric/solid. Nie twórz kodu.";
        JSONArray messages=new JSONArray().put(new JSONObject().put("role","system").put("content",prompt)).put(new JSONObject().put("role","user").put("content",task+(error.isEmpty()?"":"\nPopraw parametry: "+error.substring(0,Math.min(error.length(),300)))));
        return new JSONObject().put("model","local").put("messages",messages).put("temperature",.1).put("max_tokens",300).put("response_format",new JSONObject().put("type","json_object").put("schema",schema()));
    }
}
