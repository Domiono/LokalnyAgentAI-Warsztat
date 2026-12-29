package pl.localagent.ai;
public final class TestWrap049 {
 public static void main(String[] args) {
 String[] tasks={"Zegar pogody po północy pokazuje 24, 25. Ma wracać do zakresu 0 do 24. Popraw kod, nic nie zapisuj.","Kąt kamery powinien zawijać się do zakresu 0 do 360. Popraw kod, nic nie zapisuj."};
 String[] types={"clock_wrap","angle_wrap"};
 String[] sources={"extends RefCounted\n\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\n    return hour + delta * rate\n","extends RefCounted\n\nfunc turn_angle(angle: float, change: float) -> float:\n    return angle + change\n"};
 for(int i=0;i<2;i++){
  String kind=OfflineRepair.kind(tasks[i]);
  if(!types[i].equals(kind)||!OfflineRepair.eligible("world.gd",kind)||OfflineRepair.eligible("tests/test_world.gd",kind))throw new AssertionError(kind);
  OfflineRepair.Candidate c=OfflineRepair.candidate(kind,sources[i]);if(c==null||!c.replacement.contains("fposmod"))throw new AssertionError(kind);
  String p=OfflineRepair.apply(sources[i],c);if(!OfflineRepair.verify(sources[i],p,c)||OfflineRepair.verify(sources[i],p+"\n",c))throw new AssertionError(kind);
  if(OfflineRepair.candidate(kind,sources[i].replace(": float",": int"))!=null||OfflineRepair.candidate(kind,sources[i]+"func other():\n    pass\n")!=null)throw new AssertionError("bad match");
  System.out.println(kind+": "+c.replacement);
 }
 }
}
