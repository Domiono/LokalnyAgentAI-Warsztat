package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class GodotOrm057{
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+orm\\s+w\\s+materiale\\s+([A-Za-z0-9_./-]{1,160}\\.tres)\\s+z\\s+(?:teksturą|tekstura)\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static final Pattern HEADER=Pattern.compile("\\[gd_resource type=\"(StandardMaterial3D|ORMMaterial3D)\"(?: load_steps=\\d+)? format=3(?: uid=\"uid://[A-Za-z0-9]+\")?\\]");
 static final Pattern EXT=Pattern.compile("\\[ext_resource type=\"Texture2D\"(?: uid=\"uid://[A-Za-z0-9]+\")? path=\"(res://[A-Za-z0-9_./-]+)\" id=\"([A-Za-z0-9_]+)\"\\]");
 static final Pattern PROP=Pattern.compile("([A-Za-z0-9_]+)\\s*=\\s*(.+)");
 static boolean wired(Map<String,String> p,Map<String,String> ext,String slot,String texture){Matcher m=Pattern.compile("ExtResource\\(\"([A-Za-z0-9_]+)\"\\)").matcher(p.getOrDefault(slot,""));return m.matches()&&("res://"+texture).equals(ext.get(m.group(1)));}
 static String report(String source,String texture){
  String[] raw=source.split("\\r?\\n",-1);if(source.getBytes(java.nio.charset.StandardCharsets.UTF_8).length>80000||raw.length>5000)throw new IllegalArgumentException("limit");
  List<String> lines=new ArrayList<>();for(String r:raw){String s=r.trim();if(!s.isEmpty()&&!s.startsWith(";"))lines.add(s);}
  if(lines.isEmpty())throw new IllegalArgumentException("header");Matcher head=HEADER.matcher(lines.get(0));if(!head.matches())throw new IllegalArgumentException("header");
  Map<String,String> ext=new HashMap<>(),props=new HashMap<>();boolean root=false;
  for(String line:lines.subList(1,lines.size())){if(line.equals("[resource]")&&!root){root=true;continue;}
   if(!root){Matcher m=EXT.matcher(line);if(!m.matches()||ext.containsKey(m.group(2)))throw new IllegalArgumentException("external");ext.put(m.group(2),m.group(1));continue;}
   Matcher m=PROP.matcher(line);if(!m.matches()||props.containsKey(m.group(1))||m.group(1).equals("script"))throw new IllegalArgumentException("property");props.put(m.group(1),m.group(2));
  }
  if(!root)throw new IllegalArgumentException("resource");
  String desc="Sprawdzam deklaracje połączeń, nie zawartość PNG, import, mnożniki ani wygląd. Bez zmian plików. Źródło: https://docs.godotengine.org/en/stable/classes/class_basematerial3d.html#class-basematerial3d-property-orm-texture";
  if(head.group(1).equals("ORMMaterial3D"))return (wired(props,ext,"orm_texture",texture)?"ORMMaterial3D: wskazana tekstura jest w slocie orm_texture; oczekiwane R=AO, G=roughness, B=metallic.":"ORMMaterial3D: połączenie wskazanej tekstury niepotwierdzone.")+"\n"+desc;
  int[] count=new int[3];String[] names={"ao","roughness","metallic"},channel={"R","G","B","A","grayscale"};List<String> details=new ArrayList<>();
  for(int want=0;want<3;want++){String name=names[want],value=props.getOrDefault(name+"_texture_channel","0"),ao=props.getOrDefault("ao_enabled","false");
   if(!wired(props,ext,name+"_texture",texture)||!value.matches("[0-4]")||(want==0&&!ao.matches("true|false"))){count[2]++;details.add(name+": niepotwierdzone");continue;}
   if(want==0&&!ao.equals("true")){count[1]++;details.add("ao: wyłączone");continue;}
   int got=Integer.parseInt(value);count[got==want?0:1]++;details.add(name+": "+channel[got]+" (oczekiwano "+channel[want]+")");
  }
  return "StandardMaterial3D: zgodne "+count[0]+", niezgodne "+count[1]+", niepotwierdzone "+count[2]+".\n"+String.join("; ",details)+".\n"+desc;
 }
}
