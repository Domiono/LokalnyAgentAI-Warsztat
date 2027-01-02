package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;

final class ModelMaterial067 {
 static final String BAD="Nie zmieniłem materiału modelu. Wskaż jeden prosty obiekt i jeden materiał, np. „Zrób całe drewniane krzesło” albo „Zrób drewniany stół z metalowymi nogami”. Dla mieszanego modelu możesz wskazać nogi, stelaż, blat, siedzisko, oparcie lub uchwyty.";
 static final String HOLD="Nie potwierdziłem aktualnego modelu do zmiany. Podaj jego nazwę lub ponownie pokaż model; nie zmieniam przypadkowego wcześniejszego szkicu.";
 static final String[] SURF={"wood","metal","stone","fabric"},LABEL={"drewno","metal","kamień","tkanina"};
 static final Pattern[] MAT={Pattern.compile("drewn(?:o|a|ian(?:y|a|e|ego|ej|ym|ymi|ych|u)?)"),Pattern.compile("metal(?:u|ow(?:y|a|e|ego|ej|ym|ymi|ych|u)?)?"),Pattern.compile("kamien(?:ia|n(?:y|a|e|ego|ej|ym|ymi|ych|u)?)?"),Pattern.compile("tkanin(?:a|y|e|owa|owy|owe|owym|owymi)?")};
 static final double[][] RGB={{.31,.16,.07},{.37,.38,.39},{.45,.43,.4},{.37,.38,.39}};
 static final String[] ROLE_WORD={"nogami","stelazem","blatem","siedziskiem","oparciem","uchwytami"},ROLE={"legs","frame","top","seat","back","handles"},ROLE_LABEL={"nogi","stelaż","blat","siedzisko","oparcie","uchwyty"};
 static final Set<String> ALLOWED=new HashSet<>(Arrays.asList("mi","model","modelu","3d","caly","cala","cale","calego","calej","calosci","w","z","kolor","kolorze","prosty","prosta","proste","je","go","ja","ten","ta","to","na"));
 static final Pattern MIX=Pattern.compile("\\s+z\\s+(\\w+)\\s+("+String.join("|",ROLE_WORD)+")$");
 static final Pattern CHANGE=Pattern.compile("^(?:(?:to|a|prosze|teraz)[, ]+)*(?:zmien|przerob)\\b\\s*"),KEEP_SIZE=Pattern.compile("[, ]+bez\\s+zmiany\\s+wymiarow[.!?]*$");
 static String material(String word){for(int i=0;i<MAT.length;i++)if(MAT[i].matcher(word).matches())return SURF[i];return null;}
 static int surfaceIndex(String s){return Arrays.asList(SURF).indexOf(s);}
 static class Cmd{String kind,noun,surface,alt,role,size;JSONArray color;boolean bad,change;}
 static Cmd bad(){Cmd c=new Cmd();c.bad=true;return c;}
 static Cmd request(String text){
  if(text==null||text.length()>350||PresetLocal066.explicitRender(text))return null;
  String k=CreativeIntent.explicit(text);if(k!=null&&!Arrays.asList("model3d","diagnosis").contains(k))return null;
  String t=TemplatePreset.normalized(text),body=CreativeIntent.creationTail(t);boolean change=false;
  if(body==null){Matcher edit=CHANGE.matcher(t);if(!edit.find())return null;change=true;body=KEEP_SIZE.matcher(t.substring(edit.end())).replaceFirst("");}
  boolean anyMat=false,anyNoun=false;Matcher words=Pattern.compile("\\b\\w+\\b").matcher(body);
  while(words.find()){String w=words.group();anyMat|=material(w)!=null;anyNoun|=TemplatePreset.nounKind(w)!=null||Arrays.asList("je","go","ja","model","modelu").contains(w);}
  if(!anyMat||!anyNoun)return null;
  // Preserve the original multi-sentence composition route, including invalid descriptions.
  if(!change&&NaturalComposition066.request(text)!=null)return null;
  Cmd c=new Cmd();c.change=change;c.size=TemplatePreset.sizeSuffix(body);if(c.size==null||change&&!c.size.isEmpty())return bad();if(!c.size.isEmpty())body=body.substring(0,body.length()-c.size.length());
  body=body.replaceAll("[,.?!]+"," ").trim();Matcher mix=MIX.matcher(body);
  if(mix.find()){c.alt=material(mix.group(1));if(c.alt==null)return bad();c.role=ROLE[Arrays.asList(ROLE_WORD).indexOf(mix.group(2))];body=body.substring(0,mix.start()).trim();}
  Set<String> kinds=new HashSet<>(),materials=new HashSet<>(),colors=new HashSet<>();boolean pronoun=false;List<String> bodyWords=Arrays.asList(body.split("\\s+"));
  for(String word:bodyWords){boolean known=ALLOWED.contains(word)||change&&Arrays.asList("material","materialu").contains(word);if(Arrays.asList("je","go","ja").contains(word))pronoun=true;
   String kind=TemplatePreset.nounKind(word);if(kind!=null){kinds.add(kind);if(c.noun==null)c.noun=word;known=true;}
   String mat=material(word);if(mat!=null){materials.add(mat);known=true;}
   JSONArray color=TemplatePreset.namedColor(word);if(color!=null){colors.add(color.toString());c.color=color;known=true;}
   if(!known)return bad();
  }
  if(kinds.isEmpty()&&bodyWords.contains("model")&&(bodyWords.contains("caly")||bodyWords.contains("cale")||bodyWords.contains("cala")||bodyWords.contains("calosci")))pronoun=true;
  if(change&&kinds.isEmpty()&&(bodyWords.contains("material")||bodyWords.contains("model")))pronoun=true;
  if(materials.size()!=1||kinds.size()>1||colors.size()>1||kinds.isEmpty()&&!pronoun)return bad();
  c.surface=materials.iterator().next();if(c.surface.equals(c.alt))return bad();c.kind=kinds.isEmpty()?null:kinds.iterator().next();return c;
 }
 static boolean ownsFailedCreation(String text,Cmd c){
  if(c==null||!c.bad||!"model3d".equals(CreativeIntent.explicit(text)))return true;
  String body=CreativeIntent.creationTail(TemplatePreset.normalized(text));if(body==null)return true;
  Matcher words=Pattern.compile("\\b\\w+\\b").matcher(body);
  while(words.find()){String w=words.group();if(TemplatePreset.nounKind(w)!=null||Arrays.asList("je","go","ja").contains(w))return true;}
  return false;
 }
 static boolean starts(String name,String... prefixes){for(String p:prefixes)if(name.startsWith(p))return true;return false;}
 static boolean roleMatch(String kind,String name,String role){
  switch(role){
   case "legs":return Arrays.asList("chair","table","stool","bench").contains(kind)&&starts(name,"leg_","center_leg_","front_leg_","rear_upright_");
   case "frame":return Arrays.asList("chair","table","stool","bench").contains(kind)&&starts(name,"leg_","center_leg_","front_leg_","rear_upright_","side_apron_","apron_","footrest_","support_","back_support_");
   case "top":return Arrays.asList("table","stool","cabinet").contains(kind)&&name.equals("top");
   case "seat":return Arrays.asList("chair","bench","stool").contains(kind)&&(starts(name,"seat")||kind.equals("stool")&&name.equals("top"));
   case "back":return Arrays.asList("chair","bench").contains(kind)&&starts(name,"backrest","back_board");
   case "handles":return kind.equals("cabinet")&&starts(name,"handle_","standoff_");
   default:return false;
  }
 }
 static JSONObject makeMaterial(String s,JSONArray color)throws Exception{return new JSONObject().put("id","surface_"+s).put("texture",s).put("color",color).put("roughness",s.equals("metal")?.4:.72).put("metallic",s.equals("metal")?.65:0.);}
 static class Converted{JSONObject recipe;int selected;}
 static Converted convert(JSONObject source,Cmd c)throws Exception{
  JSONObject old=CreativeProtocol.validate(source),r=new JSONObject(old.toString());JSONArray oldm=r.getJSONArray("materials"),color=c.color;
  if(color==null){for(int i=0;i<oldm.length();i++){JSONObject m=oldm.getJSONObject(i);if(m.getString("texture").equals(c.surface)){color=m.getJSONArray("color");break;}}}
  if(color==null)color=GlbFit062.array(RGB[surfaceIndex(c.surface)]);
  JSONArray mats=new JSONArray().put(makeMaterial(c.surface,color));if(c.alt!=null){JSONArray altColor=null;for(int i=0;i<oldm.length();i++){JSONObject m=oldm.getJSONObject(i);if(m.getString("texture").equals(c.alt)){altColor=m.getJSONArray("color");break;}}if(altColor==null)altColor=GlbFit062.array(RGB[surfaceIndex(c.alt)]);mats.put(makeMaterial(c.alt,altColor));}
  r.put("materials",mats);JSONArray parts=r.getJSONArray("parts");int selected=0;
  for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);boolean secondary=c.alt!=null&&roleMatch(r.getString("name"),p.getString("name"),c.role);if(secondary)selected++;p.put("material","surface_"+(secondary?c.alt:c.surface));}
  if(c.alt!=null&&(selected==0||selected==parts.length()))throw new IOException(BAD);
  r=CreativeProtocol.validate(r);for(int i=0;i<parts.length();i++){
   JSONObject a=new JSONObject(old.getJSONArray("parts").getJSONObject(i).toString()),b=new JSONObject(r.getJSONArray("parts").getJSONObject(i).toString());a.remove("material");b.remove("material");if(!SketchEdit059.same(a,b))throw new IOException(BAD);}
  Converted out=new Converted();out.recipe=r;out.selected=selected;return out;
 }
 static byte[] audit(byte[] archive,JSONObject recipe)throws Exception{
  Map<String,byte[]> entries=new HashMap<>();
  try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(archive))){ZipEntry e;while((e=z.getNextEntry())!=null){String n=e.getName();if(!Arrays.asList("model.glb","preview.png","recipe.json","report.json").contains(n)||entries.containsKey(n))throw new IOException(BAD);entries.put(n,ArtifactPhoto.readBounded(z,n.equals("model.glb")?SketchGlb060.CAP:n.equals("preview.png")?6*1024*1024:65536));}}
  if(entries.size()!=4)throw new IOException(BAD);byte[] glb=entries.get("model.glb");ByteBuffer h=ByteBuffer.wrap(glb).order(ByteOrder.LITTLE_ENDIAN);int n=h.getInt(12);
  JSONObject doc=new JSONObject(new String(glb,20,n,StandardCharsets.UTF_8));byte[] bin=Arrays.copyOfRange(glb,28+n,glb.length);
  Map<String,JSONObject> parts=new HashMap<>(),mats=new HashMap<>();Map<String,byte[]> expected=new HashMap<>();
  JSONArray p=recipe.getJSONArray("parts"),ms=recipe.getJSONArray("materials");for(int i=0;i<p.length();i++){JSONObject x=p.getJSONObject(i);parts.put(x.getString("name"),x);}
  for(int i=0;i<ms.length();i++){JSONObject x=ms.getJSONObject(i);String id=x.getString("id");mats.put(id,x);expected.put(id,SketchGlb060.texture(x));}
  JSONObject rows=new JSONObject();JSONArray nodes=doc.getJSONArray("nodes");
  for(int i=0;i<nodes.length();i++){
   JSONObject node=nodes.getJSONObject(i);String name=node.getString("name"),id=parts.get(name).getString("material");
   JSONObject prim=doc.getJSONArray("meshes").getJSONObject(node.getInt("mesh")).getJSONArray("primitives").getJSONObject(0),mat=doc.getJSONArray("materials").getJSONObject(prim.getInt("material")),pbr=mat.getJSONObject("pbrMetallicRoughness"),m=mats.get(id);
   if(!mat.getString("name").equals(id)||pbr.getDouble("metallicFactor")!=m.getDouble("metallic")||pbr.getDouble("roughnessFactor")!=m.getDouble("roughness"))throw new IOException(BAD);
   JSONObject image=doc.getJSONArray("images").getJSONObject(doc.getJSONArray("textures").getJSONObject(pbr.getJSONObject("baseColorTexture").getInt("index")).getInt("source")),view=doc.getJSONArray("bufferViews").getJSONObject(image.getInt("bufferView"));
   int off=view.getInt("byteOffset"),size=view.getInt("byteLength");byte[] blob=Arrays.copyOfRange(bin,off,off+size);if(!Arrays.equals(blob,expected.get(id)))throw new IOException(BAD);
   rows.put(name,new JSONObject().put("surface",m.getString("texture")).put("texture_sha256",ArtifactPhoto.sha(blob)).put("metallic",m.getDouble("metallic")).put("roughness",m.getDouble("roughness")));
  }
  if(rows.length()!=parts.size())throw new IOException(BAD);JSONObject report=new JSONObject(new String(entries.get("report.json"),StandardCharsets.UTF_8)).put("material_audit",rows).put("geometry_revision_only_material",true);
  entries.put("report.json",report.toString().getBytes(StandardCharsets.UTF_8));ByteArrayOutputStream out=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(out)){for(String name:Arrays.asList("model.glb","preview.png","recipe.json","report.json"))GlbFit062.zip(z,name,entries.get(name));}return out.toByteArray();
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  if(c.bad)throw new IOException(BAD);JSONObject source=null;String previous=null;
  if(c.size.isEmpty()&&before!=null&&"local_blender".equals(before.optString("kind"))){
   LocalBlender059.bytes(before);JSONObject old=before.getJSONObject("recipe");
   if(c.kind==null||c.kind.equals(old.optString("name"))){source=old;previous=LocalBlender059.revision(before);}
  }
  if(source==null){if(c.change||c.noun==null)throw new IOException(HOLD);source=TemplatePreset.parse("zrob model 3d "+c.noun+c.size);if(source==null)throw new IOException(BAD);}
  Converted cv=convert(source,c);JSONObject r=cv.recipe;int parts=r.getJSONArray("parts").length();
  String desc=c.alt==null?"Materiał: "+LABEL[surfaceIndex(c.surface)]+" we wszystkich "+parts+" częściach.":"Materiał główny: "+LABEL[surfaceIndex(c.surface)]+"; "+ROLE_LABEL[Arrays.asList(ROLE).indexOf(c.role)]+" ("+cv.selected+" części): "+LABEL[surfaceIndex(c.alt)]+".";
  if(previous!=null)desc+=" Zachowałem dokładne wymiary, kształty i położenie poprzedniego modelu.";
  else desc="Prosty model 3D "+TemplatePreset.sizeNote("zrob model 3d "+c.noun+c.size)+". "+desc;
  AbsoluteModel064.Result out=PresetLocal066.build(cache,r,desc);out.archive=audit(out.archive,r);if(out.archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException(BAD);
  if(previous!=null){if(!SketchEdit059.same(source,r))out.anchor.put("previous_sketch",previous);else LocalBlender059.copyLinks(before,out.anchor);}
  out.answer=desc+" Utworzyłem rzeczywisty GLB lokalnie, z osadzonymi proceduralnymi teksturami i sprawdzonym przypisaniem materiału do każdej części. Pobierz ZIP z modelem i edytowalną receptą. To szkic, nie fotorealistyczny render; nie potrzebujesz GitHuba ani folderu projektu.";return out;
 }
 static class Layout{JSONObject spec;String alt,role;JSONArray altColor;}
 static boolean geometrySame(JSONObject a,JSONObject b)throws Exception{
  JSONArray x=a.getJSONArray("parts"),y=b.getJSONArray("parts");if(x.length()!=y.length())return false;
  for(int i=0;i<x.length();i++){JSONObject p=new JSONObject(x.getJSONObject(i).toString()),q=new JSONObject(y.getJSONObject(i).toString());p.remove("material");q.remove("material");if(!SketchEdit059.same(p,q))return false;}return true;
 }
 static Layout recoverLayout(JSONObject source){
  try{
   JSONObject r=CreativeProtocol.validate(source);String kind=r.getString("name");if(!Arrays.asList(CreativeTemplates.KINDS).contains(kind))return null;
   JSONArray mats=r.getJSONArray("materials"),parts=r.getJSONArray("parts");if(mats.length()<1||mats.length()>2)return null;
   for(int i=0;i<mats.length();i++){JSONObject m=mats.getJSONObject(i);if(!SketchEdit059.same(m,makeMaterial(m.getString("texture"),m.getJSONArray("color"))))return null;}
   JSONObject first=mats.getJSONObject(0),second=mats.length()==2?mats.getJSONObject(1):null;
   Layout layout=new Layout();layout.alt=second==null?null:second.getString("texture");layout.altColor=second==null?null:second.getJSONArray("color");
   JSONObject spec=new JSONObject().put("kind",kind).put("surface",first.getString("texture")).put("primary_color",first.getJSONArray("color")).put("secondary_color",second==null?GlbFit062.array(new double[]{.18,.19,.20}):layout.altColor);
   String[] fields={"width","depth","height"};
   for(int axis=0;axis<3;axis++){double low=Double.POSITIVE_INFINITY,high=Double.NEGATIVE_INFINITY;for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);double center=p.getJSONArray("position").getDouble(axis),half=p.getJSONArray("size").getDouble(axis)/2;low=Math.min(low,center-half);high=Math.max(high,center+half);}spec.put(fields[axis],Math.rint((high-low)*1e9)/1e9);}
   if(!geometrySame(CreativeTemplates.expand(spec),r))return null;
   if(second!=null){Set<String> selected=new HashSet<>();for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);if(p.getString("material").equals(second.getString("id")))selected.add(p.getString("name"));}
    for(String role:ROLE){Set<String> expected=new HashSet<>();for(int i=0;i<parts.length();i++){String name=parts.getJSONObject(i).getString("name");if(roleMatch(kind,name,role))expected.add(name);}if(expected.equals(selected)){layout.role=role;break;}}
    if(layout.role==null)return null;}
   layout.spec=spec;return layout;
  }catch(Exception e){return null;}
 }
 static JSONObject expandSpec(JSONObject source,JSONObject spec)throws Exception{
  Layout layout=recoverLayout(source);JSONObject r=CreativeTemplates.expand(spec);if(layout==null)return r;
  String primary=spec.getString("surface"),alt=primary.equals(layout.alt)?null:layout.alt;JSONArray mats=new JSONArray().put(makeMaterial(primary,spec.getJSONArray("primary_color")));if(alt!=null)mats.put(makeMaterial(alt,layout.altColor));r.put("materials",mats);
  JSONArray parts=r.getJSONArray("parts");for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);p.put("material","surface_"+(alt!=null&&roleMatch(r.getString("name"),p.getString("name"),layout.role)?alt:primary));}return CreativeProtocol.validate(r);
 }

}
