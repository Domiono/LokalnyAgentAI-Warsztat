package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
import org.json.*;

final class CreativeTemplates {
    static final String[] KINDS={"bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet","chair"};
    static JSONObject schema()throws Exception{
        return CreativeProtocol.object(new JSONObject().put("kind",CreativeProtocol.type("string").put("enum",new JSONArray(Arrays.asList(KINDS)))).put("width",CreativeProtocol.num(.12,12)).put("depth",CreativeProtocol.num(.12,5)).put("height",CreativeProtocol.num(.15,8)).put("primary_color",CreativeProtocol.vec(0,1)).put("secondary_color",CreativeProtocol.vec(0,1)).put("surface",CreativeProtocol.type("string").put("enum",new JSONArray(Arrays.asList(CreativeProtocol.TEXTURES)))));
    }
    static JSONArray vec(double... a){JSONArray out=new JSONArray();for(double x:a)try{out.put(x);}catch(JSONException e){throw new IllegalArgumentException(e);}return out;}
    static void add(JSONArray parts,String name,double x,double y,double z,double w,double d,double h,String mat,String shape)throws Exception{
        parts.put(new JSONObject().put("name",name).put("shape",shape).put("position",vec(x,y,z)).put("size",vec(w,d,h)).put("rotation",vec(0,0,0)).put("material",mat).put("bevel",(shape.equals("box")||shape.equals("cylinder"))?Math.min(.004,Math.min(w,Math.min(d,h))*.12):0));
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
            case "chair": {
                double leg=Math.max(.018,Math.min(.065,Math.min(w,Math.min(d,h))*.10));
                double top=Math.max(.018,Math.min(.045,h*.045)),seat=h*.52;
                double side=(w-leg)/2,front=(d-leg)/2;
                for(int i=0;i<2;i++){
                    int sign=2*i-1;
                    box(p,"front_leg_"+i,sign*side,-front,(seat-top)/2,leg,leg,seat-top,steel);
                    box(p,"rear_upright_"+i,sign*side,front,h/2,leg,leg,h,steel);
                    box(p,"side_apron_"+i,sign*side,0,seat-top-leg/2,leg,d-2*leg,leg,steel);
                }
                box(p,"seat",0,-leg/2,seat-top/2,w,d-leg,top,"primary");
                double backH=(h-seat)*.55;
                box(p,"backrest",0,front,h-backH/2,w-2*leg,leg,backH,"primary");
                break;
            }
            case "stool": case "table": case "bench": {
                boolean bench=k.equals("bench");
                double top=Math.max(.018,Math.min(.052,h*.055)), seat=bench?h*.52:h;
                double leg=Math.max(.02,Math.min(.07,Math.min(w,d)*.12));
                double beam=Math.max(.016,Math.min(.055,h*.06));
                int frames=Math.max(2,Math.min(6,(int)Math.ceil(w/1.95)+1));
                double end=w/2-Math.min(.20,w*.13), legY=d/2-Math.min(.22,d*.14);
                double step=2*end/(frames-1);
                if(bench) {
                    int count=Math.max(3,Math.min(5,(int)(d/.085)));
                    double gap=Math.min(.009,d/count*.12), plank=(d-(count-1)*gap)/count;
                    for(int i=0;i<count;i++) {
                        double y=-d/2+plank/2+i*(plank+gap);
                        box(p,"seat_"+i,0,y,seat-top/2,w,plank,top,"primary");
                    }
                    double thickness=Math.min(.038,d*.18);
                    for(int i=0;i<2;i++) {
                        box(p,"back_board_"+i,0,d/2-leg-thickness/2,
                            seat+(.43+.38*i)*(h-seat),w,thickness,(h-seat)*.32,"primary");
                    }
                } else {
                    box(p,"top",0,0,seat-top/2,w,d,top,"primary");
                }
                // Place additional frames under wide furniture instead of stretching two legs apart.
                for(int i=0;i<frames;i++) {
                    double x=-end+i*step;
                    if(bench) {
                        box(p,"support_"+i,x,0,seat-top-beam/2,leg,d*.94,beam,steel);
                        box(p,"back_support_"+i,x,(d-leg)/2,(seat+h)/2,leg,leg,h-seat,steel);
                    } else {
                        box(p,"apron_y_"+i,x,0,seat-top-beam/2,leg,2*legY-leg,beam,steel);
                    }
                    double foot=seat-top-(bench?beam:0);
                    for(int j=0;j<2;j++) {
                        int sign=2*j-1;
                        box(p,"leg_"+(2*i+j),x,sign*legY,foot/2,leg,leg,foot,steel);
                        if(!bench && i<frames-1) {
                            box(p,"apron_x_"+i+"_"+j,x+step/2,sign*legY,seat-top-beam/2,
                                    step-leg,leg,beam,steel);
                        }
                    }
                    if(d>=1.8) {
                        double centerLeg=seat-top-beam;
                        box(p,"center_leg_"+i,x,0,centerLeg/2,leg,leg,centerLeg,steel);
                    } else if(k.equals("stool") && frames<=3) {
                        double bar=Math.max(.016,Math.min(.03,Math.min(leg*.6,h*.08)));
                        box(p,"footrest_y_"+i,x,0,h*.29,bar,2*legY-leg,bar,steel);
                        if(i<frames-1) for(int j=0;j<2;j++) {
                            box(p,"footrest_x_"+i+"_"+j,x+step/2,(2*j-1)*legY,h*.29,step-leg,bar,bar,steel);
                        }
                    }
                }
                break;
            }
            case "crate": {
                double band=Math.min(.021,Math.min(d,h)*.14), strap=Math.max(.018,w*.077);
                double depth=d-2*band, lid=Math.min(.086,(h-2*band)*.23), body=h-2*band-lid;
                double split=band+body;
                int rows=Math.max(1,Math.min(4,(int)(body/.065)));
                int boards=Math.max(1,Math.min(5,(int)(depth/.085)));
                for(int i=0;i<rows;i++)
                    box(p,"body_"+i,0,0,band+(i+.5)*body/rows,w,depth,body/rows,"primary");
                for(int i=0;i<boards;i++)
                    box(p,"lid_"+i,0,-depth/2+(i+.5)*depth/boards,split+lid/2,w,depth/boards,lid,"primary");
                for(int i=0;i<2;i++) {
                    double x=(2*i-1)*w*.34;
                    for(int j=0;j<2;j++) {
                        int sign=2*j-1;
                        double y=sign*(d-band)/2;
                        box(p,"band_z_"+i+"_"+j,x,y,band+body/2,strap,band,body,steel);
                        box(p,"band_lid_"+i+"_"+j,x,y,split+lid/2,strap,band,lid,steel);
                        box(p,"band_y_"+i+"_"+j,x,0,h/2+sign*(h-band)/2,strap,d,band,steel);
                    }
                    box(p,"hinge_"+i,(2*i-1)*w*.18,(d-band)/2,split,
                            Math.min(.07,w*.13),band,Math.min(.048,lid*1.35),steel);
                }
                double latch=Math.max(.04,Math.min(.098,(h-2*band)*.34));
                box(p,"latch",0,(band-d)/2,split-latch*.2,Math.max(.021,Math.min(.082,w*.15)),band,latch,steel);
                break;
            }
            case "cabinet": {
                double door=Math.max(.032,Math.min(.042,d*.11));
                double handle=Math.max(.032,Math.min(.045,d*.18)),gap=Math.min(.006,w*.04);
                double cap=Math.max(.018,Math.min(.034,h*.05)),toe=Math.max(.02,Math.min(.063,h*.08));
                double depth=d-door-handle,height=h-toe-cap,y=(door+handle)/2,z=toe+height/2;
                box(p,"plinth",0,y,toe/2,w*.92,depth*.8,toe,steel);
                box(p,"body",0,y,z,w,depth,height,"primary");
                box(p,"top",0,handle/2,h-cap/2,w,d-handle,cap,"primary");
                double paneW=w*.5-gap,paneH=height-Math.min(.012,height*.08);
                double stile=Math.min(.054,Math.min(paneW*.295,paneH*.19));
                double front=handle-d/2,trim=.015;
                double gripW=Math.min(.018,stile),gripH=Math.max(.045,Math.min(.165,paneH*.32));
                for(int i=0;i<2;i++) {
                    int sign=2*i-1;
                    double x=sign*w*.25;
                    box(p,"door_"+i,x,front+(trim+door)/2,z,paneW,door-trim,paneH,"primary");
                    for(int j=0;j<2;j++) {
                        int side=2*j-1;
                        box(p,"stile_"+i+"_"+j,x+side*(paneW-stile)/2,front+trim/2,z,stile,trim,paneH,"primary");
                        box(p,"rail_"+i+"_"+j,x,front+trim/2,z+side*(paneH-stile)/2,
                                paneW-2*stile,trim,stile,"primary");
                    }
                    double gripX=sign*(gap+stile)/2,gripZ=toe+height*.54;
                    box(p,"handle_"+i,gripX,-d/2+.008,gripZ,gripW,.016,gripH,steel);
                    for(int j=0;j<2;j++) {
                        box(p,"standoff_"+i+"_"+j,gripX,-d/2+(handle+.016)/2,
                                gripZ+(2*j-1)*(gripH-.016)/2,gripW,handle-.016,.016,steel);
                    }
                }
                break;
            }
            case "planter": {
                double wall=Math.min(.04,Math.min(w,Math.min(d,h))*.15),lip=Math.min(.008,wall*.2);
                box(p,"bottom",0,0,wall/2,w,d,wall,"primary");
                for(int i=0;i<2;i++)for(int j=0;j<2;j++) {
                    int sign=2*i-1;
                    String label=j==0?"side":"rim", mat=j==0?"primary":steel;
                    double z=j==0?h/2:h-wall/2, height=j==0?h-2*wall:wall;
                    double inset=j==0?lip:0, width=w-2*inset, depth=d-2*inset;
                    box(p,label+"_x_"+i,0,sign*(depth-wall)/2,z,width,wall,height,mat);
                    box(p,label+"_y_"+i,sign*(width-wall)/2,0,z,wall,depth-2*wall,height,mat);
                }
                break;
            }
            case "bollard": {
                double disk=h>=.35?Math.min(.025,h*.055):0;
                String[] names={"foot","pole","band","cap"};
                double[] levels={0,.13*h,.70*h,.82*h,h-disk}, scale={1,.69,.72,.69};
                for(int i=0;i<4;i++) {
                    double lo=levels[i], hi=levels[i+1];
                    add(p,names[i],0,0,(lo+hi)/2,w*scale[i],d*scale[i],hi-lo,
                        i%2==0?steel:"primary","cylinder");
                }
                if(disk>0)add(p,"top_disk",0,0,h-disk/2,w*.72,d*.72,disk,steel,"cylinder");
                break;
            }
            case "streetlamp": {
                double base=Math.min(d,w*.32), pole=Math.max(.016,Math.min(base*.4,.14));
                double foot=Math.min(.18,h*.16), housing=Math.min(.18,h*.12), lens=Math.min(.05,h*.11);
                double x=(base-w)/2;
                add(p,"base",x,0,foot/2,base,base,foot,steel,"cylinder");
                double collar=h>=.5?Math.min(.105,h*.04):0;
                if(collar>0){
                    double diameter=Math.min(base*.78,pole*1.48);
                    add(p,"collar",x,0,foot+collar/2,diameter,diameter,collar,steel,"cylinder");
                }
                add(p,"pole",x,0,(h+foot+collar-housing)/2,pole,pole,h-foot-collar-housing,"primary","cylinder");
                double start=x-pole/2,end=w*.14;
                box(p,"arm",(start+end)/2,0,h-housing/2,end-start,pole,housing,"primary");
                double fin=housing>=.075 && w>=.5?.02:0;
                box(p,"light_housing",w*.32,0,h-(housing+fin)/2,w*.36,d,housing-fin,"primary");
                if(fin>0)for(int i=0;i<4;i++) {
                    box(p,"fin_"+i,w*(.2+.08*i),0,h-fin/2,Math.min(.04,w*.036),d*.70,fin,steel);
                }
                mats.put(new JSONObject().put("id","lens").put("color",vec(.91,.86,.68))
                    .put("texture","solid").put("roughness",.23).put("metallic",0));
                box(p,"lens",w*.32,0,h-housing-lens/2,w*.30,d*.84,lens,"lens");
                break;
            }
            case "fence": {
                double t=Math.min(.12,Math.min(d,w*.2)),rail=Math.min(.092,h*.18);
                double cap=Math.max(.016,Math.min(.04,h*.10));
                int spans=Math.max(1,Math.min(6,(int)Math.ceil((w-t)/2.15)));
                double pitch=(w-t)/spans;
                for(int i=0;i<=spans;i++){
                    double x=(t-w)/2+i*pitch;
                    box(p,"post_"+i,x,0,(h-cap)/2,t*.86,d*.90,h-cap,steel);
                    box(p,"post_cap_"+i,x,0,h-cap/2,t,d,cap,steel);
                    if(i<spans)for(int j=0;j<2;j++)
                        box(p,"rail_"+i+"_"+j,x+pitch/2,0,h*(j==0?.34:.76),pitch-t*.86,t*.70,rail,"primary");
                }
                break;
            }
            default:throw new IOException("Nieznany szablon.");
        }
        return CreativeProtocol.validate(new JSONObject().put("name",k).put("materials",mats).put("parts",p));
    }
    static JSONObject request(String task,String error)throws Exception{
        if(task.length()<3||task.length()>1200)throw new IOException("Opisz prosty rekwizyt (3–1200 znaków).");
        String prompt="Dobierz parametry jednego cywilnego rekwizytu 3D z dostępnych rodzajów. Zwróć dokładnie JSON schematu. bench=ławka, stool=stołek, table=stół, crate=skrzynia, planter=donica, bollard=słupek, streetlamp=latarnia, fence=ogrodzenie, cabinet=szafka, chair=krzesło. Wymiary w metrach, wysokość ławki obejmuje oparcie. Kolory RGB 0–1. surface wybierz wood/stone/metal/fabric/solid. Nie twórz kodu.";
        JSONArray messages=new JSONArray().put(new JSONObject().put("role","system").put("content",prompt)).put(new JSONObject().put("role","user").put("content",task+(error.isEmpty()?"":"\nPopraw parametry: "+error.substring(0,Math.min(error.length(),300)))));
        return new JSONObject().put("model","local").put("messages",messages).put("temperature",.1).put("max_tokens",300).put("response_format",new JSONObject().put("type","json_object").put("schema",schema()));
    }
}
