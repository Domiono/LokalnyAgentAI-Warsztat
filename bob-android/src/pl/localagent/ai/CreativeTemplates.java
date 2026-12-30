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
        parts.put(new JSONObject().put("name",name).put("shape",shape).put("position",vec(x,y,z)).put("size",vec(w,d,h)).put("rotation",vec(0,0,0)).put("material",mat).put("bevel",shape.equals("box")?Math.min(.004,Math.min(w,Math.min(d,h))*.12):0));
    }
    static void box(JSONArray a,String n,double x,double y,double z,double w,double d,double h,String mat)throws Exception{add(a,n,x,y,z,w,d,h,mat,"box");}
    static JSONObject expand(JSONObject spec)throws Exception{
        CreativeProtocol.keys(spec,"kind","width","depth","height","primary_color","secondary_color","surface");
        String k=spec.getString("kind"),surface=spec.getString("surface");
        if(!Arrays.asList(KINDS).contains(k)||!Arrays.asList(CreativeProtocol.TEXTURES).contains(surface))throw new IOException("Nieobsługiwany rodzaj.");
        double w=CreativeProtocol.number(spec.get("width"),.12,12),d=CreativeProtocol.number(spec.get("depth"),.12,5),h=CreativeProtocol.number(spec.get("height"),.15,8);
        CreativeProtocol.vector(spec.getJSONArray("primary_color"),0,1);CreativeProtocol.vector(spec.getJSONArray("secondary_color"),0,1);
        JSONArray mats=new JSONArray().put(new JSONObject().put("id","primary").put("color",spec.getJSONArray("primary_color")).put("texture",surface).put("roughness",surface.equals("metal")?.4:.72).put("metallic",surface.equals("metal")?.65:0)).put(new JSONObject().put("id","secondary").put("color",spec.getJSONArray("secondary_color")).put("texture","metal").put("roughness",.45).put("metallic",.65));
        JSONArray p=new JSONArray();
        // Dimensions describe the complete prop, including feet, rails, handles and trim.
        final String steel="secondary";
        switch(k){
            case "stool": case "table": case "bench": {
                boolean bench=k.equals("bench");
                double top=Math.max(.018,Math.min(.052,h*.055)), seat=bench?h*.52:h;
                double leg=Math.max(.02,Math.min(.07,Math.min(w,d)*.12));
                double beam=Math.max(.016,Math.min(.055,h*.06));
                if(bench) {
                    // Both rails sit directly under all slats, including the middle one.
                    int count=Math.max(3,Math.min(5,(int)(d/.085)));
                    double gap=Math.min(.009,d/count*.12), plank=(d-(count-1)*gap)/count;
                    for(int i=0;i<count;i++) {
                        double y=-d/2+plank/2+i*(plank+gap);
                        box(p,"seat_"+i,0,y,seat-top/2,w,plank,top,"primary");
                    }
                    for(int i=0;i<2;i++) {
                        double x=(2*i-1)*w*.37;
                        box(p,"support_"+i,x,0,seat-top-beam/2,leg,d*.94,beam,steel);
                        box(p,"back_support_"+i,x,(d-leg)/2,(seat+h)/2,leg,leg,h-seat,steel);
                    }
                    double thickness=Math.min(.038,d*.18);
                    for(int i=0;i<2;i++) {
                        box(p,"back_board_"+i,0,d/2-leg-thickness/2,
                            seat+(.43+.38*i)*(h-seat),w,thickness,(h-seat)*.32,"primary");
                    }
                } else {
                    box(p,"top",0,0,seat-top/2,w,d,top,"primary");
                    for(int i=0;i<2;i++) {
                        int sign=2*i-1;
                        box(p,"apron_x_"+i,0,sign*d*.36,seat-top-beam/2,w*.74-leg,leg,beam,steel);
                        box(p,"apron_y_"+i,sign*w*.37,0,seat-top-beam/2,leg,d*.72-leg,beam,steel);
                    }
                }
                double foot=seat-top-(bench?beam:0);
                for(int i=0;i<2;i++)for(int j=0;j<2;j++)
                    box(p,"leg_"+(2*i+j),(2*i-1)*w*.37,(2*j-1)*d*.36,foot/2,leg,leg,foot,steel);
                break;
            }
            case "crate": {
                double band=Math.min(.021,Math.min(d,h)*.14), strap=Math.max(.018,w*.077);
                box(p,"body",0,0,h/2,w,d-2*band,h-2*band,"primary");
                for(int i=0;i<2;i++) for(int j=0;j<2;j++) {
                    double x=(2*i-1)*w*.34;
                    int sign=2*j-1;
                    box(p,"band_z_"+i+"_"+j,x,sign*(d-band)/2,h/2,strap,band,h-2*band,steel);
                    box(p,"band_y_"+i+"_"+j,x,0,h/2+sign*(h-band)/2,strap,d,band,steel);
                }
                break;
            }
            case "cabinet": {
                double door=Math.min(.027,d*.16), handle=Math.min(.04,d*.19), gap=Math.min(.007,w*.04);
                box(p,"body",0,(door+handle)/2,h/2,w,d-door-handle,h,"primary");
                for(int i=0;i<2;i++) {
                    int sign=2*i-1;
                    box(p,"door_"+i,sign*w*.25,-d/2+handle+door/2,h/2,w*.5-gap,door,h*.96,"primary");
                    box(p,"handle_"+i,sign*Math.min(.055,w*.15),(handle-d)/2,
                        h*.53,Math.min(.024,w*.14),handle,Math.min(.14,h*.15),steel);
                }
                break;
            }
            case "planter": {
                double wall=Math.min(.04,Math.min(w,Math.min(d,h))*.15);
                box(p,"bottom",0,0,wall/2,w,d,wall,"primary");
                for(int i=0;i<2;i++)for(int j=0;j<2;j++) {
                    int sign=2*i-1;
                    String label=j==0?"side":"rim", mat=j==0?"primary":steel;
                    double z=j==0?h/2:h-wall/2, height=j==0?h-2*wall:wall;
                    box(p,label+"_x_"+i,0,sign*(d-wall)/2,z,w,wall,height,mat);
                    box(p,label+"_y_"+i,sign*(w-wall)/2,0,z,wall,d-2*wall,height,mat);
                }
                break;
            }
            case "bollard": {
                String[] names={"foot","pole","band","cap"};
                double[] levels={0,.13,.70,.82,1}, scale={1,.69,.72,.69};
                for(int i=0;i<4;i++) {
                    double lo=levels[i], hi=levels[i+1];
                    add(p,names[i],0,0,h*(lo+hi)/2,w*scale[i],d*scale[i],h*(hi-lo),
                        i%2==0?steel:"primary","cylinder");
                }
                break;
            }
            case "streetlamp": {
                double base=Math.min(d,w*.32), pole=Math.max(.016,Math.min(base*.4,.14));
                double foot=Math.min(.18,h*.16), housing=Math.min(.18,h*.12), lens=Math.min(.05,h*.11);
                double x=(base-w)/2;
                add(p,"base",x,0,foot/2,base,base,foot,steel,"cylinder");
                add(p,"pole",x,0,(h+foot-housing)/2,pole,pole,h-foot-housing,steel,"cylinder");
                double start=x-pole/2,end=w*.14;
                box(p,"arm",(start+end)/2,0,h-housing/2,end-start,pole,housing,steel);
                box(p,"light_housing",w*.32,0,h-housing/2,w*.36,d,housing,"primary");
                mats.put(new JSONObject().put("id","lens").put("color",vec(.91,.86,.68))
                    .put("texture","solid").put("roughness",.23).put("metallic",0));
                box(p,"lens",w*.32,0,h-housing-lens/2,w*.30,d*.84,lens,"lens");
                break;
            }
            case "fence": {
                double t=Math.min(.12,Math.min(d,w*.2)),rail=Math.min(.068,h*.19);
                for(int i=0;i<2;i++)box(p,"post_"+i,(2*i-1)*(w-t)/2,0,h/2,t,d,h,steel);
                for(int i=0;i<2;i++)box(p,"rail_"+i,0,0,h*(i==0?.35:.8),w-2*t,t,rail,"primary");
                break;
            }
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
