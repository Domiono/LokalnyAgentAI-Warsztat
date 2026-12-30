package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
final class AssetRepair061{
 static final String BAD="Nie przygotowałem poprawki. Potrzebuję jednego brakującego zasobu w prostym preload/load i jednej dostępnej ścieżki z tą samą nazwą pliku. Nie zgaduję przy kilku możliwościach.";
 static final String STALE="Ścieżki zasobu zmieniły się po przygotowaniu poprawki. Ponów diagnozę.";
 static final Pattern PATH=Pattern.compile("(?iu)(?:napraw|popraw)\\s+(?:brakujący|brakujacy)\\s+(?:zasób|zasob)\\s+w\\s+(?:skrypcie|pliku)\\s+([A-Za-z0-9_/-][A-Za-z0-9_./-]{0,155}\\.gd)[?!]?");
 static final Pattern ASSET=Pattern.compile("(?i)[A-Za-z0-9_-][A-Za-z0-9_./-]{0,213}\\.(?:png|jpg|jpeg|webp|glb|gltf|wav|ogg|tscn|tres)");
 interface Find{String unique(String name)throws Exception;}
 static String request(String text){if(text==null||text.length()>240)return null;Matcher m=PATH.matcher(text.trim());return m.matches()?m.group(1):null;}
 static boolean validRel(String p){
  if(p==null||!ASSET.matcher(p).matches())return false;
  String[] parts=p.split("/",-1);if(parts.length>8)return false;
  for(String part:parts){String lower=part.toLowerCase(Locale.ROOT);if(part.isEmpty()||part.startsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(lower)||lower.matches(".*(?:secret|credential|password|token|private_key).*"))return false;}
  return true;
 }
 static String filename(String p){return p.substring(p.lastIndexOf('/')+1);}
 static void validateTarget(String old,String next,ScriptAssets052.Exists exists,Find find)throws Exception{
  try{if(exists.file(old)||!exists.file(next)||!next.equals(find.unique(filename(old))))throw new IOException(STALE);}
  catch(Exception unavailable){throw new IOException(STALE);}
 }
 static final class Result{
  final String source,candidate,old,next;final int line;
  Result(String s,String c,String o,String n,int l){source=s;candidate=c;old=o;next=n;line=l;}
 }
 static Result repair(String source,ScriptAssets052.Exists exists,Find find)throws Exception{
  if(source.contains("\"\"\"")||source.contains("'''")||source.contains("\\\n")||source.contains("\\\r\n"))throw new IOException(BAD);
  String[] rows=source.split("(?<=\\n)|(?<=\\r)(?!\\n)",-1);if(rows.length>3000)throw new IOException(BAD);
  int line=-1;String old=null;int start=-1,end=-1;
  for(int i=0;i<rows.length;i++){
   String row=rows[i].replaceFirst("[\\r\\n]+$","");if(!ProjectReadPolicy.scrub(row).equals(row))throw new IOException(BAD);
   Matcher m=ScriptAssets052.CALL.matcher(row);if(!m.matches()||!m.group(2).startsWith("res://"))continue;
   String rel=m.group(2).substring(6);if(!validRel(rel))continue;
   // An invalid or inaccessible path must never be treated as missing.
   boolean present;try{present=exists.file(rel);}catch(Exception unavailable){continue;}
   if(!present){if(line!=-1)throw new IOException(BAD);old=rel;line=i;start=m.start(2);end=m.end(2);}
  }
  if(line<0)throw new IOException(BAD);String next=find.unique(filename(old));if(next==null||!validRel(next)||!filename(next).equals(filename(old)))throw new IOException(BAD);
  validateTarget(old,next,exists,find);
  rows[line]=rows[line].substring(0,start)+"res://"+next+rows[line].substring(end);String candidate=String.join("",rows);
  if(GdscriptGuard049.issue(candidate)!=null)throw new IOException(BAD);
  return new Result(source,candidate,old,next,line+1);
 }
}
