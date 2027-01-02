package pl.bob.calc;
import java.math.*;
import java.util.*;
/** Bounded stack arithmetic, no expression execution/code evaluation. Decimal arithmetic. */
public final class CalcRules{
 private static final BigDecimal MAX=new BigDecimal("1000000000000"),LITERAL_MAX=new BigDecimal("100000000");
 private static final MathContext MC=new MathContext(24,RoundingMode.HALF_UP);
 private static BigDecimal bounded(BigDecimal x){if(x.abs().compareTo(MAX)>0)throw new IllegalArgumentException("Liczba lub wynik poza zakresem.");return x;}
 public static BigDecimal input(String text){
  if(text==null)throw new IllegalArgumentException("Uzupełnij wszystkie pola liczbami.");String t=text.trim().replace(',','.');
  if(!t.matches("-?[0-9]{1,12}(?:\\.[0-9]{1,8})?"))throw new IllegalArgumentException("Uzupełnij wszystkie pola liczbami.");
  return bounded(new BigDecimal(t));
 }
 public static void validate(int n,List<String[]> ops){
  if(n<1||n>6||ops==null||ops.size()<3||ops.size()>31)throw new IllegalArgumentException("Nieprawidłowy wzór.");
  int depth=0,used=0;boolean operator=false;
  for(String[] op:ops){
   if(op==null||op.length!=2||op[0]==null||op[1]==null)throw new IllegalArgumentException("Nieprawidłowy wzór.");
   String k=op[0],v=op[1];
   if(k.equals("v")){if(!v.matches("[0-5]")||Integer.parseInt(v)>=n)throw new IllegalArgumentException("Nieprawidłowe pole.");used|=1<<Integer.parseInt(v);depth++;}
   else if(k.equals("n")){if(!v.matches("[0-9]{1,9}(?:\\.[0-9]{1,6})?")||new BigDecimal(v).compareTo(LITERAL_MAX)>0)throw new IllegalArgumentException("Nieprawidłowa stała.");depth++;}
   else if(k.equals("o")&&Arrays.asList("+","-","*","/").contains(v)){if(depth<2)throw new IllegalArgumentException("Nieprawidłowy wzór.");depth--;operator=true;}
   else throw new IllegalArgumentException("Nieprawidłowy wzór.");
  }
  if(depth!=1||!operator||used!=(1<<n)-1)throw new IllegalArgumentException("Nieprawidłowy wzór.");
 }
 public static String calculate(List<String> values,List<String[]> ops){
  if(values==null)throw new IllegalArgumentException("Uzupełnij wszystkie pola.");validate(values.size(),ops);
  List<BigDecimal> vars=new ArrayList<>();for(String v:values)vars.add(input(v));
  ArrayDeque<BigDecimal> stack=new ArrayDeque<>();
  for(String[] op:ops){
   String k=op[0],v=op[1];if(k.equals("v"))stack.push(vars.get(Integer.parseInt(v)));
   else if(k.equals("n"))stack.push(new BigDecimal(v));
   else{BigDecimal b=stack.pop(),a=stack.pop(),r;if(v.equals("+"))r=a.add(b,MC);else if(v.equals("-"))r=a.subtract(b,MC);else if(v.equals("*"))r=a.multiply(b,MC);else{if(b.signum()==0)throw new IllegalArgumentException("Nie można dzielić przez zero.");r=a.divide(b,MC);}stack.push(bounded(r));}
  }
  return stack.pop().setScale(6,RoundingMode.HALF_UP).stripTrailingZeros().toPlainString();
 }
}
