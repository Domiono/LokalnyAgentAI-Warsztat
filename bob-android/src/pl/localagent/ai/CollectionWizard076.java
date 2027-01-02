package pl.localagent.ai;
import java.util.*;
/** Pure in-memory page/structural policy. Does not read, save, execute or confer authority. */
final class CollectionWizard076 {
 enum Kind {
  TITLE("Nazwa programu"),FIELD("Pole wpisu"),COMPUTED("Pole wyliczane"),PARAM("Parametr filtra"),OP("Krok rejestru"),OUT("Wynik rejestru");
  final String label; Kind(String label){this.label=label;}
 }
 static final class Page {
  final Kind kind;final int number;
  Page(Kind kind,int n){this.kind=kind;this.number=n;}
  String heading(){return kind==Kind.TITLE?kind.label:kind.label+" "+number;}
 }
 private final List<Page> pages=new ArrayList<>();private int current=0;private boolean finished=false,cancelled=false;
 CollectionWizard076(){pages.add(new Page(Kind.TITLE,1));}
 Page current(){return pages.get(current);}int size(){return pages.size();}int position(){return current+1;}
 int count(Kind kind){int n=0;for(Page p:pages)if(p.kind==kind)n++;return n;}
 boolean active(){return !finished&&!cancelled;}
 void first(){if(active())current=0;}boolean canPrevious(){return active()&&current>0;}boolean canNext(){return active()&&current+1<pages.size();}
 void previous(){if(canPrevious())current--;}void next(){if(canNext())current++;}
 List<Kind> addable(){
  List<Kind> r=new ArrayList<>();if(!active())return r;int f=count(Kind.FIELD),c=count(Kind.COMPUTED),p=count(Kind.PARAM),o=count(Kind.OP),out=count(Kind.OUT);
  if(o==0&&out==0&&c==0&&f<8)r.add(Kind.FIELD);
  if(f>0&&o==0&&out==0&&c<4&&f+c<8)r.add(Kind.COMPUTED);
  if(o==0&&out==0&&p<6)r.add(Kind.PARAM);
  if(f>0&&out==0&&o<12)r.add(Kind.OP);
  if(f>0&&out<6)r.add(Kind.OUT);return r;
 }
 Page add(Kind k){if(!addable().contains(k))throw new IllegalStateException("page not allowed");Page p=new Page(k,count(k)+1);int at=pages.size();for(int i=1;i<pages.size();i++)if(pages.get(i).kind.ordinal()>k.ordinal()){at=i;break;}pages.add(at,p);current=at;return p;}
 boolean editable(Page p){if(!active()||!pages.contains(p))return false;
  switch(p.kind){
   case FIELD:return count(Kind.COMPUTED)==0&&count(Kind.OP)==0&&count(Kind.OUT)==0;
   case COMPUTED:return count(Kind.COMPUTED)==p.number&&count(Kind.OP)==0&&count(Kind.OUT)==0;
   case PARAM:return count(Kind.OP)==0&&count(Kind.OUT)==0;
   default:return true;
  }
 }
 boolean removable(){Page p=current();return editable(p)&&p.kind!=Kind.TITLE&&p.number==count(p.kind)&&(p.kind!=Kind.FIELD||count(Kind.FIELD)>1)&&(p.kind!=Kind.OP||count(Kind.OUT)==0);}
 void remove(){if(!removable())throw new IllegalStateException("page removal not allowed");pages.remove(current);current=Math.min(current,pages.size()-1);}
 boolean reviewable(){return active()&&count(Kind.OUT)>0&&current==pages.size()-1;}
 void finish(){if(!reviewable())throw new IllegalStateException("review not ready");finished=true;}
 void cancel(){if(active())cancelled=true;}
}
