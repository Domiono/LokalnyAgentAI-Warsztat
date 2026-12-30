package pl.localagent.ai;
/** Honest coverage of bounded unique validated search candidates. */
final class ResearchCoverage054 {
 static String summary(int candidates,int attempts,int accepted,int limited,int failed,int irrelevant,int duplicate){
  if(limited==0&&failed==0&&irrelevant==0&&duplicate==0&&candidates==attempts)return "";
  return "Zakres sprawdzenia: "+attempts+"/"+candidates+" możliwych odczytów, "+accepted+" pasujących stron. Nieudane: limit "+limited+", błąd odczytu "+failed+", brak pasującej treści "+irrelevant+", powtórzona strona "+duplicate+". Bez próby odczytu: "+Math.max(0,candidates-attempts)+". Niesprawdzone wyniki nie są źródłami.\n";
 }
}
