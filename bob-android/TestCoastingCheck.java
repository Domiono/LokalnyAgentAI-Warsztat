package pl.localagent.ai;
public final class TestCoastingCheck{
 public static void main(String[] args){
  String task="Po puszczeniu gazu auto dalej jedzie. Znajdz przyczyne i pokaz poprawke";
  String original="extends RefCounted\n\nfunc step_speed(speed: float, throttle: float, delta: float) -> float:\n    if throttle != 0.0:\n        speed = clampf(speed + throttle * 5.0 * delta, -20.0, 20.0)\n    else:\n        speed = speed # bug, stays same\n    return speed\n";
  CoastingCheck.Case c=CoastingCheck.detect(task,original);
  if(c==null||CoastingCheck.detect("Opowiedz o aucie.",original)!=null)throw new AssertionError();
  if(!CoastingCheck.verify(original,original.replace("speed = speed # bug, stays same","speed = move_toward(speed, 0.0, 5.0 * delta)"),c))throw new AssertionError();
  if(CoastingCheck.verify(original,original.replace("speed = speed # bug, stays same","speed = clampf(speed, -20.0, 20.0)"),c)||CoastingCheck.verify(original,original.replace("speed = speed # bug, stays same","speed = move_toward(speed, 0.0, -5.0 * delta)"),c))throw new AssertionError();
  String actual=original.replace("speed = speed # bug, stays same","speed = move_toward(speed, 0.0, 5.0 * delta)").trim();
  if(!CoastingCheck.verify(original,CoastingCheck.preserveFinalNewline(original,actual),c))throw new AssertionError("terminal newline");
  System.out.println("PASS: positive and negative coast guard rejects no-op and invalid reversal");
 }
}
