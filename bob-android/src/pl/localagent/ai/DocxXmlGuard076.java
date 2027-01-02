package pl.localagent.ai;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.*;
import java.util.Locale;

/** Pure lexical guard, before any XML parsing. No DTD/custom entity or I/O. */
final class DocxXmlGuard076 {
 static final int XML_BYTES=1024*1024;
 static void need(boolean b)throws IOException{if(!b)throw new IOException("DOCX outside safe text profile");}
 static boolean xmlChar(int c){return c==9||c==10||c==13||(c>=0x20&&c<=0xd7ff)||(c>=0xe000&&c<=0xfffd)||(c>=0x10000&&c<=0x10ffff);}
 static String entity(String name)throws IOException{
  need(name!=null&&name.length()<=16);
  switch(name){
   case "amp":return "&";case "lt":return "<";case "gt":return ">";case "apos":return "'";case "quot":return "\"";
   default:
    boolean hex=name.startsWith("#x");need(hex||name.startsWith("#"));
    String digits=name.substring(hex?2:1);need(!digits.isEmpty()&&digits.matches(hex?"[0-9A-Fa-f]+":"[0-9]+"));
    long code=0;int radix=hex?16:10;
    for(int k=0;k<digits.length();k++){code=code*radix+Character.digit(digits.charAt(k),radix);need(code<=0x10ffff);}
    need(xmlChar((int)code));return new String(Character.toChars((int)code));
  }
 }
 static String checked(byte[] raw)throws Exception{
  need(raw!=null&&raw.length>0&&raw.length<=XML_BYTES);
  String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString();
  if(s.startsWith("\ufeff"))s=s.substring(1);
  need(!s.isEmpty());String upper=s.toUpperCase(Locale.ROOT);
  // Preserve earlier conservative policy even inside comments/CDATA.
  need(!upper.contains("<!DOCTYPE")&&!upper.contains("<!ENTITY"));
  for(int i=0;i<s.length();){int c=s.codePointAt(i);need(xmlChar(c));i+=Character.charCount(c);}
  for(int i=0;i<s.length();){
   String end=null;int prefix=0;
   if(s.startsWith("<!--",i)){end="-->";prefix=4;}
   else if(s.startsWith("<![CDATA[",i)){end="]]>";prefix=9;}
   else if(s.startsWith("<?",i)){end="?>";prefix=2;}
   if(end!=null){int j=s.indexOf(end,i+prefix);need(j>=0);i=j+end.length();continue;}
   need(!s.startsWith("<!",i)); // no other declaration type accepted
   if(s.charAt(i)=='&'){int j=s.indexOf(';',i+1);need(j>i+1&&j-i<=17);entity(s.substring(i+1,j));i=j+1;continue;}
   i++;
  }
  return s;
 }
}
