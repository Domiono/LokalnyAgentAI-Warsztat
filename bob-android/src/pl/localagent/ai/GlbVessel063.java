package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
final class GlbVessel063{
 static final String BAD="Nie utworzyłem naczynia. Podaj profil wysokość/promień w cm od zera i grubość ścianki 0,5–20 cm, mniejszą od promieni oraz wysokości.",LEAD="utworz naczynie obrotowe:";
 static class Request{double[][] profile;double wall;Request(double[][] p,double w){profile=p;wall=w;}}
 static Request request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!t.startsWith(LEAD))return null;
  Matcher m=Pattern.compile("(.{5,300} cm) scianka ([0-9]{1,2}(?:[.,][0-9]{1,2})?) cm").matcher(t.substring(LEAD.length()).trim());
  if(!m.matches())return new Request(new double[0][],0);
  return new Request(GlbLathe063.request(GlbLathe063.LEAD+" "+m.group(1)),Double.parseDouble(m.group(2).replace(',','.'))/100);
 }
 static GlbFit062.Result build(File cache,Request req)throws Exception{return GlbLathe063.build(cache,req.profile,req.wall);}
}
