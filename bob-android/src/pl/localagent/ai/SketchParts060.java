package pl.localagent.ai;
import java.io.File;
import java.util.Locale;
import java.util.regex.*;
import org.json.*;

final class SketchParts060 {
    static final String HELP="Podaj bryłę, nazwę i wymiary, np. „Zbuduj szkic 3D z bryły box podstawa 18x18x2 cm”. Potem „Dodaj do szkicu 3D walec slupek 3x3x25 cm na części podstawa”.";
    static final String BAD="Nie zmieniłem szkicu: sprawdź nazwę, wymiary i płaską część pod spodem; nie dodaję przenikających brył.";
    static final String NUM="([0-9]{1,5}(?:[.,][0-9]{1,3})?)";
    static final String PART="(box|prostopadloscian|walec|kula|stozek) ([a-z0-9_-]{1,36}) (?:o wymiarach )?"+NUM+"\\s*[x×]\\s*"+NUM+"\\s*[x×]\\s*"+NUM+"\\s*(mm|cm|m)";
    static final Pattern START=Pattern.compile("zbuduj szkic 3d z bryly "+PART);
    static final Pattern ADD=Pattern.compile("dodaj do szkicu 3d "+PART+" na czesci ([a-z0-9_-]{1,36})");
    static String[] request(String text) {
        String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
        Matcher m=START.matcher(t);String mode="new";
        if(!m.matches()){m=ADD.matcher(t);mode="add";}
        if(m.matches()){String[] a=new String[m.groupCount()+1];a[0]=mode;for(int i=1;i<a.length;i++)a[i]=m.group(i);return a;}
        if(t.startsWith("zbuduj szkic 3d z bryly")||t.startsWith("dodaj do szkicu 3d"))return new String[]{"help"};
        return null;
    }
    static String shape(String s){switch(s){case "walec":return "cylinder";case "kula":return "sphere";case "stozek":return "cone";default:return "box";}}
    static boolean rotated(JSONObject p)throws Exception{for(int j=0;j<3;j++)if(Math.abs(p.getJSONArray("rotation").getDouble(j))>1e-8)return true;return false;}
    static double[][] bounds(JSONObject p)throws Exception{
        JSONArray s=p.getJSONArray("size"),pos=p.getJSONArray("position");double[][] b=new double[3][2];
        double sum=0;for(int j=0;j<3;j++)sum+=Math.pow(s.getDouble(j),2);
        boolean rot=rotated(p);
        for(int j=0;j<3;j++){double h=rot?Math.sqrt(sum)/2:s.getDouble(j)/2;double x=pos.getDouble(j);b[j]=new double[]{x-h,x+h};}
        return b;
    }
    static JSONObject build(String[] c,JSONObject recipe)throws Exception{
        double[] s=new double[3];double divisor=c[6].equals("mm")?1000:c[6].equals("cm")?100:1;
        for(int j=0;j<3;j++){s[j]=Double.parseDouble(c[3+j].replace(',','.'))/divisor;if(s[j]<.015||s[j]>4)throw new IllegalArgumentException(BAD);}
        JSONObject result;String material="bazowy";double x=0,y=0,z=s[2]/2;
        if(c[0].equals("new")){
            JSONObject mat=new JSONObject().put("id","bazowy").put("color",new JSONArray().put(.35).put(.35).put(.35)).put("roughness",.65).put("metallic",0).put("texture","solid");
            result=new JSONObject().put("name","wlasny_szkic").put("materials",new JSONArray().put(mat)).put("parts",new JSONArray());
        }else{
            result=new JSONObject(CreativeProtocol.validate(recipe).toString());JSONArray parts=result.getJSONArray("parts");JSONObject base=null;
            for(int i=0;i<parts.length();i++){JSONObject p=parts.getJSONObject(i);String n=p.getString("name").toLowerCase(Locale.ROOT);if(n.equals(c[2]))throw new IllegalArgumentException(BAD);if(n.equals(c[7])){if(base!=null)throw new IllegalArgumentException(BAD);base=p;}}
            if(base==null||!(base.getString("shape").equals("box")||base.getString("shape").equals("cylinder"))||rotated(base))throw new IllegalArgumentException(BAD);
            JSONArray pos=base.getJSONArray("position");x=pos.getDouble(0);y=pos.getDouble(1);z=pos.getDouble(2)+(base.getJSONArray("size").getDouble(2)+s[2])/2;material=base.getString("material");
        }
        JSONObject part=new JSONObject().put("name",c[2]).put("shape",shape(c[1])).put("position",new JSONArray().put(x).put(y).put(z)).put("size",new JSONArray().put(s[0]).put(s[1]).put(s[2])).put("rotation",new JSONArray().put(0).put(0).put(0)).put("material",material).put("bevel",0);
        JSONArray parts=result.getJSONArray("parts");double[][] b=bounds(part);
        for(int i=0;i<parts.length();i++){double[][] a=bounds(parts.getJSONObject(i));boolean overlap=true;for(int j=0;j<3;j++)if(Math.min(a[j][1],b[j][1])-Math.max(a[j][0],b[j][0])<=1e-8)overlap=false;if(overlap)throw new IllegalArgumentException(BAD);}
        parts.put(part);return CreativeProtocol.validate(result);
    }
    static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
        if(c[0].equals("help"))return new SketchPreview059.Result(HELP,null,null);
        try{
            JSONObject old=SketchPreview059.latest(history),source=null;String previous=null;
            if(c[0].equals("add")){if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);LocalBlender059.bytes(old);source=CreativeProtocol.validate(old.getJSONObject("recipe"));previous=LocalBlender059.revision(old);}
            JSONObject recipe=build(c,source);
            JSONArray parts=recipe.getJSONArray("parts");StringBuilder names=new StringBuilder();for(int i=0;i<parts.length();i++){if(i>0)names.append(", ");names.append(parts.getJSONObject(i).getString("name"));}
            SketchPreview059.Result result=SketchPreview059.present(previews,recipe,"studio","Nowy szkic z brył, bez gotowego szablonu. Części: "+names+". To przybliżony podgląd; poprzednie wersje pozostają bez zmian. Możesz dodać następną bryłę na płaskiej części.");
            if(result.anchor!=null&&previous!=null)result.anchor.put("previous_sketch",previous);
            return result;
        }catch(Exception e){return new SketchPreview059.Result(BAD,null,null);}
    }
}
