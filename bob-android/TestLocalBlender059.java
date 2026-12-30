package pl.localagent.ai;

import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;

public final class TestLocalBlender059 {
    static void ensure(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args) throws Exception {
        for(String suffix:new String[]{" lokalnie"," offline"," bez GitHuba"," bez chmury"," nie wysyłaj"}) {
            String cmd="Wymodeluj drewnianą ławkę 130x60x80 cm"+suffix;
            ensure(CreativeIntent.localOnly(cmd));
            JSONObject recipe=TemplatePreset.parse(cmd);
            ensure(recipe!=null);
            JSONObject snapshot=LocalBlender059.snapshot(recipe);
            recipe.put("name","changed");
            byte[] data=LocalBlender059.bytes(snapshot);
            JSONObject saved=new JSONObject(new String(data,StandardCharsets.UTF_8));
            ensure(CreativeProtocol.validate(saved).getString("name").equals("bench"));
            ByteArrayOutputStream sink=new ByteArrayOutputStream();
            ensure(VerifiedSave049.writeVerified(data,()->sink,sink::toByteArray));
            ensure(!VerifiedSave049.writeVerified(data,ByteArrayOutputStream::new,()->new byte[0]));
            snapshot.getJSONObject("recipe").put("extra","not a model field");
            boolean refused=false;
            try{LocalBlender059.bytes(snapshot);}catch(Exception e){refused=true;}
            ensure(refused);
        }
        ensure(!CreativeIntent.localOnly("Zrób model 3D stołu"));
        System.out.println("PASS: local-only Blender routing, JSON snapshot, readback and mutation refusal");
    }
}
