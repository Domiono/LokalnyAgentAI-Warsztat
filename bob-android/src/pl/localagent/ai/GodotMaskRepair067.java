package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GodotMaskRepair067{
 static final String STALE="Scena lub zakres projektu zmienił się podczas kontroli masek kolizji. Ponów diagnozę.",BAD="Nie potwierdziłem jednej bezpiecznej zmiany maski. Wymagam dwóch jawnych ciał, aktywnych kształtów i pojedynczego bitu warstwy podłoża. Bez zmian.",BUSY=TraceNameRepair066.BUSY,N=GodotMasks059.NAME;
 static String[] request(String s){
  Matcher m=Pattern.compile("(?iu)(?:napraw\\s+kolizj[ęe]\\s+("+N+")\\s+(?:z|i)\\s+("+N+")|("+N+")\\s+przenika\\s+przez\\s+("+N+"))\\s+w\\s+scenie\\s+([A-Za-z0-9_./-]{1,160}\\.tscn)(?:\\s*[-–—,]?\\s*(?:napraw|popraw))?[.!?]?").matcher(s.trim());
  return m.matches()?new String[]{m.group(1)!=null?m.group(1):m.group(3),m.group(2)!=null?m.group(2):m.group(4),m.group(5)}:null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Prop{int i;String val;Prop(int i,String v){this.i=i;val=v;}}
 static class Node{String type,name,parent;Map<String,Prop> props=new HashMap<>();Node(Map<String,String>d){type=d.get("type");name=d.get("name");parent=d.get("parent");}}
 static Map<String,String> attrs(String s)throws Exception{Map<String,String> d=new HashMap<>();Matcher m=Pattern.compile("([A-Za-z_][A-Za-z0-9_]*)=\"([^\"\\\\\\r\\n]*)\"").matcher(s);while(m.find())need(d.put(m.group(1),m.group(2))==null);return d;}
 static Prop prop(Node n,String k)throws Exception{Prop p=n.props.get(k);need(p!=null&&p.val.matches("[0-9]{1,10}")&&Long.parseLong(p.val)<=0xffffffffL);return p;}
 static Node body(Map<String,Node> nodes,String name)throws Exception{Node out=null;for(Node n:nodes.values())if(name.equals(n.name)){need(out==null&&".".equals(n.parent));out=n;}need(out!=null);return out;}
 static class Edit{String next;long old,target,layer;int line;Edit(String n,long o,long t,long l,int i){next=n;old=o;target=t;layer=l;line=i;}}
 static Edit inspect(String source,String a,String b)throws Exception{
  need(!a.equals(b)&&!GodotNodes057.report("",source).contains("Scena zawiera nieobsługiwane"));
  String[] rows=source.split("(?<=\\n)",-1);Map<String,Node> nodes=new LinkedHashMap<>();Map<String,String> resources=new HashMap<>();Node current=null;
  for(int i=1;i<rows.length;i++){
   String s=rows[i].trim();if(s.isEmpty()||s.startsWith(";"))continue;
   if(s.startsWith("[")){
    current=null;
    if(s.startsWith("[sub_resource ")){Map<String,String>d=attrs(s);need(d.keySet().equals(new HashSet<>(Arrays.asList("type","id")))&&resources.put(d.get("id"),d.get("type"))==null);}
    else if(s.startsWith("[node ")){Map<String,String>d=attrs(s);Node n=new Node(d);String path=n.parent==null?".":n.parent.equals(".")?n.name:n.parent+"/"+n.name;need(nodes.put(path,n)==null);current=n;}
    else throw new IOException(BAD);
   }else if(current!=null){Matcher m=Pattern.compile("([A-Za-z_][A-Za-z0-9_/]*)\\s*=\\s*(.+)").matcher(s);need(m.matches()&&!m.group(1).equals("script")&&current.props.put(m.group(1),new Prop(i,m.group(2)))==null);}
  }
  Node x=body(nodes,a),y=body(nodes,b);need(x.type.length()>2);String dim=x.type.substring(x.type.length()-2);
  need(Arrays.asList("2D","3D").contains(dim)&&x.type.equals("CharacterBody"+dim)&&y.type.equals("StaticBody"+dim)&&nodes.get(".").type.equals("Node"+dim));
  for(Node n:nodes.values())need(n==x||n==y||Arrays.asList("Node"+dim,"MeshInstance3D","Sprite2D","CollisionShape"+dim).contains(n.type));
  long la=Long.parseLong(prop(x,"collision_layer").val),layer=Long.parseLong(prop(y,"collision_layer").val);prop(y,"collision_mask");Prop pm=prop(x,"collision_mask");long mask=Long.parseLong(pm.val);need(layer>0&&(layer&(layer-1))==0&&(mask&layer)==0&&la>0);
  for(String name:new String[]{a,b}){Node child=null;for(Node n:nodes.values())if(name.equals(n.parent)&&n.type.equals("CollisionShape"+dim)){need(child==null);child=n;}need(child!=null);
   Prop off=child.props.get("disabled"),shape=child.props.get("shape");need((off==null||off.val.equals("false"))&&shape!=null);Matcher m=Pattern.compile("SubResource\\(\"([A-Za-z0-9_.-]+)\"\\)").matcher(shape.val);need(m.matches()&&resources.getOrDefault(m.group(1),"").endsWith("Shape"+dim));
  }
  need(GodotMasks059.report(source,a,b).contains("brak wspólnych bitów")&&GodotCollisions059.report(source).contains("niepotwierdzone 0"));
  long target=mask|layer;Matcher m=Pattern.compile("(\\s*collision_mask\\s*=\\s*)([0-9]+)([ \\t]*\\r?\\n?)").matcher(rows[pm.i]);need(m.matches()&&Long.parseLong(m.group(2))==mask);rows[pm.i]=m.group(1)+target+m.group(3);return new Edit(String.join("",rows),mask,target,layer,pm.i+1);
 }
 static class Result{String answer,path,source,next,marker;Result(String a,String p,String s,String n,String m){answer=a;path=p;source=s;next=n;marker=m;}}
 static Result scan(String task,String source,String project,String inventory)throws Exception{
  String[] q=request(task);need(q!=null);Edit r=inspect(source,q[0],q[1]);String marker=ExampleMemory059.digest(project+"\n"+inventory+"\n"+q[2]+"\n"+source+"\n"+r.next);
  return new Result("Potwierdziłem brak bitu warstwy "+r.layer+" w masce kolizji "+q[0]+" względem "+q[1]+". W "+q[2]+":"+r.line+" proponuję maskę "+r.old+" → "+r.target+", zachowując istniejące bity. Oba ciała mają jawne aktywne kształty. To kontrola statyczna, nie test fizyki gry. Zatwierdź zapis.",q[2],source,r.next,marker);
 }
}
