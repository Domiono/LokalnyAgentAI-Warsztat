package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.*;
final class AssetGroupRepair063{
 static final String BAD="Nie przygotowałem grupy. Potrzebuję jednego brakującego zasobu o unikalnej nazwie i jawnych preload/load w 2–3 dostępnych skryptach (do 4 KB zmian). Nie zgaduję przy kilku możliwościach.";
 interface Source{String read(String path)throws Exception;}
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:napraw|popraw)\\s+(?:odwołania|odwolania)\\s+do\\s+(?:brakującego\\s+|brakujacego\\s+)?zasobu\\s+(?:res://)?([A-Za-z0-9_./-]{1,200})\\s+we\\s+wszystkich\\s+skryptach[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static class Result{final List<GroupChanges.Change> changes=new ArrayList<>();String old,next;int count;}
 static Result scan(String old,List<String> files,Source source,ScriptAssets052.Exists exists,AssetRepair061.Find find)throws Exception{
  if(!AssetRepair061.validRel(old)||!exists.file("project.godot"))throw new IOException(BAD);
  String next=find.unique(AssetRepair061.filename(old));if(next==null||!AssetRepair061.validRel(next))throw new IOException(BAD);AssetRepair061.validateTarget(old,next,exists,find);
  Result r=new Result();r.old=old;r.next=next;String needle="res://"+old;long bytes=0;
  for(String path:files){
   if(!path.toLowerCase(Locale.ROOT).endsWith(".gd"))continue;
   String original=source.read(path);bytes+=original.getBytes(StandardCharsets.UTF_8).length;if(bytes>2*1024*1024)throw new IOException(BAD);
   if(!original.contains(needle))continue;
   if(original.contains("\"\"\"")||original.contains("'''")||original.contains("\\\n")||original.contains("\\\r\n"))throw new IOException(BAD);
   String[] rows=original.split("(?<=\\n)|(?<=\\r)(?!\\n)",-1);
   for(int i=0;i<rows.length;i++){
    String row=rows[i];if(!row.contains(needle)||row.trim().startsWith("#"))continue;
    Matcher m=ScriptAssets052.CALL.matcher(row.replaceFirst("[\\r\\n]+$",""));
    if(!m.matches()||!m.group(2).equals(needle)||!ProjectReadPolicy.scrub(row).equals(row))throw new IOException(BAD);
    rows[i]=row.substring(0,m.start(2))+"res://"+next+row.substring(m.end(2));r.count++;
   }
   String candidate=String.join("",rows);if(!candidate.equals(original)){
    if(GdscriptGuard049.issue(candidate)!=null)throw new IOException(BAD);
    GroupChanges.Change c=new GroupChanges.Change(path,original,candidate);c.assetFrom063=old;c.assetTo063=next;r.changes.add(c);
   }
  }
  GroupChanges.validate(r.changes);return r;
 }
 static void verify(List<GroupChanges.Change> batch,Result fresh)throws Exception{
  if(batch.size()!=fresh.changes.size())throw new IOException(AssetRepair061.STALE);
  for(GroupChanges.Change a:batch){GroupChanges.Change b=null;for(GroupChanges.Change c:fresh.changes)if(c.path.equals(a.path))b=c;
   if(b==null||!Objects.equals(a.assetFrom063,b.assetFrom063)||!Objects.equals(a.assetTo063,b.assetTo063)||!Arrays.equals(a.original,b.original)||!Arrays.equals(a.replacement,b.replacement))throw new IOException(AssetRepair061.STALE);}
 }
}
