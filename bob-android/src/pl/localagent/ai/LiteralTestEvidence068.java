package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
/** Narrow standard Python literal asserts; never execute/import tested code. */
final class LiteralTestEvidence068{
 static final String NAME=FunctionProbe059.NAME;
 static void need(boolean b)throws IOException{if(!b)throw new IOException("Niepotwierdzone jawne próby.");}
 static List<Object> literals(String args)throws Exception{
  List<Object> out=new ArrayList<>();int at=0;
  Pattern token=Pattern.compile("\\s*(?:\"[^\"\\\\\\r\\n]*\"|'[^'\\\\\\r\\n]*'|True|False|-?(?:0|[1-9][0-9]{0,7})(?:\\.[0-9]{1,6})?)\\s*");
  Matcher m=token.matcher(args);
  while(at<args.length()){
   m.region(at,args.length());need(m.lookingAt());String t=m.group().trim();Object v;
   if(t.startsWith("\"")||t.startsWith("'"))v=TypedFunctionCases067.bounded(t.substring(1,t.length()-1));
   else if(t.equals("True")||t.equals("False"))v=t.equals("True");
   else if(t.contains("."))v=Double.parseDouble(t);
   else v=Integer.parseInt(t);
   out.add(v);at=m.end();if(at==args.length())break;need(args.charAt(at++)==',');
  }
  need(!out.isEmpty()&&out.size()<=3);return out;
 }
 static List<List<Object>> extract(String path,String source,String testPath,String test)throws Exception{
  if(!path.endsWith(".py")||!testPath.endsWith(".py")||!DiagnosisProtocol.testFile(testPath)||!FunctionProbe059.safe(path))return null;
  String module=path.substring(0,path.length()-3).replace('/','.');
  Matcher f=Pattern.compile("(?m)^def\\s+("+NAME+")\\(").matcher(source);if(!f.find())return null;String name=f.group(1);if(f.find())return null;
  Pattern imported=Pattern.compile("from "+Pattern.quote(module)+" import "+Pattern.quote(name)+"(?: as ("+NAME+"))?\\s*(?:#.*)?");
  String alias=null;String[] lines=test.split("\\r?\\n");
  for(String row:lines){Matcher m=imported.matcher(row);if(m.matches()){need(alias==null);alias=m.group(1)==null?name:m.group(1);}}
  if(alias==null)return null;
  Pattern assertion=Pattern.compile("[ \\t]+assert[ \\t]+"+Pattern.quote(alias)+"\\((.*)\\)\\s*==\\s*(.+)");
  Pattern otherRef=Pattern.compile("\\b"+Pattern.quote(alias)+"\\b");boolean inTest=false;List<List<Object>> result=new ArrayList<>();
  for(String row:lines){
   String t=row.trim();if(t.isEmpty()||t.startsWith("#")||imported.matcher(row).matches())continue;
   if(row.matches("def test_[A-Za-z0-9_]+\\(\\):[ \\t]*")){inTest=true;continue;}
   Matcher a=assertion.matcher(row);
   if(inTest&&a.matches()){
    List<Object> vals=literals(a.group(1)),expected=literals(a.group(2));need(expected.size()==1);vals.add(expected.get(0));result.add(vals);need(result.size()<=100);continue;
   }
   // Explicitly unsupported syntax involving bound callable must be held.
   if(otherRef.matcher(row).find())throw new IOException("Niepotwierdzone jawne próby.");
   // Conservative canonical file: don't infer behavior through control flow.
   if(!row.matches("(?:import|from) [A-Za-z0-9_., ]+"))throw new IOException("Niepotwierdzone jawne próby.");
   inTest=false;
  }
  need(!result.isEmpty());return result;
 }
 static String typedCsv(List<String> params,List<List<Object>> rows)throws Exception{
  StringBuilder out=new StringBuilder(String.join(";",params)).append(";expected\n");
  for(List<Object> row:rows){List<String> cells=new ArrayList<>();for(Object v:row){
   String s;if(v instanceof String)s="tekst:"+TypedFunctionCases067.bounded((String)v);else if(v instanceof Boolean)s="bool:"+v;else if(v instanceof Integer)s="int:"+v;else throw new IOException("type");
   if(s.contains(";")||s.contains("\""))s="\""+s.replace("\"","\"\"")+"\"";cells.add(s);
  }out.append(String.join(";",cells)).append("\n");}return out.toString();
 }
}
