"""QA-only seed long synthetic chat and prove actual Activity uses projected context."""
import os,sys,shutil
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]
src=root/"bob-android/src/pl/localagent/ai"
p=src/"MainActivity.java";s=p.read_text()
shutil.copy2(root/"bob-android/TestChatContextSnapshot068.java",src/"TestChatContextSnapshot068.java")
a='        renderChat();refreshChatActions();\n'
b='''        if(new File(getFilesDir(),"qa-context068").isFile()&&!new File(getFilesDir(),"qa-context068-seeded").isFile()){
            try{
                chatHistory=TestChatContextSnapshot068.fixture();
                byte[] color=new byte[256*256*3];Arrays.fill(color,(byte)80);
                byte[] png=MaterialEngine.png(256,color,3);
                ByteArrayOutputStream bytes=new ByteArrayOutputStream();
                try(java.util.zip.ZipOutputStream z=new java.util.zip.ZipOutputStream(bytes)){z.putNextEntry(new java.util.zip.ZipEntry("basecolor.png"));z.write(png);z.closeEntry();}
                for(int i=0;i<chatHistory.length();i++){JSONObject row=chatHistory.getJSONObject(i);if(row.has("image")){
                    row.put("image",ChatMedia.save(chatMediaDir(),png));row.put("archive",ChatMedia.saveLocalArchive(chatMediaDir(),bytes.toByteArray()));
                }}
                if(!prefs.edit().putString("chat_history",chatHistory.toString()).commit())throw new IOException("QA seed journal");
                new File(getFilesDir(),"qa-context068-seeded").createNewFile();
            }catch(Exception e){throw new RuntimeException(e);}
        }
'''+a
assert s.count(a)==1;s=s.replace(a,b)
a='        try{context=ChatContextSnapshot068.take(chatHistory);}catch(Exception e){status.setText(e.getMessage());return;}'
b='''        try{context=ChatContextSnapshot068.take(chatHistory);
            if(new File(getFilesDir(),"qa-context068").isFile()){
                String legacy=TestChatContextSnapshot068.payload(new JSONArray(chatHistory.toString()));
                String projected=TestChatContextSnapshot068.payload(context);
                if(!legacy.equals(projected)||context.toString().contains("excerpts"))throw new IOException("QA payload projection differs");
                android.util.Log.i("BobContextQA","full="+chatHistory.toString().getBytes(StandardCharsets.UTF_8).length+" projected="+context.toString().getBytes(StandardCharsets.UTF_8).length+" same=true");
            }
        }catch(Exception e){status.setText(e.getMessage());return;}'''
assert s.count(a)==1;s=s.replace(a,b)
p.write_text(s)
