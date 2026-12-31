package pl.localagent.ai;
import java.util.Arrays;
/** Real runtime parity and class initialization; synthetic requests only. */
public final class TestCreativeChoiceInit066 {
 static void accept(String q,String a,String b,String subject){
  CreativeChoice066.Pair p=CreativeChoice066.parse(q);
  if(p==null||!Arrays.equals(p.kinds,new String[]{a,b})||!subject.equals(p.subject))throw new AssertionError("Unexpected shared subject parse: "+q);
 }
 static void hold(String q){if(CreativeChoice066.parse(q)!=null)throw new AssertionError("Unsafe/independent choice: "+q);}
 public static void main(String[] args)throws Exception{
  // Force the initializer even when the first user message is unrelated.
  Class.forName("pl.localagent.ai.CreativeChoice066",true,TestCreativeChoiceInit066.class.getClassLoader());
  if(CreativeChoice066.request("hej",null)!=null)throw new AssertionError("Ordinary message intercepted");
  accept("Chciałbym obraz albo model 3D krzesła lokalnie","image","model3d","krzesła lokalnie");
  accept("Chcialbym obraz albo model 3D krzesla lokalnie","image","model3d","krzesla lokalnie");
  accept("Zrób ładną fotografię albo prosty model 3D ławki","image","model3d","ławki");
  accept("Zrob ladna fotografie albo prosty model 3D lawki","image","model3d","lawki");
  accept("Zrób brązową teksturę lub szczegółowy obraz betonu","material","image","betonu");
  accept("Zrob brazowa teksture lub szczegolowy obraz betonu","material","image","betonu");
  accept("Zrób ładne zdjęcie albo prosty model 3D ławki","image","model3d","ławki");
  hold("Zrób obraz domu i model 3D auta");
  hold("Zrób zdjęcie albo model 3D krzesła i obraz domu");
  hold("Zrób zdjęcie albo model 3D krzesła przez GitHub");
  hold("Zrób zdjęcie albo model 3D pliku Case.glb");
  hold("Zrób zdjęcie albo model 3D krzesła i usuń plik");
  hold("Zrób zdjęcie domu i model 3D albo teksturę auta");
  hold("Zrób zdjęcie albo model 3D krzesła i teksturę drzewa");
  System.out.println("PASS CreativeChoice066 initialization, 7 accept + 7 held Unicode/ASCII variants, ordinary chat not intercepted");
 }
}
