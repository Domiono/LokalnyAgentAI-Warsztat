package pl.localagent.ai;
import java.util.*;
/** Current research only, at most sixteen actual read callbacks; never fetches. */
final class ResearchPreviewTrace {
 static final int CAP=16;
 private final List<String> pages=new ArrayList<>(),urls=new ArrayList<>();
 private int selected=-1;private boolean paused=false;
 void reset(){pages.clear();urls.clear();selected=-1;paused=false;}
 void add(String page){add("",page);}
 void add(String url,String page){if(page==null||page.isEmpty())return;if(pages.size()==CAP){pages.remove(0);urls.remove(0);if(selected>0)selected--;}pages.add(page);urls.add(url==null?"":url);if(!paused||selected<0)selected=pages.size()-1;}
 String currentUrl(){return selected>=0&&selected<urls.size()?urls.get(selected):"";}
 void pause(){paused=true;}
 void resume(){paused=false;selected=pages.size()-1;}
 void previous(){if(selected>0){selected--;paused=true;}}
 void next(){if(selected+1<pages.size()){selected++;paused=true;}}
 String caption(boolean open,String status){
  if(open)return "Podgląd pracy · zwiń";
  if(paused)return "Podgląd pracy · podgląd wstrzymany";
  if(status==null||status.isEmpty())return "Podgląd pracy";
  return "Podgląd pracy · "+status.substring(0,Math.min(120,status.length()));
 }
 boolean paused(){return paused;}
 boolean hasPrevious(){return selected>0;}
 boolean hasNext(){return selected+1<pages.size();}
 int count(){return pages.size();}
 int index(){return selected;}
 String current(){return selected>=0&&selected<pages.size()?pages.get(selected):"";}
}
