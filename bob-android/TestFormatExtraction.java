package pl.localagent.ai;
import java.util.*;
final class TestFormatExtraction {
 public static void main(String[] args)throws Exception{
  StringBuilder h=new StringBuilder("<html><body><main>");
  for(int i=0;i<350;i++)h.append("<p>Introductory detail number ").append(i).append(" about model loading and scene material properties.</p>");
  h.append("<p>Single <code>.glb</code> file contains model and image textures.</p><p>Separate <code>.gltf</code> and <code>.bin</code> files include referenced image textures.</p><p>Textures can be exported with a glTF model or separately.</p>");
  h.append("<p hidden>Single .glb file contains hidden forbidden textures.</p><script>Single .glb file contains fake textures.</script></main></body></html>");
  VisibleEvidence.Extraction e=VisibleEvidence.detailed(h.toString());
  if(e.rows.size()!=300||e.format.size()!=3||!e.format.get(0).contains("Single .glb file")||!e.format.get(1).contains(".gltf")||!e.format.get(2).contains("separately"))throw new AssertionError(e.format);
  System.out.println("PASS: actual offline JSoup extraction scans beyond general row cap, keeps inline format terms, rejects hidden and script content");
 }
}
