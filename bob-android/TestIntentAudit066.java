package pl.localagent.ai;
public class TestIntentAudit066 { public static void main(String[] args) {
 int n=0,held=0,wrong=0;
 for(String[] row:IntentBenchmark066.CASES){
  String result=IntentAudit066.route(row[0]).kind;
  System.out.println(row[1]+" -> "+result+" "+row[0]);if(row[1].equals(result))n++;if(result.equals("F"))held++;else if(!row[1].equals(result))wrong++;
 }if(n!=18||held!=3||wrong!=0)throw new AssertionError(n+"/"+held+"/"+wrong);
}}
