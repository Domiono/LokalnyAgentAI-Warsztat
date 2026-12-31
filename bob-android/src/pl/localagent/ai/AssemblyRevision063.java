package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
import org.json.*;
final class AssemblyRevision063{
 static final String BAD="Nie zmieniłem położenia. Najpierw połącz dwa modele GLB w tej rozmowie; użyj aktualnego projektu i niezmienionych oryginałów.";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:przesuń|przesun|ustaw)\\s+drug[ąa]\\s+cz[ęe][śs][ćc]\\s+(na|o)\\s+(-?[0-9]{1,5})/(-?[0-9]{1,5})/(-?[0-9]{1,5})\\s*cm[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4)}:null;}
 static JSONObject anchor(String project,String[] paths,byte[] a,byte[] b,double[] shift)throws Exception{
  JSONArray cm=new JSONArray();for(double v:shift)cm.put(Math.round(v*100));
  return new JSONObject().put("kind","project_read").put("scope","assembly_revision063").put("project",project).put("paths",new JSONArray().put(paths[0]).put(paths[1])).put("hashes",new JSONArray().put(ArtifactPhoto.sha(a)).put(ArtifactPhoto.sha(b))).put("cm",cm);
 }
 static String[] paths(JSONObject a,String project)throws Exception{
  if(a==null||!"project_read".equals(a.optString("kind"))||!"assembly_revision063".equals(a.optString("scope"))||!project.equals(a.optString("project")))throw new IOException(BAD);
  JSONArray p=a.getJSONArray("paths"),h=a.getJSONArray("hashes"),cm=a.getJSONArray("cm");
  if(p.length()!=2||h.length()!=2||cm.length()!=3)throw new IOException(BAD);
  for(int i=0;i<2;i++)if(!(p.get(i) instanceof String)||!p.getString(i).matches("[A-Za-z0-9_./-]{1,140}\\.glb")||!h.getString(i).matches("[a-f0-9]{64}"))throw new IOException(BAD);
  for(int i=0;i<3;i++)if(!(cm.get(i) instanceof Integer||cm.get(i) instanceof Long)||Math.abs(cm.getLong(i))>10000)throw new IOException(BAD);
  return new String[]{p.getString(0),p.getString(1)};
 }
 static double[] shift(JSONObject prior,String[] cmd,byte[] a,byte[] b)throws Exception{
  JSONArray h=prior.getJSONArray("hashes");if(!ArtifactPhoto.sha(a).equals(h.getString(0))||!ArtifactPhoto.sha(b).equals(h.getString(1)))throw new IOException(BAD);
  JSONArray cm=prior.getJSONArray("cm");double[] shift=new double[3];
  for(int i=0;i<3;i++){long v=Integer.parseInt(cmd[i+1])+("o".equalsIgnoreCase(cmd[0])?cm.getLong(i):0);if(Math.abs(v)>10000)throw new IOException(BAD);shift[i]=v/100.;}
  return shift;
 }
}
