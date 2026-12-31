package pl.localagent.ai;
/** Actual JVM lexical reader recognition; schema JSON runtime native Android gate. */
public class ConfigKeyReaderProbe068{
 public static void main(String[] args){
  String a="import json\nsettings = json.load(open(\"audio.json\", encoding=\"utf-8\"))\ndef audio_volume():\n    return settings[\"volume\"]\n";
  String b="import json\nsettings = json.load(open('prefs.json'))\ndef save_destination():\n    return settings['save_path']\n";
  ConfigKeyGoal068.ReaderFact x=ConfigKeyGoal068.reader(a),y=ConfigKeyGoal068.reader(b);
  if(x==null||!x.path.equals("audio.json")||!x.key.equals("volume")||x.line!=4||y==null||!y.path.equals("prefs.json")||!y.key.equals("save_path"))throw new AssertionError("Reader proof");
  if(ConfigKeyGoal068.reader(a.replace("[\"volume\"]","[input()]"))!=null||ConfigKeyGoal068.reader(a+"print(settings)\n")!=null||ConfigKeyGoal068.reader(a.replace("settings =","open ="))!=null)throw new AssertionError("Unsupported reader");
  if(TraceNameRepair066.distance("voluem","volume")!=2||TraceNameRepair066.distance("save_pth","save_path")!=1)throw new AssertionError("Typo distance");
  System.out.println("PASS JVM actual two literal config readers, three unsupported profiles held and exact existing typo distance.");
 }
}
