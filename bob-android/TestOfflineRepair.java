package pl.localagent.ai;
public final class TestOfflineRepair{
 public static void main(String[] args){
  String[] task={"Błąd ustawień: tekst false włącza opcję zamiast ją wyłączać, tekst true ma ją włączać. Popraw to, nie zapisuj.","Błąd licznika. Gdy dodaję przedmiot, liczba się zmniejsza. Ma rosnąć o jeden aż do limitu. Znajdź przyczynę i pokaż poprawkę, nic nie zapisuj.","Po puszczeniu gazu auto dalej jedzie. Znajdź przyczynę i pokaż poprawkę."};
  String[] kind={"boolean","counter","coast"};
  String[] source={"def enabled(value):\n    return bool(value)\n","def next_count(count, limit):\n    return min(count - 1, limit)\n","extends RefCounted\n\nfunc step_speed(speed: float, throttle: float, delta: float) -> float:\n    if throttle != 0.0:\n        speed = clampf(speed + throttle * 5.0 * delta, -20.0, 20.0)\n    else:\n        speed = speed # bug, stays same\n    return speed\n"};
  for(int i=0;i<task.length;i++){
   if(!kind[i].equals(OfflineRepair.kind(task[i])))throw new AssertionError(kind[i]);
   OfflineRepair.Candidate c=OfflineRepair.candidate(kind[i],source[i]);if(c==null)throw new AssertionError("no match "+kind[i]);
   String patched=OfflineRepair.apply(source[i],c);if(patched.equals(source[i])||!OfflineRepair.verify(source[i],patched,c)||OfflineRepair.verify(source[i],patched+"\n",c))throw new AssertionError(kind[i]);
   System.out.println(kind[i]+": "+c.replacement);
  }
  if(OfflineRepair.candidate("boolean","bool = lambda x: x\n"+source[0])!=null||OfflineRepair.candidate("boolean",source[0].replace("enabled","bool"))!=null||OfflineRepair.candidate("counter",source[1].replace("count - 1","count - 2"))!=null||OfflineRepair.kind("Co potrafisz?")!=null)throw new AssertionError("unsafe match");
  System.out.println("PASS: model-free exact source patterns and preserved surrounding rows");
 }
}
