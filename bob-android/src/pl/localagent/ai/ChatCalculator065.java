package pl.localagent.ai;
import java.math.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ChatCalculator065 {
 static final String NUM="-?[0-9]{1,12}(?:[.,][0-9]{1,8})?", BAD="Nie obliczyłem wyniku: nieprawidłowe działanie, dzielenie przez zero lub przekroczony bezpieczny zakres.";
 static final String CHAIN_MISSING="Nie mam bezpośrednio poprzedniego dokładnego wyniku. Najpierw wykonaj obliczenie.",CHAIN_BAD="Nie zmieniłem wyniku. Wskaż jedno działanie z liczbą, np. „Dodaj do wyniku 10”.";
 static class Cmd{String m,x,y,u; Cmd(String m,String x,String y,String u){this.m=m;this.x=x;this.y=y;this.u=u==null?"":u;}}
 static boolean percent(JSONObject a){return a!=null&&"calc065".equals(a.optString("kind"))&&"percent".equals(a.optString("mode"));}
 static final String CLARIFY="Nie obliczyłem niepełnego działania. Podaj same liczby i działania, a jeśli potrzebujesz danych lub innej czynności, doprecyzuj ją osobno. Nie wyszukiwałem informacji ani niczego nie zapisywałem.";
 static Cmd arithmeticTask(String text){
  String raw=Everyday059.phrase(text),t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$",""),body;
  Matcher m=Pattern.compile("(?:ile(?: to)?(?: jest| wynosi| bedzie)?|jaki (?:jest )?wynik(?: dzialania)?) (.+)").matcher(raw);
  boolean question=m.matches();if(question)body=m.group(1);else{m=Pattern.compile("(?:oblicz|policz) (.+)").matcher(t);if(!m.matches())return null;body=m.group(1);}
  m=Pattern.compile("("+NUM+")\\s*(?:%|procent)\\s+(?:z|od)\\s+("+NUM+")(?:\\s*(zl|pln))?").matcher(body);
  if(m.matches())return new Cmd("percent",m.group(1),m.group(2),m.group(3));
  String expr=CalculatorApp064.operators(body).trim().replaceAll("\\s+"," ");
  if(expr.matches("[0-9.,+*/() x×÷−-]{1,100}")&&Pattern.compile("[0-9]").matcher(expr).find()&&Pattern.compile("[+*/x×÷−-]").matcher(expr).find())return new Cmd("expr",expr,null,"");
  if(question&&Pattern.compile("^\\(*\\s*[+-]?\\s*[0-9]+(?:[.,][0-9]+)?\\s*(?:[+*/×÷−-]|x(?=\\s|[0-9(])|%|procent\\b)").matcher(expr).lookingAt())return new Cmd("expr_clarify",null,null,"");
  return null;
 }
 static Cmd request(String text,JSONObject a){
  if(text==null||text.length()>160)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[?!]+$","");
  Matcher m=Pattern.compile("(?:ile (?:to |wynosi )?|oblicz |policz )("+NUM+")\\s*(?:%|procent)\\s+(?:z|od)\\s+("+NUM+")(?:\\s*(zl|pln))?\\.?").matcher(t);
  if(m.matches())return new Cmd("percent",m.group(1),m.group(2),m.group(3));
  m=Pattern.compile("(?:a )?(?:przy|dla)\\s+("+NUM+")(?:\\s*(zl|pln))?\\.?").matcher(t);if(m.matches()&&percent(a))return new Cmd("base",m.group(1),null,m.group(2));
  m=Pattern.compile("(?:a )?(?:gdy|jesli|dla)\\s+("+NUM+")\\s*(?:%|procent)\\.?").matcher(t);if(m.matches()&&percent(a))return new Cmd("rate",m.group(1),null,"");
  m=Pattern.compile("(?:ile (?:to|wynosi)|oblicz|policz)\\s+([0-9.,+*/() x×÷−-]{1,100})").matcher(t);if(m.matches()&&Pattern.compile("[+*/x×÷−-]").matcher(m.group(1)).find())return new Cmd("expr",m.group(1),null,"");
  Cmd task=arithmeticTask(text);if(task!=null)return task;
  String body=t.replaceFirst("^(?:(?:a teraz|a|teraz|i teraz|prosze) )","").replaceFirst("[ .]+$","");
  String[][] specs={{"add","dodaj (?:do (?:wyniku|tego|niego) )?"},{"sub","odejmij (?:od (?:wyniku|tego|niego) )?"},{"add","zwieksz (?:wynik|go|to) o "},{"sub","zmniejsz (?:wynik|go|to) o "},{"mul","pomnoz (?:wynik|go|to) (?:przez|razy) "},{"div","podziel (?:wynik|go|to) przez "}};
  boolean active=a!=null&&"calc065".equals(a.optString("kind"));
  for(String[] spec:specs){m=Pattern.compile(spec[1]+"("+NUM+")(?:\\s*(%|procent|zl|pln))?").matcher(body);if(m.matches()&&(active||Pattern.compile("\\bwynik(?:u)?\\b").matcher(body).find()))return new Cmd("chain_"+spec[0],m.group(1),null,m.group(2));}
  if(Pattern.compile("^(?:dodaj do wyniku|odejmij od wyniku|zwieksz wynik|zmniejsz wynik|pomnoz wynik|podziel wynik)\\b").matcher(body).lookingAt())return new Cmd("chain_bad",null,null,"");
  return null;
 }
 static class R{
  BigInteger n,d;
  R(BigInteger n,BigInteger d){if(d.signum()==0)throw new ArithmeticException();if(d.signum()<0){n=n.negate();d=d.negate();}BigInteger g=n.gcd(d);this.n=n.divide(g);this.d=d.divide(g);if(this.n.abs().bitLength()>256||this.d.bitLength()>256||this.n.abs().compareTo(this.d.multiply(BigInteger.TEN.pow(18)))>0)throw new ArithmeticException();}
  R op(String s,R w){switch(s){case "+":return new R(n.multiply(w.d).add(w.n.multiply(d)),d.multiply(w.d));case "-":return new R(n.multiply(w.d).subtract(w.n.multiply(d)),d.multiply(w.d));case "*":return new R(n.multiply(w.n),d.multiply(w.d));case "/":return new R(n.multiply(w.d),d.multiply(w.n));default:throw new ArithmeticException();}}
  String fmt(){BigInteger v=d;for(int p:new int[]{2,5})while(v.mod(BigInteger.valueOf(p)).signum()==0)v=v.divide(BigInteger.valueOf(p));boolean exact=v.equals(BigInteger.ONE);BigDecimal a=new BigDecimal(n),b=new BigDecimal(d);String s=(exact?a.divide(b):a.divide(b,10,RoundingMode.HALF_UP)).stripTrailingZeros().toPlainString().replace('.',',');return s+(exact?"":" (w przybliżeniu; dokładnie "+n+"/"+d+")");}
 }
 static R number(String x){if(x==null||!x.matches(NUM))throw new ArithmeticException();BigDecimal d=new BigDecimal(x.replace(',','.'));return new R(d.unscaledValue(),BigInteger.TEN.pow(d.scale()));}
 static class Parser{
  ArrayList<String> ts=new ArrayList<>();int i;
  Parser(String s){s=s.replace('×','*').replace('x','*').replace('÷','/').replace('−','-').replace(',','.');Matcher m=Pattern.compile("[0-9]+(?:\\.[0-9]+)?|[-+*/()]").matcher(s);while(m.find())ts.add(m.group());if(ts.size()>40||!String.join("",ts).equals(s.replaceAll("\\s","")))throw new ArithmeticException();}
  R parse(int level,int depth){if(depth>10)throw new ArithmeticException();if(level==2){if(i>=ts.size())throw new ArithmeticException();String t=ts.get(i++);if(t.equals("(")){R a=parse(0,depth+1);if(i>=ts.size()||!ts.get(i++).equals(")"))throw new ArithmeticException();return a;}if(t.equals("+")||t.equals("-")){R a=parse(2,depth+1);return t.equals("+")?a:new R(a.n.negate(),a.d);}return number(t);}
   R v=parse(level+1,depth);while(i<ts.size()&&(level==0?"+-":"*/").contains(ts.get(i))){String s=ts.get(i++);R w=parse(level+1,depth);v=v.op(s,w);}return v;}
  R run(){R v=parse(0,0);if(i!=ts.size())throw new ArithmeticException();return v;}
 }
 static JSONObject resultAnchor(String mode,R v,String unit)throws Exception{return new JSONObject().put("kind","calc065").put("mode",mode).put("exact_n067",v.n.toString()).put("exact_d067",v.d.toString()).put("unit",unit);}
 static R priorExact(JSONObject a){if(a==null||!"calc065".equals(a.optString("kind")))return null;
  String n=a.optString("exact_n067"),d=a.optString("exact_d067");if(!n.matches("-?[0-9]{1,78}")||!d.matches("[1-9][0-9]{0,77}"))return null;
  return new R(new BigInteger(n),new BigInteger(d));}
 static TextWorkshop065.Result run(Cmd c,JSONObject a)throws Exception{
  String x=c.x,y=c.y,u=c.u;
  if(c.m.equals("expr_clarify"))return new TextWorkshop065.Result(CLARIFY,null);
  if(c.m.equals("expr")){R v=new Parser(x).run();return new TextWorkshop065.Result("Obliczenie lokalne: "+x+" = "+v.fmt(),resultAnchor("expr",v,""));}
  if(c.m.startsWith("chain_")){
   R prior=priorExact(a);if(prior==null)return new TextWorkshop065.Result(CHAIN_MISSING,null);
   if(c.m.equals("chain_bad"))return new TextWorkshop065.Result(CHAIN_BAD,a);
   R operand=number(x),v;String op=c.m.substring(6),priorUnit=a.optString("unit",""),operation;
   if(!Arrays.asList("","zl","pln").contains(priorUnit))throw new ArithmeticException();
   if(Arrays.asList("zl","pln").contains(u)&&(priorUnit.isEmpty()||!Arrays.asList("add","sub").contains(op)))return new TextWorkshop065.Result(CHAIN_BAD,a);
   if(Arrays.asList("%","procent").contains(u)){
    if(!Arrays.asList("add","sub").contains(op)||operand.n.signum()<0)return new TextWorkshop065.Result(CHAIN_BAD,a);
    R delta=prior.op("*",operand).op("/",number("100"));v=prior.op(op.equals("add")?"+":"-",delta);operation=(op.equals("add")?" + ":" - ")+operand.fmt()+"% wartości";
   }else{
    String symbol;switch(op){case "add":symbol="+";break;case "sub":symbol="-";break;case "mul":symbol="*";break;case "div":symbol="/";break;default:throw new ArithmeticException();}
    v=prior.op(symbol,operand);operation=" "+(symbol.equals("*")?"×":symbol.equals("/")?"÷":symbol)+" "+operand.fmt();
   }
   String label=priorUnit.isEmpty()?"":" zł";return new TextWorkshop065.Result("Poprzedni dokładny wynik: "+prior.fmt()+label+operation+" = "+v.fmt()+label+". Obliczenie lokalne.",resultAnchor("chain",v,priorUnit));
  }
  if(c.m.equals("base")||c.m.equals("rate")){
   if(!percent(a))return new TextWorkshop065.Result("Nie mam bezpośrednio poprzedniego obliczenia procentu. Podaj procent i kwotę.",null);
   String old=a.optString("unit","");if(!Arrays.asList("","zl","pln").contains(old)||!u.isEmpty()&&!old.isEmpty()&&!u.equals(old))throw new ArithmeticException();u=u.isEmpty()?old:u;
   y=c.m.equals("base")?x:a.optString("base",null);x=c.m.equals("base")?a.optString("rate",null):x;
  }
  R rate=number(x),base=number(y);if(rate.n.signum()<0||rate.n.compareTo(rate.d.multiply(BigInteger.valueOf(100000)))>0||base.n.signum()<0)throw new ArithmeticException();
  String label=u.isEmpty()?"":" zł";String result=rate.fmt()+"% z "+base.fmt()+label+" = "+rate.op("*",base).op("/",number("100")).fmt()+label+". Obliczenie matematyczne, bez innych opłat.";
  return new TextWorkshop065.Result(result,resultAnchor("percent",rate.op("*",base).op("/",number("100")),u).put("rate",x).put("base",y));
 }
}
