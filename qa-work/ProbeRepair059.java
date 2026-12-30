package pl.localagent.ai;
import java.io.*;
import java.util.Base64;
import java.nio.charset.StandardCharsets;

public final class ProbeRepair059 {
    static String decode(String encoded){
        return new String(Base64.getDecoder().decode(encoded),StandardCharsets.UTF_8);
    }
    static double[] sample(String line){
        String[] parts=line.split(",");
        if(parts.length!=3)throw new AssertionError();
        return new double[]{Double.parseDouble(parts[0]),Double.parseDouble(parts[1]),Double.parseDouble(parts[2])};
    }
    public static void main(String[] args)throws Exception{
        int cases=0,proposals=0;
        String project=ExampleMemory059.digest("fixture");
        try(BufferedReader in=new BufferedReader(new InputStreamReader(new FileInputStream(args[0]),StandardCharsets.US_ASCII))){
            for(String line;(line=in.readLine())!=null;){
                String[] row=line.split("\t");
                if(row.length!=1372)throw new AssertionError("sample count");
                String source=decode(row[1]),target=decode(row[2]),path="functions."+row[0];
                double[][] tests=new double[4][];
                for(int i=0;i<4;i++)tests[i]=sample(row[i+3]);
                String raw=ExampleMemory059.apply("{}",project,new ExampleMemory059.Request("save",path,tests),path,source).updated;
                ExampleRepair059.Result result=ExampleRepair059.plan(raw,project,path,source);
                if(!target.equals(result.proposal))throw new AssertionError("incorrect proposal "+proposals);
                FunctionProbe059.Function f=new FunctionProbe059.Function(result.proposal,row[0].equals("gd"));
                proposals++;
                for(int i=7;i<row.length;i++){
                    double[] values=sample(row[i]);
                    if(f.call(values)!=values[2])throw new AssertionError("holdout "+cases);
                    cases++;
                }
            }
        }
        if(proposals!=16||cases!=21840)throw new AssertionError();
        System.out.println("PASS "+proposals+" exact proposals checked on "+cases+" unseen CPython and Godot results");
    }
}
