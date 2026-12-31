package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class PartMaterial069{
 static final String BAD="Nie zmieniłem materiału wybranej części. Wskaż bieżący własny model z opisu, dokładną nazwę części lub grupy i jeden materiał albo kolor. Nie zmieniam reszty modelu ani nie wybieram przypadkowego wcześniejszego szkicu.";
 static final Pattern P=Pattern.compile("(?:zmien|przerob|ustaw) (?:(material|kolor) (?:czesci|elementu|grupy)|tylko) ([a-z0-9_-]{1,32}) na ([a-z0-9#]+)(?:,? zachowaj reszte|,? bez zmiany reszty|,? bez zmiany wymiarow)?");
 static final Map<String,String> ALIASES=NaturalComposition066.map("nogi","noga","polke","polka","polki","polka","blatu","blat","platforme","platforma","podstawe","podstawa","podstawy","podstawa","plyte","plyta","deske","deska","belke","belka","bokow","boki","wsporniki","wspornik");
 static class Cmd{String name,surface,hex;boolean bad;}
 static Cmd request(String text){String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=P.matcher(t);if(!m.matches())return null;Cmd c=new Cmd();c.name=m.group(2);String mode=m.group(1),word=m.group(3);c.surface=ModelMaterial067.material(word);if(word.matches("#[a-f0-9]{6}"))c.hex=word.substring(1);else try{c.hex=RelationalModel065.color(word);}catch(Exception ignored){}
  if("kolor".equals(mode))c.surface=null;else if("material".equals(mode))c.hex=null;c.bad=c.surface==null&&c.hex==null;return c;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static JSONObject copy(JSONObject o)throws Exception{return new JSONObject(o.toString());}
 static JSONObject values(JSONObject o)throws Exception{JSONObject n=copy(o);n.remove("id");return n;}
 static Set<String> find(JSONArray parts,String name)throws Exception{
  Set<String> exact=new TreeSet<>(),prefix=new TreeSet<>();TreeSet<Integer> ids=new TreeSet<>();Pattern p=Pattern.compile(Pattern.quote(name)+"_([1-9][0-9]?)");
  for(int i=0;i<parts.length();i++){String n=parts.getJSONObject(i).getString("name");if(n.equals(name))exact.add(n);Matcher m=p.matcher(n);if(m.matches()){prefix.add(n);ids.add(Integer.parseInt(m.group(1)));}}
  need(exact.isEmpty()||prefix.isEmpty());if(!prefix.isEmpty()){need(ids.size()>=2);int i=1;for(int n:ids)need(n==i++);}return exact.isEmpty()?prefix:exact;
 }
 static double linear(String hex){double v=Integer.parseInt(hex,16)/255.;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);}
 static class Converted{JSONObject recipe;Set<String> selected,changed;}
 static Converted convert(JSONObject source,Cmd c)throws Exception{
  need(c!=null&&!c.bad);JSONObject r=CreativeProtocol.validate(source),old=copy(r);JSONArray parts=r.getJSONArray("parts"),ms=r.getJSONArray("materials");need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&parts.length()>=2&&parts.length()<=40);
  Set<String> selected=find(parts,c.name);if(selected.isEmpty())selected=find(parts,ALIASES.getOrDefault(c.name,c.name));need(!selected.isEmpty()&&selected.size()<parts.length());Set<String> changed=new TreeSet<>();Map<String,JSONObject> mats=new LinkedHashMap<>();
  for(int i=0;i<ms.length();i++){JSONObject m=ms.getJSONObject(i);mats.put(m.getString("id"),m);}
  for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);String name=p.getString("name");if(!selected.contains(name))continue;JSONObject origin=mats.get(p.getString("material")),nw=copy(origin);
   if(c.surface!=null&&!c.surface.equals(origin.getString("texture"))){int si=ModelMaterial067.surfaceIndex(c.surface);need(si>=0);nw.put("texture",c.surface).put("color",GlbFit062.array(ModelMaterial067.RGB[si])).put("metallic",c.surface.equals("metal")?.65:0.).put("roughness",c.surface.equals("metal")?.4:.72);}
   if(c.hex!=null)nw.put("color",new JSONArray().put(linear(c.hex.substring(0,2))).put(linear(c.hex.substring(2,4))).put(linear(c.hex.substring(4,6))));
   if(SketchEdit059.same(values(nw),values(origin)))continue;String id=null;for(JSONObject m:mats.values())if(SketchEdit059.same(values(m),values(nw))){id=m.getString("id");break;}
   if(id==null){Set<String> lower=new HashSet<>();for(String k:mats.keySet())lower.add(k.toLowerCase(Locale.ROOT));int j=1;while(lower.contains("local_edit_"+j))j++;id="local_edit_"+j;nw.put("id",id);mats.put(id,nw);}
   p.put("material",id);changed.add(name);
  }
  need(!changed.isEmpty());Set<String> used=new HashSet<>();for(int i=0;i<parts.length();i++)used.add(parts.getJSONObject(i).getString("material"));JSONArray next=new JSONArray();for(Map.Entry<String,JSONObject> e:mats.entrySet())if(used.contains(e.getKey()))next.put(e.getValue());r.put("materials",next);r=CreativeProtocol.validate(r);
  Map<String,JSONObject> beforeMat=new HashMap<>(),afterMat=new HashMap<>();JSONArray om=old.getJSONArray("materials"),nm=r.getJSONArray("materials");for(int i=0;i<om.length();i++)beforeMat.put(om.getJSONObject(i).getString("id"),om.getJSONObject(i));for(int i=0;i<nm.length();i++)afterMat.put(nm.getJSONObject(i).getString("id"),nm.getJSONObject(i));JSONArray oldp=old.getJSONArray("parts"),newp=r.getJSONArray("parts");need(oldp.length()==newp.length());
  for(int i=0;i<oldp.length();i++){JSONObject a=oldp.getJSONObject(i),b=newp.getJSONObject(i),a1=copy(a),b1=copy(b);a1.remove("material");b1.remove("material");need(SketchEdit059.same(a1,b1));if(!selected.contains(a.getString("name")))need(SketchEdit059.same(a,b)&&SketchEdit059.same(beforeMat.get(a.getString("material")),afterMat.get(b.getString("material"))));}
  Converted result=new Converted();result.recipe=r;result.selected=selected;result.changed=changed;return result;
 }
 static class Sig{Map<String,JSONObject> parts=new HashMap<>();JSONObject report;}
 static Sig signature(File cache,byte[] blob,JSONObject recipe)throws Exception{
  Map<String,byte[]> entries=SceneHostCompiler068.archive(blob,false);byte[] raw=entries.get("model.glb");SceneRender066.scene(cache,raw);PngAlpha056.decode(entries.get("preview.png"));int n=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN).getInt(12);
  JSONObject doc=new JSONObject(new String(raw,20,n,StandardCharsets.UTF_8));byte[] bin=Arrays.copyOfRange(raw,28+n,raw.length);JSONArray nodes=doc.getJSONArray("nodes"),parts=recipe.getJSONArray("parts"),materials=recipe.getJSONArray("materials");Map<String,JSONObject> rp=new HashMap<>(),rm=new HashMap<>();
  for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);rp.put(p.getString("name"),p);}for(int i=0;i<materials.length();i++){JSONObject m=materials.getJSONObject(i);rm.put(m.getString("id"),m);}
  Sig s=new Sig();s.report=new JSONObject(new String(entries.get("report.json"),StandardCharsets.UTF_8));
  for(int i=0;i<nodes.length();i++){JSONObject node=nodes.getJSONObject(i);String name=node.getString("name");JSONObject p=rp.get(name),m=rm.get(p.getString("material")),prim=doc.getJSONArray("meshes").getJSONObject(node.getInt("mesh")).getJSONArray("primitives").getJSONObject(0),mat=doc.getJSONArray("materials").getJSONObject(prim.getInt("material")),pbr=mat.getJSONObject("pbrMetallicRoughness");need(mat.getString("name").equals(m.getString("id"))&&Math.abs(pbr.getDouble("metallicFactor")-m.getDouble("metallic"))<1e-8&&Math.abs(pbr.getDouble("roughnessFactor")-m.getDouble("roughness"))<1e-8);
   JSONObject attrs=new JSONObject();String[] keys={"POSITION","NORMAL","TEXCOORD_0"};int[] width={12,12,8};for(int k=0;k<3;k++){
    JSONObject a=doc.getJSONArray("accessors").getJSONObject(prim.getJSONObject("attributes").getInt(keys[k])),v=doc.getJSONArray("bufferViews").getJSONObject(a.getInt("bufferView"));int start=v.optInt("byteOffset",0)+a.optInt("byteOffset",0),stride=v.getInt("byteStride"),count=a.getInt("count");need(start>=0&&stride>=width[k]&&count>=3&&(long)start+(long)(count-1)*stride+width[k]<=bin.length);
    ByteArrayOutputStream bytes=new ByteArrayOutputStream();for(int j=0;j<count;j++)bytes.write(bin,start+j*stride,width[k]);attrs.put(keys[k],ArtifactPhoto.sha(bytes.toByteArray()));
   }
   Object image=JSONObject.NULL;JSONArray color=pbr.getJSONArray("baseColorFactor");String surface=m.getString("texture");
   if(!surface.equals("solid")){JSONObject im=doc.getJSONArray("images").getJSONObject(doc.getJSONArray("textures").getJSONObject(pbr.getJSONObject("baseColorTexture").getInt("index")).getInt("source"));JSONObject view=doc.getJSONArray("bufferViews").getJSONObject(im.getInt("bufferView"));int off=view.getInt("byteOffset"),len=view.getInt("byteLength");need(off>=0&&len>0&&(long)off+len<=bin.length);byte[] bb=Arrays.copyOfRange(bin,off,off+len);need(Arrays.equals(bb,SketchGlb060.texture(m)));image=ArtifactPhoto.sha(bb);for(int k=0;k<4;k++)need(color.getDouble(k)==1);}
   else{need(!pbr.has("baseColorTexture"));for(int k=0;k<4;k++)need(Math.abs(color.getDouble(k)-(k<3?m.getJSONArray("color").getDouble(k):1))<1e-7);}
   // Texture index is an array location; material appearance uses image digest instead.
   JSONObject appearance=copy(pbr);appearance.remove("baseColorTexture");s.parts.put(name,new JSONObject().put("attrs",attrs).put("pbr",appearance).put("image",image).put("surface",surface));
  }need(s.parts.keySet().equals(rp.keySet()));return s;
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind"))&&!c.bad);LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);JSONObject old=CreativeProtocol.validate(before.getJSONObject("recipe"));Converted changed=convert(old,c);
  AbsoluteModel064.Result orig=AbsoluteModel064.pack(cache,old),out=AbsoluteModel064.pack(cache,changed.recipe);Sig a=signature(cache,orig.archive,old),b=signature(cache,out.archive,changed.recipe);need(SketchEdit059.same(a.report.get("dimensions_m"),b.report.get("dimensions_m"))&&a.report.getInt("triangles")==b.report.getInt("triangles"));
  for(String name:a.parts.keySet()){JSONObject x=a.parts.get(name),y=b.parts.get(name),ax=x.getJSONObject("attrs"),ay=y.getJSONObject("attrs");for(String k:new String[]{"POSITION","NORMAL"})need(ax.getString(k).equals(ay.getString(k)));if(!changed.changed.contains(name))need(SketchEdit059.same(x,y));else if(x.getString("surface").equals(y.getString("surface")))need(ax.getString("TEXCOORD_0").equals(ay.getString("TEXCOORD_0")));}
  JSONArray sel=new JSONArray(),ch=new JSONArray();for(String n:changed.selected)sel.put(n);for(String n:changed.changed)ch.put(n);
  out.anchor.put("previous_sketch",previous).put("part_material069",new JSONObject().put("source_revision",previous).put("selected",sel).put("changed",ch).put("artifact_sha256",ArtifactPhoto.sha(out.archive)).put("model_invoked",false));
  out.answer="Zmieniłem materiał lub kolor tylko wskazanych części: "+String.join(", ",changed.changed)+". Zachowałem dokładne pozycje, kształty i normalne wszystkich części oraz materiały, tekstury i UV pozostałych. Przy zmianie rodzaju materiału dopasowałem skalę jego proceduralnej tekstury. Rzeczywisty GLB i edytowalna recepta w ZIP. Oryginał bez zmian.";return out;
 }
}
