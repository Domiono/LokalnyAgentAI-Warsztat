package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.DeflaterOutputStream;
import java.nio.charset.StandardCharsets;
final class TestOfficialDocs {
 static byte[] inv(String rows)throws Exception {ByteArrayOutputStream o=new ByteArrayOutputStream();o.write(("# Sphinx inventory version 2\n# Project: example\n# Version: 1\n# The remainder of this file is compressed using zlib.\n").getBytes(StandardCharsets.UTF_8));try(DeflaterOutputStream z=new DeflaterOutputStream(o)){z.write(rows.getBytes(StandardCharsets.UTF_8));}return o.toByteArray();}
 public static void main(String[] args)throws Exception{
 byte[] raw=inv("class std:doc -1 classes/class_gltf.html GLTF Class\ntutorial std:doc -1 tutorials/model_export.html Model export glTF\nbad std:doc -1 https://example.net/escape.html glTF\nprivate std:doc -1 ../private.html glTF\nsame std:label -1 tutorials/model_export.html#glb Export GLB\n");
 List<OfficialDocs.Row> rows=OfficialDocs.parse("https://docs.example.org/en/",raw);
 if(rows.size()!=3)throw new AssertionError(rows.size());
 if(!OfficialDocs.select(rows,"Blender Godot 4.8 GLB glTF texture").get(0).url.endsWith("/tutorials/model_export.html"))throw new AssertionError();
 if(!OfficialDocs.roots("Blender Godot 4.8 GLB glTF texture").get(1).url.equals("https://docs.godotengine.org/en/4.8/"))throw new AssertionError();
 boolean rejected=false;try{OfficialDocs.parse("https://docs.example.org/en/","bad".getBytes());}catch(IOException e){rejected=true;}if(!rejected)throw new AssertionError();
 System.out.println("PASS: Java scoped inventory parser and version-aware URL rank");
 }
}
