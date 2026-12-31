package pl.localagent.ai;
/** Actual bounded numeric evaluator regression; full synthetic case rows, no model inference. */
public final class FunctionalNumeric067Parity{
 public static void main(String[] args)throws Exception{
  String[] correct={"(x+y)/2","x-x*y/100","60*x+y","max(x-y,0)"};
  String[] mixed={"x+y","x","60*x+y"};
  int all=0,partial=0,ok=0;
  for(int i=0;i<correct.length;i++){
   FunctionProbe059.Function f=new FunctionProbe059.Function("def fn(x,y):\n    return "+correct[i]+"\n",false);
   int n=FunctionalModel067.scoreCode(f,FunctionalModel067.CASES[i].checks);
   if(n!=5)throw new AssertionError("case "+i+" got "+n);all+=n;
  }
  for(int i=0;i<mixed.length;i++){
   FunctionProbe059.Function f=new FunctionProbe059.Function("def fn(x,y):\n    return "+mixed[i]+"\n",false);
   int n=FunctionalModel067.scoreCode(f,FunctionalModel067.CASES[i].checks);
   partial+=n;if(n==5)ok++;
   if(n!=new int[]{0,1,5}[i])throw new AssertionError("mixed "+i+" got "+n);
  }
  if(all!=20||partial!=6||ok!=1)throw new AssertionError();
  System.out.println("PASS JVM actual FunctionalModel067.scoreCode: 20/20 complete, mixed 6/20 with 1/4 tasks");
 }
}
