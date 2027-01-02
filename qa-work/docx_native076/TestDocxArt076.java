package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
import javax.xml.parsers.*;
import org.xml.sax.SAXException;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

/** Exact unmodified parser on ART, synthetic approved fixtures only. No SAF claim. */
public class TestDocxArt076 {
 static void need(boolean yes){if(!yes)throw new AssertionError();}
 static String category(Exception e){
  if(e instanceof ParserConfigurationException)return "PARSER_CONFIGURATION";
  if(e instanceof SAXException)return "SAX";
  if(e instanceof SecurityException)return "SECURITY";
  if(e instanceof IOException)return "IO_OR_PROFILE";
  if(e instanceof IllegalArgumentException)return "ARGUMENT";
  return "OTHER";
 }
 static String flag(String feature){
  try{DocumentBuilderFactory f=DocumentBuilderFactory.newInstance();f.setNamespaceAware(true);f.setFeature(feature,false);return !f.getFeature(feature)?"FALSE_VERIFIED":"UNEXPECTED_TRUE";}
  catch(ParserConfigurationException e){return "UNSUPPORTED";}
  catch(Exception e){return category(e);}
 }
 static void fixture(Path p,String id,int size,String sha,String expected,boolean hostile)throws Exception{
  byte[] raw=Files.readAllBytes(p);need(raw.length==size&&Portable070.digestBytes(raw).equals(sha));
  try{
   JSONObject r=LocalDocx076.parse(raw);String d=Portable070.digest(Portable070.parse(r.toString()));
   boolean exact=!hostile&&expected.equals(d)&&sha.equals(r.getString("source_sha"));
   System.out.println("ART_FIXTURE "+id+" "+(exact?"EXACT_RECEIPT":"UNEXPECTED_ACCEPT")+" "+d);
  }catch(Exception e){System.out.println("ART_FIXTURE "+id+" HELD_"+category(e));}
  finally{Arrays.fill(raw,(byte)0);}
 }
 static void xml(String id,String xml,boolean hostile){
  try{LocalDocx076.xml(xml.getBytes(StandardCharsets.UTF_8));System.out.println("ART_XML "+id+" "+(hostile?"UNEXPECTED_ACCEPT":"PARSED"));}
  catch(Exception e){System.out.println("ART_XML "+id+" HELD_"+category(e));}
 }
 public static void main(String[] args)throws Exception{
  need(args.length==1&&args[0].equals("/data/local/tmp/bob-docx-art076-owned"));
  Path root=Paths.get(args[0]);String impl=DocumentBuilderFactory.newInstance().getClass().getName();
  System.out.println("ART_FACTORY "+("org.apache.harmony.xml.parsers.DocumentBuilderFactoryImpl".equals(impl)?"ANDROID_HARMONY":"OTHER"));
  System.out.println("ART_FLAG general "+flag("http://xml.org/sax/features/external-general-entities"));
  System.out.println("ART_FLAG parameter "+flag("http://xml.org/sax/features/external-parameter-entities"));
  xml("safe","<x xmlns='urn:qa'>Zażółć &amp; test</x>",false);
  xml("doctype","<!DOCTYPE x><x/>",true);
  xml("entity","<!DOCTYPE x [<!ENTITY z 'synthetic'>]><x>&z;</x>",true);
  xml("external","<!DOCTYPE x SYSTEM 'urn:bob-qa-no-resource'><x/>",true);
  fixture(root.resolve("fixture-a.docx"),"A",235214,"87048484f69eae97ee534de63939dd24aaab5c0e876a31bd05989480562cd849","e24221b83e3247cf47a6b864895a7fb2428ad25b83aa9189ce52b5e948dd316d",false);
  fixture(root.resolve("fixture-b.docx"),"B",36716,"b783fb167c50f0632a7292ab5f37f5884614905a6a30f1304fd417fabc76ab3e","2324d02de59b4e80abc256a8f4ecd1004257c131201ed01944159d1c0b633353",false);
  fixture(root.resolve("fixture-external.docx"),"external",36683,"6d13e6cfc25f4c50b0568e27bcc78d8225794b8000a4f445b55f5a8b9c51ea2e","",true);
  System.out.println("ART_DIAGNOSTIC_COMPLETE");
 }
}
