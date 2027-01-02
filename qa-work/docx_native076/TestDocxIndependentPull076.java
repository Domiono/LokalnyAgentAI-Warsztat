package pl.localagent.ai;
import java.io.StringReader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import org.xmlpull.v1.XmlPullParser;

/** Independent frozen 40 XML inputs + distinct compatibility observation.
 * No product change, no tuning, native strict profile not full XML parity. */
public class TestDocxIndependentPull076 {
 static void need(boolean b,String id){if(!b)throw new AssertionError(id);}
 static String cp(int n){return new String(Character.toChars(n));}
 static boolean lexical(byte[] b){try{DocxXmlGuard076.checked(b);return true;}catch(Exception e){return false;}}
 static LocalDocx076.Element exact(byte[] b){try{return LocalDocx076.xml(b);}catch(Exception e){return null;}}
 static void semantic(String id,LocalDocx076.Element e){
  switch(id){
   case "A01":need(e.getAttribute("a").equals("x"+cp(0x1f680)+"&  y")&&e.getTextContent().equals("A\rB"+cp(0x1f642)+"<"),id);break;
   case "A02":need(e.ns.equals("urn:x")&&e.getAttributeNS("urn:x","v").equals("A")&&e.getTextContent().equals("żółć"),id);break;
   case "A03":need(e.getTextContent().equals("p&not_an_entity;qz"),id);break;
   case "A04":need(e.getAttribute("a").equals("&lt;")&&e.getTextContent().equals("&#65;"),id);break;
   case "A05":need(e.getAttributeNS("urn:a","x").equals("1")&&e.getAttributeNS("urn:b","x").equals("2"),id);break;
   case "A06":need(e.getTextContent().equals("literal <!ENTITY text"),id);break;
   case "A07":need(e.getTextContent().equals("\nA\nB\nC"),id);break;
   case "A08":need(e.getAttribute("a").equals("\t\n\r")&&e.getTextContent().equals(cp(0xd7ff)+cp(0xe000)+cp(0x10ffff)),id);break;
   case "A09":need(e.getTextContent().equals("encoded UTF-8 bytes"),id);break;
   default:throw new AssertionError("independent semantic id");
  }
 }
 static int[] measureNamespaces(byte[] raw)throws Exception{
  XmlPullParser p=LocalDocx076.xmlParser();p.setInput(new StringReader(DocxXmlGuard076.checked(raw)));
  need(p.getFeature(XmlPullParser.FEATURE_PROCESS_NAMESPACES)&&!p.getFeature(XmlPullParser.FEATURE_PROCESS_DOCDECL)&&!p.getFeature(LocalDocx076.RELAXED)&&!p.getFeature(XmlPullParser.FEATURE_VALIDATION),"R04 modes");
  int event=p.nextToken();need(event==XmlPullParser.START_TAG&&p.getDepth()==1,"R04 root start");
  int reported=p.getAttributeCount(),ordinary=0;need(reported>=0,"R04 reported attributes");
  for(int i=0;i<reported;i++)if(!"http://www.w3.org/2000/xmlns/".equals(p.getAttributeNamespace(i))&&!"xmlns".equals(p.getAttributeName(i)))ordinary++;
  return new int[]{p.getNamespaceCount(1)-p.getNamespaceCount(0),reported,ordinary};
 }
 public static void main(String[] args)throws Exception{
  need(args.length==1&&args[0].equals("/data/local/tmp/bob-docx-pull076-owned"),"independent owned scratch");Path root=Paths.get(args[0]);
  int cases=0,semantic=0,held=0,diagnostic=0;
  for(String row:Files.readAllLines(root.resolve("independent-xml.tsv"))){
   String[] t=row.split("\t",-1);need(t.length==4,"independent format");String id=t[0];byte[] b=TestDocxPullArt076.unhex(t[3]);
   boolean guard=Boolean.parseBoolean(t[1]),referenceStrict=Boolean.parseBoolean(t[2]);
   need(lexical(b)==guard,id+" lexical");LocalDocx076.Element parsed=exact(b);boolean accepted=parsed!=null;
   if(id.equals("A09")){need(guard&&referenceStrict,id);if(accepted)semantic(id,parsed);System.out.println("ART_INDEPENDENT A09 "+(accepted?"ACCEPTED_EXACT_TEXT":"HELD_COMPATIBILITY"));diagnostic++;}
   else if(id.equals("R04")){
    need(guard&&referenceStrict,id);int[] counts=measureNamespaces(b);need(counts[0]==513&&counts[1]>=0&&counts[1]<=513&&counts[2]==0,"R04 counts");
    // Current explicit cap applies to ordinary attributes returned by the parser, not xmlns declarations.
    if(counts[1]>512)need(!accepted,"R04 attribute cap");
    System.out.println("ART_INDEPENDENT R04 namespaces="+counts[0]+" reported_attrs="+counts[1]+" ordinary_attrs="+counts[2]+" "+(accepted?"ACCEPTED":"HELD"));diagnostic++;
   }else if(id.matches("A0[1-8]")){need(guard&&referenceStrict&&accepted,id+" parser");semantic(id,parsed);semantic++;}
   else if(id.matches("B(?:0[1-9]|1[0-9]|2[0-7])|R0[1-3]")){need(!accepted,id+" parser");held++;}
   else throw new AssertionError("independent case id");
   cases++;
  }
  need(cases==40&&semantic==8&&held==30&&diagnostic==2,"independent counts");
  System.out.println("PASS ART independent XML 8 exact semantics, 30 profile/strict/bounds holds, 2 empirical compatibility/resource observations");
  int rows=0,op02=0;
  for(String row:Files.readAllLines(root.resolve("independent-opc-xml.tsv"))){
   String[] t=row.split("\t",-1);need(t.length==2,"independent OPC format");rows++;
   if(!t[0].equals("OP02"))continue;op02++;byte[] b=TestDocxPullArt076.unhex(t[1]);need(!lexical(b)&&exact(b)==null,"OP02 numeric compatibility hold");
  }
  need(rows==5&&op02==1,"independent OPC count");
  System.out.println("PASS ART independent OP02 valid long leading-zero numeric reference conservatively held; narrower compatibility");
 }
}
