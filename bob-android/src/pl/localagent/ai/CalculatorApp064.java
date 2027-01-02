package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class CalculatorApp064{
 static final String BAD="Nie utworzyłem kalkulatora. Podaj wzór z prostymi nazwami pól, liczbami, nawiasami i działaniami plus, minus, razy lub przez, oraz nową nazwę HTML.";
 static String[] request(String t){Matcher m=Pattern.compile("(?iu)(?:zrób|zrob|utwórz|utworz|stwórz|stworz)\\s+(?:mi\\s+)?kalkulator(?:\\s+(?:w\\s+)?HTML)?\\s*:\\s*(.{3,220}?)\\s*[.;,]\\s*zapisz\\s+(?:go\\s+)?jako\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.html)[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int precedence(String s){return s.equals("+")||s.equals("-")?1:s.equals("*")||s.equals("/")?2:0;}
 static JSONArray op(String k,Object v){return new JSONArray().put(k).put(v);}
 static class Result{byte[] raw;List<String> names;Result(byte[] a,List<String> n){raw=a;names=n;}}
 static String operators(String s){
  s=s.replaceAll("\\bpodzielone przez\\b"," / ");
  String[] keys={"plus","minus","razy","przez"},vals={"+","-","*","/"};for(int i=0;i<keys.length;i++)s=s.replaceAll("\\b"+keys[i]+"\\b"," "+vals[i]+" ");return s;
 }
 static JSONObject parseSpec(String formula)throws Exception{
  String original=NaturalChat.fold(formula).replaceAll("\\s+"," "),s=operators(original);
  Matcher m=Pattern.compile("[a-z][a-z0-9_]{0,23}|[0-9]{1,8}(?:[.,][0-9]{1,6})?|[()+*/-]").matcher(s);List<String> tokens=new ArrayList<>();StringBuilder joined=new StringBuilder();while(m.find()){tokens.add(m.group());joined.append(m.group());}
  need(tokens.size()<=31&&joined.toString().equals(s.replaceAll("\\s","")));
  JSONArray out=new JSONArray();ArrayDeque<String> ops=new ArrayDeque<>();List<String> names=new ArrayList<>();boolean want=true;
  for(String t:tokens){
   if(t.matches("[a-z][a-z0-9_]{0,23}")){need(want&&!Arrays.asList("eval","script","alert","window","document","function","fetch","haslo","token","password","secret").contains(t));if(!names.contains(t))names.add(t);out.put(op("v",names.indexOf(t)));want=false;}
   else if(Character.isDigit(t.charAt(0))){double n=Double.parseDouble(t.replace(',','.'));need(want&&n<=1e8);out.put(op("n",n));want=false;}
   else if(t.equals("(")){need(want&&ops.size()<12);ops.push(t);}
   else if(t.equals(")")){need(!want&&ops.contains("("));while(!ops.peek().equals("("))out.put(op("o",ops.pop()));ops.pop();}
   else if(precedence(t)>0){need(!want);while(!ops.isEmpty()&&precedence(ops.peek())>=precedence(t))out.put(op("o",ops.pop()));ops.push(t);want=true;}
   else throw new IOException(BAD);
  }
  need(!want&&!ops.contains("(")&&names.size()>=1&&names.size()<=6);while(!ops.isEmpty())out.put(op("o",ops.pop()));int depth=0;boolean hasOp=false;
  for(int i=0;i<out.length();i++){boolean oper=out.getJSONArray(i).getString(0).equals("o");depth+=oper?-1:1;need(depth>=1);hasOp|=oper;}need(depth==1&&hasOp);
  JSONObject spec=new JSONObject().put("formula",original).put("names",new JSONArray(names)).put("ops",out);
  return spec;
 }
 static Result build(String formula)throws Exception{JSONObject spec=parseSpec(formula);List<String> names=new ArrayList<>();JSONArray a=spec.getJSONArray("names");for(int i=0;i<a.length();i++)names.add(a.getString(i));return new Result((HEAD+"const spec="+spec.toString()+";"+TAIL).getBytes(StandardCharsets.UTF_8),names);}
 static final String HEAD="<!doctype html>\n<html lang=\"pl\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'\"><title>Kalkulator</title><style>body{font:18px system-ui,sans-serif;max-width:28rem;margin:2rem auto;padding:0 1rem;background:#17212a;color:white}label{display:block;margin:1rem 0}input,button{box-sizing:border-box;width:100%;font:inherit;padding:.7rem;border:1px solid #888;border-radius:.5rem}button{background:#aee4d7;color:#17212a;font-weight:600}output{display:block;margin:1rem 0;white-space:pre-wrap}p{color:#cbd5da}</style></head>\n<body><h1>Kalkulator</h1><p id=\"formula\"></p><div id=\"fields\"></div><button id=\"calculate\" type=\"button\">Oblicz</button><output id=\"result\" aria-live=\"polite\"></output><script>\n\"use strict\";\n";
 static final String TAIL="\nconst fields=document.getElementById(\"fields\"),result=document.getElementById(\"result\");\ndocument.getElementById(\"formula\").textContent=spec.formula;\nconst inputs=spec.names.map((name,i)=>{const label=document.createElement(\"label\"),box=document.createElement(\"input\");label.textContent=name;box.id=\"field\"+i;box.inputMode=\"decimal\";box.autocomplete=\"off\";label.appendChild(box);fields.appendChild(label);return box;});\nfunction calculate(){try{const values=inputs.map(box=>{const t=box.value.trim().replace(\",\",\".\");if(!/^-?(?:[0-9]{1,12})(?:\\.[0-9]{1,8})?$/.test(t))throw Error(\"Uzupełnij wszystkie pola liczbami.\");const v=Number(t);if(!Number.isFinite(v)||Math.abs(v)>1e12)throw Error(\"Liczba poza zakresem.\");return v;});const s=[];\nfor(const [kind,v] of spec.ops){if(kind===\"v\")s.push(values[v]);else if(kind===\"n\")s.push(v);else{const b=s.pop(),a=s.pop();if(v===\"/\"&&b===0)throw Error(\"Nie można dzielić przez zero.\");const c=v===\"+\"?a+b:v===\"-\"?a-b:v===\"*\"?a*b:a/b;if(!Number.isFinite(c)||Math.abs(c)>1e12)throw Error(\"Wynik poza zakresem.\");s.push(c);}}\nresult.textContent=String(Number(s[0].toFixed(6)));}catch(e){result.textContent=e.message;}}\ndocument.getElementById(\"calculate\").addEventListener(\"click\",calculate);\n</script></body></html>\n";
}
