package pl.localagent.ai;
import java.io.IOException;
final class TestScriptAssets052{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  String fixture="extends \"res://missing.gd\"\nconst ICON = preload(\"res://icon.png\")\nvar missing = load(\"res://missing.tscn\")\nvar dynamic = load(path)\n# var ignored = preload(\"res://ignore.png\")\nvar text = 'var fake = load(\"res://fake\")'\nconst BAD = preload(\"res://../token.txt\")\nconst UID = preload(\"uid://abc\")\n";
  String result=ScriptAssets052.report(fixture,p->{if(p.contains(".."))throw new IOException();return p.equals("icon.png");});
  check(result.contains("istnieje 1; brak 2; niepotwierdzone 2"));check(!result.contains("token.txt")&&!result.contains("ignore.png")&&!result.contains("res://fake"));
  check(result.contains("UID wymaga Godot"));check(ScriptAssets052.request("Sprawdź zależności w pliku main.gd").equals("main.gd"));
  check(ScriptAssets052.report("\"\"\"\nconst X=preload(\"res://fake\")\n\"\"\"",p->{throw new AssertionError();}).contains("Kontrola ograniczona"));
  System.out.println("PASS: literal GDScript resources, UID, dynamic/comment/string/traversal held.");
 }
}
