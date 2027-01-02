package pl.bob.ecjcoreqa;
import java.util.*;import java.util.concurrent.*;import com.android.tools.r8.*;import com.android.tools.r8.origin.Origin;
public final class CoreDex {
 public static byte[] convert(SortedMap<String,byte[]> classes)throws Exception{
  if(classes.size()!=2)throw new IllegalStateException("class scope");Set<String> expected=new HashSet<>();for(String n:classes.keySet())expected.add("L"+n.substring(0,n.length()-6)+";");
  byte[][] result={null};boolean[] finished={false};D8Command.Builder b=D8Command.builder().setMinApiLevel(35).setMode(CompilationMode.DEBUG).setProgramConsumer(new DexIndexedConsumer(){public void accept(int index,ByteDataView data,Set<String> descriptors,DiagnosticsHandler d){if(index!=0||result[0]!=null||data.getLength()>65536||!expected.equals(descriptors))throw new IllegalStateException("dex exact scope");result[0]=data.copyByteData();}public void finished(DiagnosticsHandler d){finished[0]=true;}});
  for(byte[] c:classes.values())b.addClassProgramData(c,Origin.unknown());ExecutorService pool=Executors.newFixedThreadPool(2);try{D8.run(b.build(),pool);}finally{pool.shutdownNow();}
  if(!finished[0]||result[0]==null||result[0].length<112||result[0][0]!='d'||result[0][1]!='e'||result[0][2]!='x'||result[0][3]!=10)throw new IllegalStateException("dex format");return result[0];
 }
}
