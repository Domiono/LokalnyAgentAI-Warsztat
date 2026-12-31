package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class LocalChain066{
 static final String NAME=BranchGuard066.NAME;
 static final Pattern PY_ASSIGN=Pattern.compile("([ \\t]+)("+NAME+")[ \\t]*=[ \\t]*(.+)"),GD_ASSIGN=Pattern.compile("([ \\t]+)var[ \\t]+("+NAME+")(?:[ \\t]*:[ \\t]*(int|float)[ \\t]*=|[ \\t]*:=|[ \\t]*=)[ \\t]*(.+)"),RETURN=Pattern.compile("([ \\t]+)return[ \\t]+(.+)");
 static class Chain{final List<String[]> locals;final String ret;Chain(List<String[]> l,String r){locals=l;ret=r;}}
 static Chain parse(List<String> rows,boolean gd){
  if(rows.size()<3||rows.size()>5)return null;
  Matcher ret=RETURN.matcher(rows.get(rows.size()-1));if(!ret.matches()||!ret.group(1).matches(" +|\\t+"))return null;
  List<String[]> locals=new ArrayList<>();
  for(int i=1;i<rows.size()-1;i++){Matcher m=(gd?GD_ASSIGN:PY_ASSIGN).matcher(rows.get(i));if(!m.matches()||!m.group(1).equals(ret.group(1)))return null;locals.add(new String[]{m.group(2),gd?m.group(3):null,m.group(gd?4:3)});}
  return new Chain(locals,ret.group(2));
 }
 interface Mutate{List<String> run(String expression)throws Exception;}
 static class Candidate{final int line;final String text;Candidate(int l,String t){line=l;text=t;}}
 static List<Candidate> candidates(String source,boolean gd,Mutate mutate)throws Exception{
  String[] rows=source.split("(?<=\\n)",-1);List<Candidate> out=new ArrayList<>();
  for(int i=0;i<rows.length;i++){
   String line=rows[i],body=line.replaceFirst("[\\r\\n]+$","");Matcher m=(gd?GD_ASSIGN:PY_ASSIGN).matcher(body);int ix=gd?4:3;
   if(!m.matches()){m=RETURN.matcher(body);ix=2;if(!m.matches())continue;}
   List<String> variants;try{variants=mutate.run(m.group(ix));}catch(Exception e){continue;}
   for(String v:variants){rows[i]=line.substring(0,m.start(ix))+v+line.substring(m.end(ix));out.add(new Candidate(i,String.join("",rows)));if(out.size()>64)throw new IllegalArgumentException("limit wariantów");}
   rows[i]=line;
  }
  return out;
 }
}
