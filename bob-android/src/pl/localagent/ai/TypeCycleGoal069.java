package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Exact bounded two-module type-only import cycle, no project execution. */
final class TypeCycleGoal069 {
 static final String HOLD="Nie potwierdziłem jednego cyklu importów Python z zależnością używaną wyłącznie w adnotacji typu. Niczego nie zmieniłem.",STALE="Moduły, graf importów lub zakres projektu zmienił się podczas kontroli cyklu. Ponów diagnozę.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,47}",EXPR="(?:"+ID+"(?:\\."+ID+")?|[-]?(?:0|[1-9][0-9]{0,7})|'[A-Za-z0-9 _-]{0,60}'|\"[A-Za-z0-9 _-]{0,60}\")";
 static final Pattern IMP=Pattern.compile("from ("+ID+") import ("+ID+")(?: as ("+ID+"))?"),DEF=Pattern.compile("def ("+ID+")\\(([^()]*)\\)(?: -> ("+ID+"))?:"),PARAM=Pattern.compile("("+ID+")(?:[ ]*:[ ]*("+ID+"))?"),CLASS=Pattern.compile("class ("+ID+"):"),RET=Pattern.compile("    return ("+EXPR+")(?:(\\()("+EXPR+"(?:, "+EXPR+")*)?\\))?"),RISK=Pattern.compile("\\b(?:get_type_hints|__annotations__|__import__|import_module|eval|exec|globals|locals|inspect|dataclass|pydantic|TYPE_CHECKING)\\b");
 static boolean request(String q){
  if(q==null||q.length()>300||CwdPathGoal069.allowed(q)==null||PythonCycles063.request(q)!=null)return false;
  String t=NaturalChat.fold(q);
  return CwdPathGoal069.has(t,"python|program\\w*|aplikacj\\w*|skrypt\\w*|modul\\w*")&&CwdPathGoal069.has(t,"import\\w*|modul\\w*")&&CwdPathGoal069.has(t,"cykl\\w*|zapetla\\w*|wzajemn\\w*|circular|petl\\w*")&&!CwdPathGoal069.has(t,"a potem|nastepnie|rownoczesnie|oraz");
 }
 static boolean ok(String x){return MutableDefaultGoal069.nameOk(x)&&!Arrays.asList("TYPE_CHECKING","__future__","__annotations__","int","str","float","bool").contains(x);}
 static final Set<String> TYPES=new HashSet<>(Arrays.asList("int","str","float","bool","None"));
 static class Fact{String module,symbol,alias;int line,ann,runtime;Map<String,String> definitions=new HashMap<>();}
 static Fact parse(String body){
  if(body.length()>12000||!body.matches("(?s)[\\x00-\\x7F]*")||body.indexOf(0)>=0||body.replace("\r\n","").contains("\r")||body.contains("-----BEGIN ")||RISK.matcher(body).find())return null;
  String[] lines=body.split("(?<=\\n)",-1);List<Integer> rows=new ArrayList<>();
  for(int i=0;i<lines.length;i++)if(!lines[i].trim().isEmpty()&&!lines[i].trim().startsWith("#"))rows.add(i);
  if(rows.size()<3)return null;Matcher imp=IMP.matcher(CwdPathGoal069.strip(lines[rows.get(0)]));if(!imp.matches())return null;
  Fact f=new Fact();f.module=imp.group(1);f.symbol=imp.group(2);f.alias=imp.group(3)==null?f.symbol:imp.group(3);f.line=rows.get(0);
  if(!ok(f.module)||!ok(f.symbol)||!ok(f.alias)||PythonStartup062.STD.contains(f.module))return null;
  for(int i=1;i<rows.size();i+=2){
   if(i+1>=rows.size())return null;String head=CwdPathGoal069.strip(lines[rows.get(i)]),tail=CwdPathGoal069.strip(lines[rows.get(i+1)]);Matcher d=DEF.matcher(head),c=CLASS.matcher(head);String name,kind;
   if(d.matches()){
    name=d.group(1);kind="def";Set<String> params=new HashSet<>();List<String> types=new ArrayList<>();
    if(!d.group(2).isEmpty())for(String token:d.group(2).split(",",-1)){
     Matcher param=PARAM.matcher(token.trim());if(!param.matches()||!ok(param.group(1))||param.group(1).equals(f.alias)||!params.add(param.group(1)))return null;
     String type=param.group(2);if(type!=null&&(!type.equals(f.alias)&&!TYPES.contains(type)||type.equals("None")))return null;
     types.add(type);
    }
    types.add(d.group(3));for(String type:types)if(type!=null){if(type.equals(f.alias))f.ann++;else if(!TYPES.contains(type))return null;}
    Matcher ret=RET.matcher(tail);if(!ret.matches())return null;
    String noStrings=tail.replaceAll("'[^']*'|\"[^\"]*\"","");
    Matcher names=Pattern.compile(ID).matcher(noStrings);while(names.find())if(names.group().equals(f.alias)){if(names.start()>0&&noStrings.charAt(names.start()-1)=='.')return null;f.runtime++;}
   }else if(c.matches()){
    name=c.group(1);kind="class";if(!tail.equals("    pass"))return null;
   }else return null;
   if(!ok(name)||name.equals(f.alias)||f.definitions.put(name,kind)!=null)return null;
  }
  return f.definitions.isEmpty()||f.definitions.size()>12?null:f;
 }
 static String replacement(String body,Fact f){String[] lines=body.split("(?<=\\n)",-1);String old=lines[f.line],nl=old.endsWith("\r\n")?"\r\n":"\n";lines[f.line]="from typing import TYPE_CHECKING"+nl+"if TYPE_CHECKING:"+nl+"    "+old;int count=0;Pattern pattern=Pattern.compile("(:[ ]*| -> )"+Pattern.quote(f.alias)+"(?=[,) :])");for(int i=0;i<lines.length;i++)if(DEF.matcher(CwdPathGoal069.strip(lines[i])).matches()){Matcher m=pattern.matcher(lines[i]);while(m.find())count++;lines[i]=m.replaceAll("$1\""+f.alias+"\"");}return count==f.ann?String.join("",lines):null;}
 static boolean flat(String p){return !p.contains("/")||p.startsWith("src/")&&!p.substring(4).contains("/");}
 static class Result{String path,dest,next,answer,marker;Result(String p,String q,String n,Fact f,Fact g){path=p;dest=q;next=n;answer="Potwierdziłem lokalny cykl importów "+p+":"+(f.line+1)+" → "+q+":"+(g.line+1)+" → "+p+". Import "+f.symbol+" w pierwszym pliku występuje wyłącznie w adnotacji typu ("+f.ann+" użyć), drugi import jest używany przy wykonaniu i pozostaje. Przeniosę pierwszy pod TYPE_CHECKING i zapiszę tylko tę adnotację jako odsyłacz tekstowy; pozostałe adnotacje pozostają bez zmian. W tym grafie usuwa to jedną krawędź cyklu; nie testowałem dynamicznego odczytu typów ani uruchomienia projektu.";}}
 static Result select(Map<String,String> sources,Set<String> paths){
  for(String p:paths)if(p.equals("typing.py")||p.endsWith("/typing.py")||p.equals("typing/__init__.py")||p.endsWith("/typing/__init__.py")||p.equals("__future__.py")||p.endsWith("/__future__.py"))return null;
  Map<String,Fact> facts=new TreeMap<>();for(Map.Entry<String,String> e:sources.entrySet()){if(RISK.matcher(e.getValue()).find())return null;facts.put(e.getKey(),parse(e.getValue()));}
  Result result=null;
  for(Map.Entry<String,Fact> e:facts.entrySet()){
   String p=e.getKey();Fact f=e.getValue();if(f==null||f.ann<1||f.runtime!=0)continue;
   String[] dest=ProjectImportAudit065.resolve(paths,p,f.module);if(!dest[0].equals("found")||p.equals(dest[1]))continue;String q=dest[1];Fact g=facts.get(q);
   if(g==null||g.runtime<1||g.ann!=0||!"class".equals(g.definitions.get(f.symbol))||!"def".equals(f.definitions.get(g.symbol)))continue;
   String[] back=ProjectImportAudit065.resolve(paths,q,g.module);if(!back[0].equals("found")||!p.equals(back[1])||!flat(p)||!flat(q)||p.startsWith("src/")!=q.startsWith("src/"))continue;
   if(result!=null)return null;String next=replacement(sources.get(p),f);if(next==null)return null;result=new Result(p,q,next,f,g);
  }return result;
 }
}
