package pl.localagent.ai;

import org.json.JSONObject;

/** Opt-in test, suitable for a JVM with -Xmx24m. Compare with graphics_maps059.py. */
public final class MapSweep059 {
    private static void run(int n,int i) throws Exception {
        String kind=MaterialProtocol.KINDS[i];
        JSONObject recipe=MaterialProtocol.preset(kind,n,Integer.MAX_VALUE-i)
                .put("color",i%2==1?CreativeTemplates.vec(1,.1,.56789):CreativeTemplates.vec(0,.9,.1222))
                .put("scale",new double[]{1,8,2.5}[i%3]);
        long start=System.nanoTime();
        MaterialEngine.Maps maps=MaterialEngine.generate(recipe);
        long micros=(System.nanoTime()-start)/1000;
        Runtime rt=Runtime.getRuntime();
        System.out.println("GENERATE059 "+n+" "+kind+" "+micros+" "+(rt.totalMemory()-rt.freeMemory()));
        byte[][] data={maps.color,maps.normal,maps.rough,maps.height};
        for(int j=0;j<data.length;j++) {
            int channels=j<2?3:1;
            byte[] png=MaterialEngine.png(n,data[j],channels);
            if(!PbrVerify054.map(png,n,channels))throw new AssertionError(kind+" map "+j);
            System.out.println("MAP059 "+n+" "+kind+" "+PbrVerify054.NAMES[j]+" "+ArtifactPhoto.sha(data[j]));
        }
    }

    public static void main(String[] args) throws Exception {
        int max=args.length==0?256:Integer.parseInt(args[0]);
        if(max!=256&&max!=512&&max!=1024)throw new IllegalArgumentException("Expected 256, 512 or 1024");
        for(int n=256;n<=max;n*=2)for(int i=0;i<MaterialProtocol.KINDS.length;i++)run(n,i);
    }
}
