package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class TextExtract065{
 static final String BAD="Nie znalazłem jednoznacznych zdań do wyciągu. Zachowuję pełny tekst bez zmian.";
 static final Set<String> STOP=new HashSet<>(Arrays.asList("jest sa byl byla byly bedzie oraz albo lub czyli ale aby zeby sie ten tego tych taki taka tak jak jaka jakie przez przy dla nad pod bez mozna mamy mozemy tylko czy ktory ktora ktore gdzie kiedy bardzo jeszcze tego potem".split(" ")));
 static final Set<String> ABBR=new HashSet<>(Arrays.asList("dr prof mgr inz nr np itp itd pkt str in im sw r".split(" ")));
 static final String[] ENDS={"owego","owym","owych","ymi","ych","ego","ej","ym","ami","ach","om","em","ow","ie","a","u","y","i","e"};
 static class Cmd{String mode,topic;int n;Cmd(String m,String t,int x){mode=m;topic=t;n=x;}}
 static Cmd request(String text){
  if(text==null||text.length()>160)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  Matcher m=Pattern.compile("(?:stresc|podsumuj) (?:ten|ostatni|biezacy) tekst(?: w ([1-5]) (?:zdaniu|zdaniach))?").matcher(t);if(m.matches())return new Cmd("summary",null,m.group(1)==null?3:Integer.parseInt(m.group(1)));
  m=Pattern.compile("(?:pokaz|wybierz|znajdz) zdania o (.{3,80}) z (?:(?:tego|ostatniego|biezacego) )?tekstu").matcher(t);return m.matches()&&!PersonalMemory.sensitive(m.group(1))?new Cmd("topic",m.group(1),5):null;
 }
 static Set<String> words(String s){
  Set<String> out=new HashSet<>();Matcher m=Pattern.compile("[a-z0-9]{3,48}").matcher(NaturalChat.fold(s));
  while(m.find()){String w=m.group();if(STOP.contains(w))continue;for(String e:ENDS)if(w.endsWith(e)&&w.length()-e.length()>=4){w=w.substring(0,w.length()-e.length());break;}out.add(w);}return out;
 }
 static List<String> sentences(String s){
  ArrayList<String> out=new ArrayList<>();int start=0;Matcher m=Pattern.compile("[.!?]+[”\"’»]?(?=\\s|$)|\\r?\\n[ \\t]*\\r?\\n").matcher(s);
  while(m.find()){String v=m.group();if(v.startsWith(".")&&m.end()<s.length()){Matcher tok=Pattern.compile("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+$").matcher(s.substring(start,m.start()));if(tok.find()&&ABBR.contains(NaturalChat.fold(tok.group())))continue;}
   int end=v.startsWith("\r")||v.startsWith("\n")?m.start():m.end();String p=s.substring(start,end).trim();if(!p.isEmpty())out.add(p);start=m.end();
  }String part=s.substring(start).trim();if(!part.isEmpty())out.add(part);return out.size()<=80?out:Collections.emptyList();
 }
 static int intersection(Set<String>a,Set<String>b){int n=0;for(String v:a)if(b.contains(v))n++;return n;}
 static String extract(String s,Cmd c){
  List<String> seq=sentences(s);if(seq.isEmpty())return null;List<Set<String>> terms=new ArrayList<>();for(String x:seq)terms.add(words(x));boolean some=false;for(Set<String> v:terms)some|=!v.isEmpty();if(!some)return null;
  ArrayList<Integer> ids=new ArrayList<>();String heading;
  if(c.mode.equals("topic")){Set<String>wanted=words(c.topic);if(wanted.isEmpty())return null;
   for(int i=0;i<terms.size();i++)if(terms.get(i).containsAll(wanted))ids.add(i);
   ids.sort((x,y)->{int k=Integer.compare(intersection(terms.get(y),wanted),intersection(terms.get(x),wanted));return k!=0?k:Integer.compare(x,y);});
   if(ids.size()>5)ids=new ArrayList<>(ids.subList(0,5));heading="Wyciąg dopasowany słowami do tematu";
  }else{
   Map<String,Integer> freq=new HashMap<>();for(Set<String> v:terms)for(String w:v)freq.put(w,freq.getOrDefault(w,0)+1);
   for(int k=0;k<Math.min(c.n,seq.size());k++){int best=-1;double bestScore=Double.NEGATIVE_INFINITY;
    for(int i=0;i<seq.size();i++){if(ids.contains(i))continue;Set<String> v=terms.get(i);int sum=0;for(String w:v)sum+=freq.get(w);
     double base=(double)sum/Math.max(1,v.size())+(i==0?.10:0),overlap=0;
     for(int j:ids){Set<String> b=terms.get(j);int n=intersection(v,b);overlap=Math.max(overlap,(double)n/Math.max(1,v.size()+b.size()-n));}
     double score=base-.6*overlap;if(score>bestScore){bestScore=score;best=i;}
    }ids.add(best);
   }heading="Wyciąg najważniejszych zdań według powtarzalności słów";
  }
  if(ids.isEmpty())return null;Collections.sort(ids);ArrayList<String> out=new ArrayList<>();int total=0;for(int i:ids){out.add(seq.get(i));total+=seq.get(i).length();}if(total>4000)return null;
  return heading+" ("+out.size()+" wybranych oryginalnych zdań):\n• "+String.join("\n• ",out)+"\nNie dopisuję faktów; to wyciąg tekstowy, nie pełna interpretacja.";
 }
 static TextWorkshop065.Result apply(JSONArray history,JSONObject anchor,Cmd c)throws Exception{
  TextWorkshop065.Draft d=TextWorkshop065.current(history,anchor);if(d==null)return new TextWorkshop065.Result(TextWorkshop065.HOLD,null);
  String out=extract(d.text,c);return new TextWorkshop065.Result(out==null?BAD:out,new JSONObject().put("kind","text_repair065").put("draft_digest065",TextWorkshop065.digest(d.text)));
 }
}
