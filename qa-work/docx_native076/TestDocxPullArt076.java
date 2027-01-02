package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
import org.xmlpull.v1.XmlPullParser;
import org.json.JSONObject;

/** Future actual ART proof on independently locked cases, no model or SAF claim. */
public class TestDocxPullArt076 {
 static void need(boolean b,String id){if(!b)throw new AssertionError(id);}
 static byte[] unhex(String s){need(s.length()%2==0,"hex");byte[] b=new byte[s.length()/2];for(int i=0;i<b.length;i++){int x=Character.digit(s.charAt(i*2),16),y=Character.digit(s.charAt(i*2+1),16);need(x>=0&&y>=0,"hex");b[i]=(byte)(x*16+y);}return b;}
 static boolean guard(byte[] b){try{DocxXmlGuard076.checked(b);return true;}catch(Exception e){return false;}}
 static LocalDocx076.Element exactXml(byte[] b){try{return LocalDocx076.xml(b);}catch(Exception e){return null;}}
 static void text(String id,LocalDocx076.Element e){
  switch(id){
   case "C01":need(e.getTextContent().equals("Zażółć & "+new String(Character.toChars(0x1f600))+" A"),id);break;
   case "C02":need(e.getAttribute("k").equals("a \" b ' c < >")&&e.getTextContent().equals("x"),id);break;
   case "C03":need(e.getTextContent().equals("literal & no entitytext"),id);break;
   case "C04":need(e.ns.equals("urn:qa")&&e.name.equals("r")&&e.getAttributeNS("urn:qa","x").equals("A"),id);break;
   case "C05":need(e.getTextContent().equals("\t\n&lt;"),id);break;
   case "H30":need(e.getTextContent().equals("text <!DOCTYPE r> is literal"),id);break;
   default:throw new AssertionError("unexpected valid case");
  }
 }
 static void fixture(Path root,String file,String sha,int bytes,String receipt,boolean valid)throws Exception{
  byte[] raw=Files.readAllBytes(root.resolve(file));need(raw.length==bytes&&Portable070.digestBytes(raw).equals(sha),"fixture_sha");
  JSONObject result=null;try{result=LocalDocx076.parse(raw);}catch(Exception e){if(valid){System.out.println("ART_PULL "+file+" HELD_"+(e instanceof java.io.IOException?"IO_OR_PROFILE":e instanceof org.xmlpull.v1.XmlPullParserException?"PULL":"OTHER"));throw new AssertionError("positive fixture refused");}need(e instanceof java.io.IOException,"hostile profile rejection");}
  if(valid)need(result!=null&&receipt.equals(Portable070.digest(Portable070.parse(result.toString())))&&sha.equals(result.getString("source_sha")),"canonical receipt");
  else need(result==null,"external relationship accepted");
  System.out.println("ART_PULL "+file+" "+(valid?"EXACT_RECEIPT":"HELD_PROFILE"));Arrays.fill(raw,(byte)0);
 }
 public static void main(String[] args)throws Exception{
  need(args.length==1&&args[0].equals("/data/local/tmp/bob-docx-pull076-owned"),"owned scratch");Path root=Paths.get(args[0]);
  XmlPullParser x=LocalDocx076.xmlParser();
  need(x.getFeature(XmlPullParser.FEATURE_PROCESS_NAMESPACES)&&!x.getFeature(XmlPullParser.FEATURE_PROCESS_DOCDECL)&&!x.getFeature(LocalDocx076.RELAXED)&&!x.getFeature(XmlPullParser.FEATURE_VALIDATION),"observed parser modes");
  System.out.println("PASS ART native pull namespace on; docdecl/relaxed/validation off");
  int positive=0,negative=0;
  for(String row:Files.readAllLines(root.resolve("locked-xml.tsv"))){
   String[] t=row.split("\t",-1);need(t.length==4,"case format");byte[] b=unhex(t[3]);boolean g=Boolean.parseBoolean(t[1]),v=Boolean.parseBoolean(t[2]);need(guard(b)==g,t[0]+" lexical");LocalDocx076.Element parsed=exactXml(b);need((parsed!=null)==v,t[0]+" parser");if(v){text(t[0],parsed);positive++;}else negative++;
  }
  need(positive==6&&negative==29,"case counts");System.out.println("PASS ART native XML 6 exact semantic texts/attributes and 29 hostile/malformed hold");
  fixture(root,"fixture-a.docx","87048484f69eae97ee534de63939dd24aaab5c0e876a31bd05989480562cd849",235214,"e24221b83e3247cf47a6b864895a7fb2428ad25b83aa9189ce52b5e948dd316d",true);
  fixture(root,"fixture-b.docx","b783fb167c50f0632a7292ab5f37f5884614905a6a30f1304fd417fabc76ab3e",36716,"2324d02de59b4e80abc256a8f4ecd1004257c131201ed01944159d1c0b633353",true);
  fixture(root,"fixture-external.docx","6d13e6cfc25f4c50b0568e27bcc78d8225794b8000a4f445b55f5a8b9c51ea2e",36683,"",false);
  fixture(root,"relation-internal.docx","919bcbd01645ee992fc919d20b95ebd248438780f40cb63c78c4077937e34d5e",1611,"07ad564e3d43f7c27f9a19d7c76f7834ec9f961bafc15af38199ed64b7c9f221",true);
  fixture(root,"relation-external.docx","4fb691d0311ffcd1be62b72ccbf2edde0579aa6e557b8c623bd24ea9ae9b9b78",1658,"",false);
  System.out.println("PASS ART exact 3 positive canonical DOCX receipts and 2 external relationship holds; no SAF claim");
 }
}
