package pl.localagent.ai;
import org.json.*;

/** Test recipe geometry before rendering. Does not read or measure GLB files. */
public final class TestPropGeometry059 {
    private static void check(boolean ok,String name) {
        if(!ok)throw new AssertionError(name);
    }

    private static void verify(String kind,double w,double d,double h) throws Exception {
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
    }

    public static void main(String[] args) throws Exception {
        for(String kind:CreativeTemplates.KINDS) {
            for(double w:new double[]{.12,12})for(double d:new double[]{.12,5})for(double h:new double[]{.15,8})
                verify(kind,w,d,h);
            verify(kind,1.5,.52,.86);
        }
        System.out.println("PASS: 81 prop recipes, dimensions, support and non-overlap");
    }
}
