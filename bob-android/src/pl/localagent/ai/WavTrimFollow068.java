package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;import org.json.*;
/** Verified prior PCM goal to a safe new retained-sample WAV copy. */
final class WavTrimFollow068{
 static final String OFFER="Mogę przyciąć wyłącznie cyfrową ciszę na obu brzegach i utworzyć osobną kopię. Oryginału nie zmienię. Napisz „Tak, zrób kopię”.";
 static final String HOLD="Nie potwierdziłem jednego lokalnego celu: przycięcie wyłącznie cyfrowej ciszy z początku i końca do osobnej kopii WAV. Nie odczytałem pliku ponownie ani nie rozpocząłem zapisu.";
 static final String PARTIAL="Poprzedni plan ma niepotwierdzone kroki. Najpierw wznów lub odrzuć go; nie zapisuję kopii z niepełnego zakresu.";
 static final String STALE="Aktualny pomiar WAV różni się od wcześniejszego wyniku albo plik nie jest dostępny. Ponów sprawdzenie; nie utworzyłem kopii.";
 static final String UNSUPPORTED="Nie przygotowałem kopii: potrzebny prosty WAV PCM 16-bit z cyfrowymi zerami na początku lub końcu i niezerowymi próbkami wewnątrz. Nie usuwam realnie cichego dźwięku ani wszystkich próbek. Oryginał bez zmian.";
 static final String COLLISION="Nazwa kopii jest zajęta albo niepotwierdzona. Nie nadpisałem istniejącego pliku.";
 static final String UNCERTAIN="Nie potwierdziłem trwałego zapisu kopii WAV. Nie ponawiam zapisu. Napisz „Sprawdź zapis kopii WAV” albo „Odrzuć zapis kopii WAV”.";
 static final String CHOICE="wav_trim_choices068";
 static final String OFFER_KEY="wav_trim_offer068";
 static final String MARK="wav_trim_copy068";
 static final Pattern NAME=Pattern.compile("[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.wav",Pattern.CASE_INSENSITIVE);
 static final Pattern COPY_FULL=Pattern.compile("^(?:(?:zrob|utworz|przygotuj|zapisz) (?:mi )?(?:(?:osobna|nowa|druga) )?kopie(?: (?:tego )?(?:nagrania|dzwieku|wav))? bez (?:cyfrowej )?ciszy (?:(?:z|na) poczatku (?:i|oraz) (?:z |na )?konc(?:a|u)|na brzegach|z obu brzegow)(?: (?:jako|do pliku) @output@)?|(?:usun|wytnij|przytnij|obetnij) (?:cyfrowa )?cisze (?:(?:z|na) poczatku (?:i|oraz) (?:z |na )?konc(?:a|u)|na brzegach|z obu brzegow) (?:(?:w|do) (?:osobnej|nowej|drugiej) kopii|i (?:zrob|utworz|przygotuj|zapisz) (?:osobna|nowa|druga) kopie|(?:zapisz )?jako @output@|(?:i )?zapisz w nowym pliku @output@)(?: jako @output@)?)(?: (?:bez zmian oryginalu|oryginal bez zmian|nie zmieniaj oryginalu|nie nadpisuj niczego|zachowaj oryginal))?$",0);
 static final Pattern TRIM_ONLY=Pattern.compile("^(?:usun|wytnij|przytnij|obetnij) (?:cyfrowa )?cisze (?:(?:z|na) poczatku (?:i|oraz) (?:z |na )?konc(?:a|u)|na brzegach|z obu brzegow)(?: (?:bez zmian oryginalu|oryginal bez zmian|nie zmieniaj oryginalu|nie nadpisuj niczego|zachowaj oryginal))?$",0);
 static final Pattern LEAD=Pattern.compile("^(?:(?:usun|wytnij|przytnij|obetnij) (?:cyfrowa )?cisze\\b|(?:zrob|utworz|przygotuj|zapisz) (?:mi )?(?:(?:osobna|nowa|druga) )?kopie(?: (?:tego )?(?:nagrania|dzwieku|wav))? bez (?:cyfrowej )?ciszy\\b)",0);
 static final Pattern NAMES=Pattern.compile("(?<![A-Za-z0-9_./-])([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.wav)(?![A-Za-z0-9_./-])",Pattern.CASE_INSENSITIVE);
 static final Set<String> ACCEPT=new HashSet<>(Arrays.asList("tak","tak zrob kopie","zrob kopie","tak zapisz kopie","zrob osobna kopie"));
 static String norm(String text){return NaturalChat.fold(text==null?"":text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");}
 static String confirmation(String text){return norm(NaturalChat.fold(text==null?"":text).replaceAll("[,;]"," "));}
 static class Mode{String kind,output;int index;Mode(String k,String o,int i){kind=k;output=o;index=i;}}
 static Mode parse(String text){
  if(text==null||text.trim().isEmpty()||text.length()>400||WavTrim057.request(text)!=null)return null;
  String t=norm(text);if(PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return LEAD.matcher(t).find()?new Mode("hold",null,0):null;
  List<String> names=new ArrayList<>();Matcher m=NAMES.matcher(text);while(m.find())names.add(m.group(1));String out=names.size()==1&&NAME.matcher(names.get(0)).matches()?names.get(0):null;
  if(out!=null){String f=NaturalChat.fold(out);int start=t.indexOf(f);if(start<0)return new Mode("hold",null,0);t=t.substring(0,start)+"@output@"+t.substring(start+f.length());}
  t=t.replaceAll("[,;]"," ").replaceAll("\\s+"," ").trim();int placeholders=0;for(int from=0;(from=t.indexOf("@output@",from))>=0;from+=8)placeholders++;
  if(COPY_FULL.matcher(t).matches()&&placeholders==names.size())return new Mode("copy",out,0);
  if(TRIM_ONLY.matcher(t).matches()&&names.isEmpty())return new Mode("offer",null,0);
  return LEAD.matcher(t).find()?new Mode("hold",null,0):null;
 }
 static Mode reply(String text,JSONObject a){
  if(a==null)return null;String t=confirmation(text);
  if(a.has(OFFER_KEY)){if(ACCEPT.contains(t))return new Mode("accept",null,0);if(t.matches("^(?:tak )?(?:zrob|zapisz|utworz) (?:osobna )?kopie\\b.*")||t.matches("^tak\\b.*\\b(?:wyslij|usun|nadpisz|zapisz)\\b.*"))return new Mode("hold",null,0);}
  if(a.has(CHOICE)){Matcher m=Pattern.compile("(?:wybieram |wybierz |opcja |numer )?([1-6])").matcher(t);if(m.matches())return new Mode("choose",null,Integer.parseInt(m.group(1)));if(t.matches("^(?:wybieram |wybierz |opcja |numer )?[1-6]\\b.*"))return new Mode("hold",null,0);}
  return parse(text);
 }
 interface Occupied{Set<String> names()throws Exception;}
 static class Host{
  String project;DerivedGoal068.Reader reader;DerivedGoal068.Absent absent;DerivedGoal068.Publish publish;DerivedGoal068.Distinct distinct;DerivedGoal068.Scope scope;GoalRunner068.Cancel cancel;DerivedGoal068.Progress progress;ArtifactReceipt068.Store store;Occupied occupied;
  Host(String project,DerivedGoal068.Reader reader,DerivedGoal068.Absent absent,DerivedGoal068.Publish publish,DerivedGoal068.Distinct distinct,DerivedGoal068.Scope scope,GoalRunner068.Cancel cancel,DerivedGoal068.Progress progress,ArtifactReceipt068.Store store,Occupied occupied){this.project=project;this.reader=reader;this.absent=absent;this.publish=publish;this.distinct=distinct;this.scope=scope;this.cancel=cancel;this.progress=progress;this.store=store;this.occupied=occupied;}
 }
 static boolean validOutput(String p){return p!=null&&NAME.matcher(p).matches()&&ArtifactReceipt068.path(p,".wav");}
 static String safeName(String source,Set<String> used)throws Exception{
  String file=source.substring(source.lastIndexOf('/')+1),stem=file.substring(0,file.length()-4);stem=NaturalChat.fold(stem).replaceAll("[^a-zA-Z0-9_-]+","-").replaceAll("^[-_]+|[-_]+$","");if(stem.length()>48)stem=stem.substring(0,48);if(stem.isEmpty())stem="nagranie";
  for(int i=1;i<=100;i++){String name=stem+"-bez-ciszy"+(i==1?"":"-"+i)+".wav";if(!used.contains(name.toLowerCase(Locale.ROOT)))return name;}throw new java.nio.file.FileAlreadyExistsException("no free copy name");
 }
 static JSONObject plan(String goal,String project,String source,String output)throws Exception{return GoalContract068.build(goal,project,new JSONArray().put(new JSONObject().put("id","inspect").put("tool","wav_pcm_read").put("effect","local_read").put("args",new JSONObject().put("path",source))).put(new JSONObject().put("id","trim").put("tool","wav_trim_edges_new").put("effect","local_candidate").put("args",new JSONObject().put("source",source).put("output",output))),"none",2);}
 static int[] properties(byte[] raw)throws Exception{
  WavCheck055.report(raw);if(!WavCheck055.tag(raw,12,"fmt ")||!WavCheck055.tag(raw,36,"data")||WavCheck055.u32(raw,16)!=16)throw new IOException("canonical PCM");int ch=WavCheck055.u16(raw,22),rate=(int)WavCheck055.u32(raw,24),align=2*ch;long n=WavCheck055.u32(raw,40);if(n+44!=raw.length||n%align!=0)throw new IOException("PCM");return new int[]{(int)n/align,rate,ch};
 }
 static class Prepared{byte[] data;int before,frames,rate,ch,lead,tail;Prepared(byte[] d,int b,int f,int r,int c,int l,int t){data=d;before=b;frames=f;rate=r;ch=c;lead=l;tail=t;}}
 static Prepared prepareBytes(byte[] raw)throws Exception{
  WavTrim057.Result r=WavTrim057.trim(raw);int[] before=properties(raw),after=properties(r.data);int align=before[2]*2;
  if(before[0]!=r.frames+r.lead+r.tail||after[0]!=r.frames||before[1]!=r.rate||after[1]!=r.rate||before[2]!=after[2]||!Arrays.equals(Arrays.copyOfRange(r.data,44,r.data.length),Arrays.copyOfRange(raw,44+r.lead*align,raw.length-r.tail*align)))throw new IOException("retained samples");
  return new Prepared(r.data,before[0],r.frames,r.rate,before[2],r.lead,r.tail);
 }
 static JSONObject anchor(JSONObject spec)throws Exception{return new JSONObject().put("kind","project_read").put(MARK,true).put("project",spec.getString("project")).put("goal_sha",spec.getString("goal_sha")).put("plan_sha",spec.getString("plan_sha")).put("spec_sha",spec.getString("spec_sha"));}
 static JSONObject observe(Host h,JSONObject s)throws Exception{
  if(!h.scope.current()||!h.project.equals(s.optString("project")))throw new IOException("scope");String source=s.getString("source"),output=s.getString("output");if(!h.distinct.test(source,output))throw new IOException("same file");byte[] a=h.reader.read(source),b=h.reader.read(output);Prepared out=prepareBytes(a);if(!Arrays.equals(b,out.data))throw new IOException("retained samples");
  return new JSONObject().put("format","wav").put("project",h.project).put("source",source).put("source_sha",ArtifactPhoto.sha(a)).put("output",output).put("output_sha",ArtifactPhoto.sha(b)).put("size",b.length).put("source_frames",out.before).put("frames",out.frames).put("rate",out.rate).put("channels",out.ch).put("lead",out.lead).put("tail",out.tail);
 }
 static String report(JSONObject s,boolean recovery)throws Exception{
  String text=(recovery?"Sprawdziłem istniejącą kopię WAV ":"Zapisano nową kopię WAV ")+s.getString("output")+". Usunięto "+s.getInt("lead")+" zerowych ramek z początku i "+s.getInt("tail")+" z końca; pozostało "+s.getInt("frames")+" ramek przy "+s.getInt("rate")+" Hz, kanały "+s.getInt("channels")+". Każda pozostawiona próbka ma identyczne bajty. Oryginał "+s.getString("source")+" ma tę samą sumę SHA-256. ";
  return text+(recovery?"Odczyt potwierdza istniejące bajty; nie ponawiałem zapisu.":"Nie nadpisałem żadnego pliku; odczytałem kopię i potwierdziłem wynik. Nie usuwałem cichych, ale niezerowych próbek.");
 }
 static TextWorkshop065.Result execute(Host h,String text,JSONObject prior,String path,String oldReport,String output)throws Exception{
  JSONObject spec=null;boolean begun=false,prepared=false;
  try{
   JSONObject row=ArtifactReceipt068.load(h.store);if(row!=null&&!"verified".equals(row.optString("phase"))){JSONObject old=row.getJSONObject("spec");return new TextWorkshop065.Result(UNCERTAIN,h.project.equals(old.optString("project"))?anchor(old):null);}
   if(!h.scope.current()||h.cancel.requested())return new TextWorkshop065.Result("Przerwałem przed odczytem; nie utworzyłem kopii.",prior);
   if(output==null)output=safeName(path,h.occupied.names());if(!validOutput(output))return new TextWorkshop065.Result(COLLISION,prior);h.absent.check(output);
   JSONObject plan=plan(TextWorkshop065.digest(text),h.project,path,output);h.progress.report("1/2 Sprawdzam aktualny WAV i zgodność wcześniejszego pomiaru…");byte[] raw=h.reader.read(path);
   if(!WavCheck055.report(raw).equals(oldReport))return new TextWorkshop065.Result(STALE,prior);
   if(h.cancel.requested())return new TextWorkshop065.Result("Przerwałem przed przygotowaniem kopii.",prior);
   h.progress.report("2/2 Przycinam tylko zerowe ramki na obu brzegach i sprawdzam kopię…");Prepared out=prepareBytes(raw);String sha=ArtifactPhoto.sha(raw);
   spec=ArtifactReceipt068.wavSpec(plan.getString("goal_sha"),h.project,plan.getString("plan_sha"),path,sha,output,ArtifactPhoto.sha(out.data),out.data.length,out.before,out.frames,out.rate,out.ch,out.lead,out.tail);
   GoalContract068.stepResult(plan.getJSONArray("steps").getJSONObject(0),"verified",new JSONObject().put("source_sha",sha).put("frames",out.before).put("rate",out.rate).put("channels",out.ch),oldReport);
   if(h.cancel.requested())return new TextWorkshop065.Result("Przerwałem przed zapisem; nie utworzyłem kopii.",prior);
   if(!h.scope.current()||!sha.equals(ArtifactPhoto.sha(h.reader.read(path))))return new TextWorkshop065.Result(STALE,prior);h.absent.check(output);
   ArtifactReceipt068.prepare(h.store,spec);prepared=true;
   if(h.cancel.requested()){ArtifactReceipt068.cancel(h.store,spec);return new TextWorkshop065.Result("Przerwałem przed zapisem; nie utworzyłem kopii.",anchor(spec));}
   ArtifactReceipt068.beginWrite(h.store,spec);begun=true;if(h.cancel.requested())return new TextWorkshop065.Result(UNCERTAIN,anchor(spec));
   h.publish.write(path,output,out.data);final JSONObject exact=spec;JSONObject verified=ArtifactReceipt068.verify(h.store,spec,()->observe(h,exact),false);if(!"verified".equals(verified.optString("phase")))return new TextWorkshop065.Result(UNCERTAIN,anchor(spec));
   String msg=report(spec,false);GoalContract068.stepResult(plan.getJSONArray("steps").getJSONObject(1),"verified",new JSONObject().put("source_sha",sha).put("output_sha",ArtifactPhoto.sha(out.data)).put("frames",out.frames).put("rate",out.rate).put("channels",out.ch),msg);return new TextWorkshop065.Result(msg,anchor(spec));
  }catch(java.nio.file.FileAlreadyExistsException e){return new TextWorkshop065.Result(begun?UNCERTAIN:COLLISION,begun&&spec!=null?anchor(spec):prior);}
  catch(Exception e){return new TextWorkshop065.Result(begun||prepared?UNCERTAIN:UNSUPPORTED,spec!=null&&(begun||prepared)?anchor(spec):prior);}
 }
 static List<GoalFlow068.Step> audioSteps(List<GoalFlow068.Step> steps){List<GoalFlow068.Step> a=new ArrayList<>();for(GoalFlow068.Step s:steps)if(s.kind.equals("wav"))a.add(s);return a;}
 static TextWorkshop065.Result handleGoal(JSONArray history,Host h,String text,JSONObject a,Mode mode,List<GoalFlow068.Step> steps,List<String> reports)throws Exception{
  if(mode.kind.equals("hold"))return new TextWorkshop065.Result(HOLD,a);if(steps.size()!=reports.size())return new TextWorkshop065.Result(PARTIAL,a);
  List<String> paths=new ArrayList<>(),audioReports=new ArrayList<>();for(int i=0;i<steps.size();i++)if(steps.get(i).kind.equals("wav")){paths.add(steps.get(i).path);audioReports.add(reports.get(i));}
  if(paths.isEmpty())return new TextWorkshop065.Result("Nie ma potwierdzonego odczytu WAV w poprzednim celu; nie tworzę kopii.",a);JSONArray actual=new JSONArray(paths);String kind=mode.kind,output=mode.output;
  if(kind.equals("accept")){JSONObject claim=a.optJSONObject(OFFER_KEY);Mode old=claim==null?null:parse(MeasurementFollow067.sourceText(history,claim.optString("request_sha")));if(old==null||!old.kind.equals("offer")||!GoalContract068.canonical(actual).equals(GoalContract068.canonical(claim.optJSONArray("paths"))))return new TextWorkshop065.Result(HOLD,a);kind="copy";output=null;}
  if(kind.equals("choose")){JSONObject claim=a.optJSONObject(CHOICE);if(claim==null||!GoalContract068.canonical(actual).equals(GoalContract068.canonical(claim.optJSONArray("paths")))||mode.index<1||mode.index>paths.size())return new TextWorkshop065.Result(HOLD,a);
   Mode old=parse(MeasurementFollow067.sourceText(history,claim.optString("request_sha")));String out=claim.isNull("output")?null:claim.optString("output",null);boolean accepted=old!=null&&old.kind.equals("offer")&&out==null&&ACCEPT.contains(confirmation(MeasurementFollow067.sourceText(history,claim.optString("accept_sha"))));
   if(!accepted&&(old==null||!old.kind.equals("copy")||!Objects.equals(old.output,out)))return new TextWorkshop065.Result(HOLD,a);return execute(h,text,a,paths.get(mode.index-1),audioReports.get(mode.index-1),out);}
  if(kind.equals("offer"))return new TextWorkshop065.Result(OFFER,new JSONObject(a.toString()).put(OFFER_KEY,new JSONObject().put("request_sha",TextWorkshop065.digest(text)).put("paths",actual)));
  if(paths.size()>1){JSONObject claim=new JSONObject().put("paths",actual).put("request_sha",mode.kind.equals("accept")?a.getJSONObject(OFFER_KEY).getString("request_sha"):TextWorkshop065.digest(text)).put("output",output==null?JSONObject.NULL:output).put("accept_sha",mode.kind.equals("accept")?TextWorkshop065.digest(text):JSONObject.NULL);List<String> labels=new ArrayList<>();for(int i=0;i<paths.size();i++)labels.add((i+1)+". "+paths.get(i));return new TextWorkshop065.Result("Które wcześniejsze nagranie przyciąć? "+String.join(", ",labels)+". Nie rozpocząłem odczytu ani zapisu.",new JSONObject(a.toString()).put(CHOICE,claim));}
  return execute(h,text,a,paths.get(0),audioReports.get(0),output);
 }
 static JSONObject active(String project,JSONObject a,JSONArray history,JSONObject row)throws Exception{
  if(row==null||project==null)return null;JSONObject s=row.getJSONObject("spec");if(!"wav".equals(s.optString("format"))||!project.equals(s.optString("project"))||!s.optString("plan_sha").equals(plan(s.getString("goal_sha"),project,s.getString("source"),s.getString("output")).optString("plan_sha")))return null;
  JSONObject expected=anchor(s);if(a!=null){boolean match=true;for(Iterator<String> it=expected.keys();it.hasNext();){String k=it.next();if(!Objects.equals(expected.opt(k),a.opt(k))){match=false;break;}}if(match)return s;}
  JSONObject last=history.optJSONObject(history.length()-1);if(last!=null&&"user".equals(last.optString("role"))&&!last.optBoolean("context_reset")&&s.optString("goal_sha").equals(TextWorkshop065.digest(last.optString("content"))))return s;return null;
 }
 static String controlRequest(String text,JSONObject a,JSONArray history,ArtifactReceipt068.Store store,String project)throws Exception{
  String t=norm(text);if(Arrays.asList("sprawdz zapis kopii wav","zweryfikuj zapis kopii wav","wznow zapis kopii wav").contains(t))return "verify";if(t.equals("odrzuc zapis kopii wav"))return "discard";
  if(TaskStatus067.request(text)||Arrays.asList("sprawdz zapis kopii","zweryfikuj zapis kopii","wznow zapis kopii","odrzuc zapis kopii").contains(t)){
   try{if(active(project,a,history,ArtifactReceipt068.load(store))!=null)return TaskStatus067.request(text)?"status":t.equals("odrzuc zapis kopii")?"discard":"verify";}catch(Exception ignored){}
  }return null;
 }
 static TextWorkshop065.Result control(Host h,String mode,JSONObject prior,JSONArray history)throws Exception{
  JSONObject s=null;
  try{JSONObject row=ArtifactReceipt068.load(h.store);s=active(h.project,prior,history,row);
   if(mode.equals("discard")&&row!=null&&"wav".equals(row.getJSONObject("spec").optString("format"))&&h.project.equals(row.getJSONObject("spec").optString("project")))s=row.getJSONObject("spec");
   if(s==null)return new TextWorkshop065.Result("Nie mam potwierdzonego zapisu kopii WAV z tego celu i projektu. Niczego nie tworzę.",null);
   if(mode.equals("status"))return new TextWorkshop065.Result(("verified".equals(row.optString("phase"))?"Zapis kopii WAV został wcześniej potwierdzony.":"Zapis kopii WAV jest wstrzymany lub niepotwierdzony.")+" Nie wykonuję pracy w tle.",anchor(s));
   if(mode.equals("discard")){ArtifactReceipt068.discard(h.store,s);return new TextWorkshop065.Result("Odrzuciłem tylko lokalny zapis kopii WAV. Nie usunąłem ani nie zmieniłem plików.",null);}
   final JSONObject exact=s;JSONObject result=ArtifactReceipt068.verify(h.store,s,()->observe(h,exact),true);return new TextWorkshop065.Result("verified".equals(result.optString("phase"))?report(s,true):UNCERTAIN,anchor(s));
  }catch(Exception e){return new TextWorkshop065.Result(UNCERTAIN,s==null?null:anchor(s));}
 }
}
