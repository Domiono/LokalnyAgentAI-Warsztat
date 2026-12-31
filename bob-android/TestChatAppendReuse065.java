package pl.localagent.ai;
import java.util.*;
public final class TestChatAppendReuse065{
    static final class Row{boolean plain;Row(boolean b){plain=b;}}
    static Object[] rows(int n){Object[] q=new Object[n];for(int i=0;i<n;i++)q[i]=new Row(true);return q;}
    static Object[] append(Object[] old,boolean plain){
        int n=Math.min(40,old.length+1),copy=n-1;
        Object[] next=new Object[n];System.arraycopy(old,old.length-copy,next,0,copy);next[copy]=new Row(plain);return next;
    }
    static int check(Object rendered,Object[] old,Object[] next,int views){
        return ChatAppendReuse065.plan(rendered,old,old.length,next.length,views,i->old[i],i->next[i],r->r instanceof Row&&((Row)r).plain);
    }
    static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
    public static void main(String[] args){
        for(int n=1;n<=40;n++){
            Object[] old=rows(n),next=append(old,true);
            int expected=n>=24?1:0;
            need(check(old,old,next,Math.min(24,n))==expected,"plain "+n);
            need(check(null,old,next,Math.min(24,n))==-1,"unrendered");
            need(check(old,old,append(old,false),Math.min(24,n))==-1,"new complex");
            next[next.length-2]=new Row(true);
            need(check(old,old,next,Math.min(24,n))==-1,"overlap changed");
        }
        Object[] old=rows(40),next=append(old,true);
        ((Row)old[17]).plain=false;
        need(check(old,old,next,24)==-1,"complex existing");
        need(check(old,old,next,23)==-1,"bad views");
        Object[] no=rows(0);
        need(check(no,no,append(no,true),1)==-1,"welcome placeholder");
        System.out.println("PASS: append reuse for all 1..40 row histories, caps, complex and identity mismatch safely fall back; at full 24 rows reuse 23 of 24");
    }
}
