import java.util.*;
public class FlowGrantTest{
 interface Check{void run()throws Exception;}
 static void hold(Check c)throws Exception{try{c.run();throw new AssertionError("not held");}catch(java.io.IOException expected){}}
 static void eq(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  byte[] s="source".getBytes("UTF-8"),a="archive".getBytes("UTF-8");
  String p=FlowGrant.sha("project".getBytes()),r=FlowGrant.sha("row".getBytes()),i=FlowGrant.sha("incarnation".getBytes()),x=FlowGrant.sha(s),y=FlowGrant.sha(a);
  FlowGrant.Scope scope=new FlowGrant.Scope(p,r,i,x,y,9);
  FlowGrant gate=new FlowGrant();
  hold(()->gate.begin(scope,"preview",0,false,true));
  FlowGrant.Grant g=gate.begin(scope,"preview",0,true,true);
  eq(Arrays.equals(gate.consume(g,scope,"preview",100,true,true,s,a),s));
  hold(()->gate.consume(g,scope,"preview",100,true,true,s,a));
  FlowGrant.Grant stale=gate.begin(scope,"export_html",100,true,true);
  hold(()->gate.consume(stale,new FlowGrant.Scope(p,r,i,x,y,10),"export_html",200,true,true,s,a));
  FlowGrant.Grant rotated=gate.begin(scope,"export_zip",100,true,true);
  hold(()->gate.consume(rotated,new FlowGrant.Scope(p,r,FlowGrant.sha("new inc".getBytes()),x,y,9),"export_zip",200,true,true,s,a));
  FlowGrant.Grant expired=gate.begin(scope,"export_html",100,true,true);
  hold(()->gate.consume(expired,scope,"export_html",30101,true,true,s,a));
  FlowGrant.Grant cancelled=gate.begin(scope,"export_html",100,true,true);gate.cancel();
  hold(()->gate.consume(cancelled,scope,"export_html",200,true,true,s,a));
  FlowGrant.Grant corrupt=gate.begin(scope,"export_zip",100,true,true);byte[] wrong=s.clone();wrong[0]^=1;
  hold(()->gate.consume(corrupt,scope,"export_zip",200,true,true,wrong,a));
  FlowGrant.Grant hidden=gate.begin(scope,"preview",100,true,true);
  hold(()->gate.consume(hidden,scope,"preview",200,true,false,s,a));
  FlowGrant.Grant good=gate.begin(scope,"export_zip",100,true,true);
  eq(Arrays.equals(gate.consume(good,scope,"export_zip",200,true,false,s,a),a));
  System.out.println("FLOW_GRANT_REBUILT_10_CASES_OK");
 }
}
