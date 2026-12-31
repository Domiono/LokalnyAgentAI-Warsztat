package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.util.*;import org.json.*;
import pl.bob.docxviewer.DocxReader;
public class DocumentFlowProbe{
 public static void main(String[] args)throws Exception{
  // Test driver only, no project/CLI API in generated application.
  JSONObject g=new JSONObject(new String(Files.readAllBytes(Paths.get(args[0])),StandardCharsets.UTF_8));Map<String,File> f=new HashMap<>();
  for(int i=1;i<args.length;i+=2)f.put(args[i],new File(args[i+1]));
  try{
   DocumentFlow.Spec spec=DocumentFlow.compile(g);List<DocumentFlow.Result> out=DocumentFlow.run(spec,n->{File file=f.get(n.getString("id"));if(file==null)throw new IOException();if("docx".equals(n.getString("format")))return DocxReader.extract(file);try(InputStream in=new FileInputStream(file)){return DocumentFlow.decode(in);}});
   JSONArray a=new JSONArray();for(DocumentFlow.Result r:out)a.put(new JSONObject().put("label",r.label).put("preview",r.preview).put("format",r.format).put("export",r.output==null?JSONObject.NULL:Base64.getEncoder().encodeToString(r.output)));
   // The test transport is UTF-8 bytes, not the host console code page.
   System.out.write((a.toString()+"\n").getBytes(StandardCharsets.UTF_8));System.out.flush();
  }catch(Exception e){System.out.println("HOLD");System.exit(2);}
 }
}
