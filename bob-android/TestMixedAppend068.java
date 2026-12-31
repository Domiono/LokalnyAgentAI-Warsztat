package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.*;
public final class TestMixedAppend068{
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static final class Row{final int type;Row(int type){this.type=type;}}
 static Object[] rows(int n){Object[] q=new Object[n];for(int i=0;i<n;i++)q[i]=new Row(0);return q;}
 static Object[] append(Object[] old,Row r){int n=Math.min(40,old.length+1),copy=n-1;Object[] out=new Object[n];System.arraycopy(old,old.length-copy,out,0,copy);out[copy]=r;return out;}
 static int plan(Object rendered,Object[] old,Object[] next){return ChatMixedAppend068.plan(rendered,old,old.length,next.length,Math.min(24,old.length),i->old[i],i->next[i],r->((Row)r).type==0,r->((Row)r).type<=1);}
 public static void main(String[] args)throws Exception{
  Object[] before=rows(24);before[13]=new Row(1);before[15]=new Row(1);
  Object[] next=append(before,new Row(0));check(plan(before,before,next)==1,"static result reuse");
  before[0]=new Row(1);check(plan(before,before,append(before,new Row(0)))==-1,"can't drop media callbacks");
  before[0]=new Row(0);before[23]=new Row(2);check(plan(before,before,append(before,new Row(0)))==-1,"contextual last row fallback");
  before[23]=new Row(0);check(plan(before,before,append(before,new Row(1)))==-1,"new media requires normal render");
  next=append(before,new Row(0));next[2]=new Row(0);check(plan(before,before,next)==-1,"identity mismatch held");
  check(plan(null,before,append(before,new Row(0)))==-1,"unrendered fallback");
  File root=new File(args[0]);root.mkdirs();byte[] raw=new byte[512*512*3];new Random(68).nextBytes(raw);
  byte[] png=MaterialEngine.png(512,raw,3);String name=ChatMedia.save(root,png);File f=new File(root,name);
  check(ChatMedia.matchesFile(f,ArtifactPhoto.MAX_PNG),"exact original");check(Arrays.equals(ChatMedia.readVerifiedPng068(f),png),"exact export bytes");
  java.nio.file.attribute.FileTime stamp=Files.getLastModifiedTime(f.toPath());byte[] tampered=png.clone();tampered[tampered.length-1]^=1;Files.write(f.toPath(),tampered);Files.setLastModifiedTime(f.toPath(),stamp);
  check(!ChatMedia.matchesFile(f,ArtifactPhoto.MAX_PNG),"same-size mtime mutation detected");
  try{ChatMedia.readVerifiedPng068(f);throw new AssertionError("tampered PNG exported");}catch(IOException expected){}
  check(Arrays.equals(tampered,Files.readAllBytes(f.toPath())),"no overwrite on hold");
  System.out.println("PASS exact reuse plan/identity, dynamic/drop fallback, actual synthetic PNG same-size same-mtime mutation fingerprint/export rejected.");
 }
}
