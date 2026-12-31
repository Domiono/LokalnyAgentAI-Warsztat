package pl.localagent.ai;
import java.util.*;import java.util.regex.*;import org.json.*;
final class ProgramAdvice070 {
 static String objective(String s)throws Exception{if(s==null||s.trim().isEmpty()||s.length()>1000||PersonalMemory.sensitive(s)||!ProjectReadPolicy.scrub(s).equals(s))throw new IllegalArgumentException();return s.trim();}
 static final String SYSTEM="Zwróć wyłącznie JSON opis programu offline: platform offline_browser, network none, title, nodes i outputs. node number: id,op,label,min,max,integer; formula: id,op,expression; compare: id,op,left,right,relation (gte,lte,gt,lt,eq); select: id,op,condition,yes,no. outputs: ref,label. Nie wymyślaj brakujących wymagań, wtedy zwróć {}. Bez plików, sieci, kodu i narzędzi.";
 static JSONObject manual(JSONObject f)throws Exception{
  if(!GoalContract068.keys(f,"title","inputs","operations","outputs"))throw new IllegalArgumentException();
  JSONArray inputs=f.getJSONArray("inputs"),ops=f.getJSONArray("operations"),out=f.getJSONArray("outputs"),nodes=new JSONArray(),outputs=new JSONArray();
  if(inputs.length()<1||inputs.length()>6||ops.length()<1||ops.length()>12)throw new IllegalArgumentException();
  Set<String> numeric=new HashSet<>();Map<String,String> labels=new HashMap<>();
  for(int j=0;j<inputs.length();j++){JSONObject x=inputs.getJSONObject(j);if(!GoalContract068.keys(x,"label","min","max","integer"))throw new IllegalArgumentException();String i="p"+(j+1);numeric.add(i);labels.put(i,x.getString("label"));nodes.put(new JSONObject(x.toString()).put("id",i).put("op","number"));}
  for(int j=0;j<ops.length();j++){JSONObject x=ops.getJSONObject(j);if(!GoalContract068.keys(x,"label","left","operator","right","yes","no"))throw new IllegalArgumentException();String i="r"+(j+1),a=x.getString("left"),b=x.getString("right"),op=x.getString("operator");if(!numeric.contains(a)||!numeric.contains(b))throw new IllegalArgumentException();labels.put(i,x.getString("label"));
   if(Arrays.asList("+","-","*","/").contains(op)){if(!x.getString("yes").isEmpty()||!x.getString("no").isEmpty())throw new IllegalArgumentException();nodes.put(new JSONObject().put("id",i).put("op","formula").put("expression",a+op+b));numeric.add(i);}
   else if(Arrays.asList("gte","lte","gt","lt","eq").contains(op)){String c="c"+(j+1);nodes.put(new JSONObject().put("id",c).put("op","compare").put("left",a).put("right",b).put("relation",op));nodes.put(new JSONObject().put("id",i).put("op","select").put("condition",c).put("yes",x.getString("yes")).put("no",x.getString("no")));}
   else throw new IllegalArgumentException();
  }
  for(int j=0;j<out.length();j++){String i=out.getString(j);if(!labels.containsKey(i))throw new IllegalArgumentException();outputs.put(new JSONObject().put("ref",i).put("label",labels.get(i)));}
  JSONObject g=new JSONObject().put("platform","offline_browser").put("network","none").put("title",f.getString("title")).put("nodes",nodes).put("outputs",outputs);preview(g);return g;
 }
 static String preview(JSONObject g)throws Exception{
  FlowProgram070.compile(g);JSONArray ns=g.getJSONArray("nodes"),os=g.getJSONArray("outputs");Map<String,String> labels=new HashMap<>();Set<String> in=new HashSet<>(),out=new HashSet<>(),numberIds=new HashSet<>();StringBuilder s=new StringBuilder(g.getString("title"));
  for(int j=0;j<ns.length();j++){JSONObject n=ns.getJSONObject(j);String id=n.getString("id"),label=n.optString("label",id);labels.put(id,label);if("number".equals(n.getString("op"))){numberIds.add(id);if(!in.add(label.toLowerCase(Locale.ROOT)))throw new IllegalArgumentException();}}
  for(int j=0;j<os.length();j++){JSONObject o=os.getJSONObject(j);String l=o.getString("label"),id=o.getString("ref");if(!out.add(l.toLowerCase(Locale.ROOT)))throw new IllegalArgumentException();if(!numberIds.contains(id))labels.put(id,l);}
  for(int j=0;j<ns.length();j++){JSONObject n=ns.getJSONObject(j);String id=n.getString("id"),name=labels.get(id),op=n.getString("op");s.append("\n").append(name).append(": ");
   if("number".equals(op))s.append(n.getString("min")).append(" – ").append(n.getString("max")).append(n.getBoolean("integer")?" (całkowite)":"");
   else if("formula".equals(op)){Matcher m=Pattern.compile("[a-z][a-z0-9_]*").matcher(n.getString("expression"));StringBuffer b=new StringBuffer();while(m.find())m.appendReplacement(b,Matcher.quoteReplacement(labels.get(m.group())));m.appendTail(b);s.append(b);}
   else if("compare".equals(op))s.append(labels.get(n.getString("left"))).append(" ").append(n.getString("relation")).append(" ").append(labels.get(n.getString("right")));
   else s.append("jeśli ").append(labels.get(n.getString("condition"))).append(", wtedy ").append(n.getString("yes")).append(", inaczej ").append(n.getString("no"));
  }
  s.append("\nWyniki: ");for(int j=0;j<os.length();j++){if(j>0)s.append(", ");s.append(os.getJSONObject(j).getString("label"));}return s.toString();
 }
}
