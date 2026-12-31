"""QA-only seed synthetic valid ZIP in app-private storage; actual SAF export."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
needle='''        renderChat();refreshChatActions();'''
insert='''        if(new File(getFilesDir(),"qa-lazyarchive066").isFile()&&!new File(getFilesDir(),"qa-lazyarchive-seeded066").isFile()){
            try{
                File dir=chatMediaDir();if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("Synthetic directory");
                File temp=File.createTempFile("qa-archive",".tmp",dir);
                try(java.util.zip.ZipOutputStream zip=new java.util.zip.ZipOutputStream(new FileOutputStream(temp))){
                    zip.setLevel(0);zip.putNextEntry(new java.util.zip.ZipEntry("synthetic_payload.bin"));
                    byte[] data=new byte[8192];Random rng=new Random(66);long left=7L*1024*1024;
                    while(left>0){rng.nextBytes(data);int n=(int)Math.min(left,data.length);zip.write(data,0,n);left-=n;}zip.closeEntry();
                }
                MessageDigest digest=MessageDigest.getInstance("SHA-256");byte[] data=new byte[8192];
                try(InputStream in=new FileInputStream(temp)){int n;while((n=in.read(data))!=-1)digest.update(data,0,n);}
                String name=hex(digest.digest())+".zip";File target=new File(dir,name);
                java.nio.file.Files.move(temp.toPath(),target.toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                chatHistory=new JSONArray();chatHistory=ChatProtocol.append(chatHistory,"user","QA archive");
                chatHistory=ChatProtocol.append(chatHistory,"assistant","QA syntetyczne archiwum");
                chatHistory.getJSONObject(chatHistory.length()-1).put("archive",name);
                if(!prefs.edit().putString("chat_history",chatHistory.toString()).commit())throw new IOException("Synthetic history write");
                new File(getFilesDir(),"qa-lazyarchive-seeded066").createNewFile();
            }catch(Exception e){throw new RuntimeException(e);}
        }
'''
assert s.count(needle)==1 and "qa-lazyarchive-seeded066" not in s;s=s.replace(needle,insert+needle)
old='''intent.putExtra(Intent.EXTRA_TITLE,"LokalnyAgentAI-model3D.zip");'''
new='''intent.putExtra(Intent.EXTRA_TITLE,new File(getFilesDir(),"qa-lazyarchive066").isFile()?"BobQA066-lazy-export.zip":"LokalnyAgentAI-model3D.zip");'''
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s,encoding="utf-8")
