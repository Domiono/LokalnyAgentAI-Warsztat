package pl.localagent.ai;
import org.json.*;
import java.util.*;

/** Test recipe geometry before rendering. Does not read or measure GLB files. */
public final class TestPropGeometry059 {
    private static void check(boolean ok,String name) {
        if(!ok)throw new AssertionError(name);
    }

    private static Map<String,JSONObject> verify(String kind,double w,double d,double h) throws Exception {
        JSONObject spec=new JSONObject().put("kind",kind).put("width",w).put("depth",d).put("height",h)
            .put("primary_color",CreativeTemplates.vec(.2,.3,.4))
            .put("secondary_color",CreativeTemplates.vec(.4,.4,.4)).put("surface","wood");
        JSONObject recipe=CreativeTemplates.expand(spec);
        JSONArray parts=recipe.getJSONArray("parts");
        int count=parts.length();
        check(count>0 && count<=40,kind);
        double[][] lo=new double[count][3],hi=new double[count][3];
        double[] lower={-w/2,-d/2,0},upper={w/2,d/2,h};
        double eps=1e-8;
        for(int a=0;a<3;a++) {
            double min=Double.POSITIVE_INFINITY,max=Double.NEGATIVE_INFINITY;
            for(int i=0;i<count;i++) {
                JSONObject p=parts.getJSONObject(i);
                check(p.getJSONArray("rotation").getDouble(a)==0,kind);
                check(p.getString("shape").matches("box|cylinder"),kind);
                double pos=p.getJSONArray("position").getDouble(a);
                double half=p.getJSONArray("size").getDouble(a)/2;
                lo[i][a]=pos-half;
                hi[i][a]=pos+half;
                min=Math.min(min,lo[i][a]);
                max=Math.max(max,hi[i][a]);
            }
            check(Math.abs(min-lower[a])<eps && Math.abs(max-upper[a])<eps,kind+" dimension "+a);
        }
        // Face contacts form a single connected graph, with no solid intersections.
        boolean[][] edge=new boolean[count][count];
        for(int i=0;i<count;i++)for(int j=0;j<i;j++) {
            int positive=0;
            boolean gap=false;
            for(int a=0;a<3;a++) {
                double overlap=Math.min(hi[i][a],hi[j][a])-Math.max(lo[i][a],lo[j][a]);
                if(overlap>eps)positive++;
                if(overlap < -eps)gap=true;
            }
            check(positive!=3,kind+" overlap "+i+" "+j);
            edge[i][j]=edge[j][i]=!gap && positive==2;
        }
        boolean[] seen=new boolean[count];
        seen[0]=true;
        for(int pass=0;pass<count;pass++)for(int i=0;i<count;i++)if(seen[i])
            for(int j=0;j<count;j++)if(edge[i][j])seen[j]=true;
        for(int i=0;i<count;i++)check(seen[i],kind+" unsupported part "+i);
        Map<String,JSONObject> named=new HashMap<>();
        for(int i=0;i<count;i++) {
            JSONObject part=parts.getJSONObject(i);
            named.put(part.getString("name"),part);
        }
        return named;
    }

    private static double face(JSONObject part,int axis,int side) throws Exception {
        return part.getJSONArray("position").getDouble(axis)+side*part.getJSONArray("size").getDouble(axis)/2;
    }

    private static void details() throws Exception {
        check(!verify("bench",1.95,.53,.9).containsKey("support_2"),"normal bench");
        check(verify("bench",1.951,.53,.9).containsKey("support_2"),"long bench");
        check(verify("bench",12,.53,.9).containsKey("back_support_5"),"wide bench");
        check(!verify("table",1.4,1.799,.9).containsKey("center_leg_0"),"table");
        check(verify("table",1.4,1.8,.9).containsKey("center_leg_0"),"deep table");
        check(verify("stool",.33,.38,.45).containsKey("footrest_x_0_1"),"footrest");
        check(verify("fence",12,.12,1).containsKey("post_cap_6"),"fence spans");
        check(!verify("bollard",.2,.2,.349).containsKey("top_disk"),"short bollard");
        check(verify("bollard",.2,.2,.35).containsKey("top_disk"),"bollard");
        check(!verify("streetlamp",.6,.2,.499).containsKey("collar"),"short lamp");
        check(verify("streetlamp",.6,.2,.5).containsKey("collar"),"lamp");
        check(verify("streetlamp",.6,.2,.625).containsKey("fin_3"),"cooling fins");
        Map<String,JSONObject> crate=verify("crate",.6,.4,.35);
        check(crate.containsKey("hinge_1"),"hinge");
        check(Math.abs(face(crate.get("lid_0"),2,-1)-face(crate.get("body_2"),2,1))<1e-8,"lid seam");
        Map<String,JSONObject> cabinet=verify("cabinet",.8,.4,.85);
        check(face(cabinet.get("stile_0_1"),1,-1)-face(cabinet.get("handle_0"),1,1)>.025,"handle gap");
    }

    public static void main(String[] args) throws Exception {
        double[][] nominal={{1.5,.52,.86},{.38,.38,.45},{1.2,.7,.75},{.6,.4,.35},
                            {.45,.45,.5},{.18,.18,.9},{1.2,.4,3.8},{1.8,.12,1.1},{.8,.4,.85}};
        int index=0;
        for(String kind:CreativeTemplates.KINDS) {
            for(double w:new double[]{.12,12})for(double d:new double[]{.12,5})for(double h:new double[]{.15,8})
                verify(kind,w,d,h);
            double[] dims=nominal[index++];
            verify(kind,dims[0],dims[1],dims[2]);
        }
        details();
        System.out.println("PASS: 95 prop recipes, dimensions, support, details and non-overlap");
    }
}
