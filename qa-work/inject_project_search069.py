"""QA only: underlying exact previous search vs current, actual provider cursor counts."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]
p=root/"bob-android/src/pl/localagent/ai/MainActivity.java";s=p.read_text()
old='    private JSONObject qaOldProjectSearch069(String query,String directory,boolean withLocations)throws Exception{\n        if(query.length()<2||query.length()>120||query.contains("\\n"))throw new IOException("Wpisz fragment nazwy lub kodu (2–120 znaków).");\n        String q=query.toLowerCase(Locale.ROOT);FileListing listing=fileListing(directory);JSONArray list=listing.paths,matches=new JSONArray();long bytes=0;int scanned=0,skipped=0;\n        boolean limited=listing.limited;\n        for(int i=0;i<list.length();i++){\n            String path=list.getString(i);\n            try{\n                byte[] raw=rawFile(path);if(bytes+raw.length>2*1024*1024){limited=true;break;}\n                bytes+=raw.length;String body=strictText(raw);if(body.contains("-----BEGIN ")&&body.contains("PRIVATE KEY-----")){skipped++;continue;}String[] lines=body.split(withLocations?"\\\\r\\\\n|\\\\r|\\\\n":"\\\\r?\\\\n",-1);scanned++;String revision=withLocations?ArtifactPhoto.sha(raw):null;\n                boolean found=false;\n                for(int j=0;j<lines.length;j++)if(lines[j].toLowerCase(Locale.ROOT).contains(q)){\n                    String redacted=ProjectReadPolicy.scrub(lines[j]);if(withLocations&&!redacted.equals(lines[j]))continue;JSONObject hit=new JSONObject().put("path",path).put("line",j+1).put("text",redacted.substring(0,Math.min(200,redacted.length())));if(withLocations)hit.put("sha",revision);matches.put(hit);found=true;\n                    if(matches.length()>=30)break;\n                }\n                if(!found&&path.toLowerCase(Locale.ROOT).contains(q))matches.put(new JSONObject().put("path",path).put("text","pasująca nazwa pliku"));\n                if(matches.length()>=30){limited=true;break;}\n            }catch(Exception e){skipped++;}\n        }\n        return new JSONObject().put("matches",matches).put("scanned",scanned).put("skipped",skipped).put("truncated",limited);\n    }\n'
signature="    private JSONObject searchProject(String query,String directory,boolean withLocations)throws Exception{"
assert s.count(signature)==1
wrapper="""    private boolean qaSearchMeasuring069;private int qaSearchQueries069;
    private JSONObject searchProject(String query,String directory,boolean withLocations)throws Exception{
        if(!new File(getFilesDir(),"qa-search069").isFile())return qaFastProjectSearch069(query,directory,withLocations);
        boolean old=new File(getFilesDir(),"qa-search-old069").isFile();
        qaSearchMeasuring069=true;qaSearchQueries069=0;long started=System.nanoTime();long allocation=Long.parseLong(android.os.Debug.getRuntimeStat("art.gc.bytes-allocated"));
        try{
            JSONObject result=old?qaOldProjectSearch069(query,directory,withLocations):qaFastProjectSearch069(query,directory,withLocations);
            long elapsed=System.nanoTime()-started,allocated=Long.parseLong(android.os.Debug.getRuntimeStat("art.gc.bytes-allocated"))-allocation;
            android.util.Log.i("BobProjectSearchQA","mode="+(old?"old":"new")+" locations="+withLocations+" queries="+qaSearchQueries069+" ns="+elapsed+" alloc="+allocated+" sha="+ArtifactPhoto.sha(result.toString().getBytes(StandardCharsets.UTF_8)));
            return result;
        }finally{qaSearchMeasuring069=false;}
    }
"""
s=s.replace(signature,wrapper+old+signature.replace("searchProject(","qaFastProjectSearch069("),1)
# Count actual query invocations only in child() and the canonical walk().
for start,end in (("    private Uri child(","    private Uri resolve("),("    private void walk(Uri parent,String prefix,int depth,FileListing f,String exactHealthName)","    private void importAuditMemory068()")):
 a=s.index(start);b=s.index(end,a);part=s[a:b];point="try(Cursor c=getContentResolver().query(children,"
 assert part.count(point)==1;part=part.replace(point,"if(qaSearchMeasuring069)qaSearchQueries069++;"+point);s=s[:a]+part+s[b:]
point="        searchGuard069(folder,true);FileListing live=fileListing(directory,true);"
assert s.count(point)==1
s=s.replace(point,"""        File mutation=new File(getFilesDir(),"qa-search-mutate069");
        if(qaSearchMeasuring069&&mutation.isFile()){
            android.util.Log.i("BobProjectSearchQA","await actual fixture rename");
            long deadline=android.os.SystemClock.elapsedRealtime()+20000L;
            while(mutation.isFile()&&android.os.SystemClock.elapsedRealtime()<deadline)Thread.sleep(100);
            if(mutation.isFile())throw new IOException("QA mutation timed out");
        }
"""+point)
p.write_text(s)
