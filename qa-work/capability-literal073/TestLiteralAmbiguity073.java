package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
public final class TestLiteralAmbiguity073{
 public static void main(String[] args){
  if(CapabilityLiteral073.transposed("dcox",new HashSet<>(Arrays.asList("docx","cdox")))!=null)throw new AssertionError("ambiguous");
  if(CapabilityLiteral073.transposed("docm",new HashSet<>(Arrays.asList("docm","docx")))!=null)throw new AssertionError("known unsupported");
  Pattern[] p={Pattern.compile("read docx")};
  if(!"read docx".equals(CapabilityLiteral073.resolve("read doxc",p,Collections.singleton("docx"),Collections.singleton("docx"))))throw new AssertionError("unique");
  if(!"read report.doxc".equals(CapabilityLiteral073.resolve("read report.doxc",p,Collections.singleton("docx"),Collections.singleton("docx"))))throw new AssertionError("path");
  if(!"read doxc and doxc".equals(CapabilityLiteral073.resolve("read doxc and doxc",p,Collections.singleton("docx"),Collections.singleton("docx"))))throw new AssertionError("mixed");
  System.out.println("PASS reusable resolver unique swap, ambiguous, known unsupported, path, mixed");
 }
}
