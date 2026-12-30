package pl.localagent.ai;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InterruptedIOException;
import java.util.Arrays;
import java.util.regex.Pattern;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;
import org.json.JSONArray;
import org.json.JSONObject;

/** Pair an unmodified recipe.json with a separate, verified Material-PBR.zip for a local PC. */
final class PbrTransfer059 {
    static final int EXPORT=317;
    static final int CAP=3*1024*1024;
    private static final String[] FILES={"basecolor.png","normal.png","roughness.png","height.png","report.json"};
    private static final Pattern COMMAND=Pattern.compile(
            "przygotuj (?:mi )?(?:lokalny )?render (?:ostatniego )?szkicu 3d"
            +" z (?:(?:ostatnim )?materialem )?pbr(?: z pliku (.+))?");
    static final String BAD_MAPS="Nie potwierdziłem czterech map PBR. Potrzebuję pełnego archiwum Boba z raportem i zgodnymi brzegami.";
    static final String TOO_BIG="Do lokalnego renderu z PBR użyj map 256 lub 512 px. "
            +"Możesz wpisać „Zmień rozdzielczość ostatniego materiału PBR na 512”.";
    static final String SOLID="Pierwszy materiał tego szkicu nie ma wzoru. Najpierw wybierz powierzchnię z teksturą.";
    static final String REVIEW="Nie potwierdziłem powiązania map ze szkicem. Sprawdź bieżący szkic i materiał, "
            +"a następnie wpisz „Przygotuj render szkicu 3D z PBR”.";
    static final String ON_PC="Polecenie z plikiem ZIP wykonaj w Bobie na komputerze po wczytaniu recepty 3D. "
            +"Tutaj wpisz „Przygotuj render szkicu 3D z PBR”, aby zapisać osobno szkic i mapy.";

    static String request(String text) {
        return RecipeImport059.request(NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("(?<![ .!?])[ .!?]+$",""),COMMAND);
    }

    private static SketchPreview059.Result message(String answer) {
        return new SketchPreview059.Result(answer,null,null);
    }

    static SketchPreview059.Result prepare(JSONArray history,File root,File previews,String path) {
        if(!path.isEmpty())return message(ON_PC);
        JSONObject active=SketchPreview059.latest(history);
        if(active==null)return message(SketchPreview059.EMPTY);
        JSONObject draft;
        try {
            draft=LocalBlender059.snapshot(active.getJSONObject("recipe"));
            LocalBlender059.copyLinks(active,draft);
            JSONObject first=draft.getJSONObject("recipe").getJSONArray("materials").getJSONObject(0);
            if("solid".equals(first.getString("texture")))return message(SOLID);
        }catch(Exception invalid) {
            return message(SketchPreview059.INVALID);
        }
        try {
            PbrVerify054.Material material=PbrVerify054.readLatest(history,root,previews,true);
            if(material==null)return message(PbrVerify054.EMPTY);
            if(material.seams!=4)return message(BAD_MAPS);
            if(material.n>512)return message(TOO_BIG);
            SketchMap059.Surface surface=new SketchMap059.Surface(material);
            byte[] png=SketchRenderer059.render(draft.getJSONObject("recipe"),"studio",surface);
            JSONObject transfer=new JSONObject().put("id",material.id)
                    .put("recipe_sha256",ArtifactPhoto.sha(LocalBlender059.bytes(draft)))
                    .put("files",new JSONArray(Arrays.asList(material.fingerprints)));
            draft.put("pbr_transfer",transfer);
            String answer="Przygotowałem lokalny wariant 3D z materiałem PBR „"
                    +MaterialChat059.label(surface.kind)+"” "+material.n+" × "+material.n+". "
                    +"To podgląd pierwszej powierzchni. Zapisz JSON i ZIP do jednego projektu na komputerze. "
                    +"Wpisz tam „Wczytaj receptę 3D z pliku recipe.json”, a następnie "
                    +"„Przygotuj render szkicu 3D z PBR z pliku Material-PBR.zip”. "
                    +"Blender uruchomi się dopiero po potwierdzeniu na komputerze.";
            return new SketchPreview059.Result(answer,ChatMedia.save(previews,png),draft);
        }catch(InterruptedIOException stopped) {
            return message("Anulowano szkic.");
        }catch(Exception invalid) {
            return message(BAD_MAPS);
        }
    }

    static byte[] archive(JSONObject anchor,File root) throws Exception {
        // This link lives only in chat history. Neither exported file changes format.
        // Older unbound drafts can still export JSON and prepare a fresh pair.
        byte[] recipe=LocalBlender059.bytes(anchor);
        JSONObject transfer=anchor.optJSONObject("pbr_transfer");
        if(transfer==null||!ArtifactPhoto.sha(recipe).equals(transfer.opt("recipe_sha256")))
            throw new IOException(REVIEW);
        String id=transfer.getString("id");
        JSONArray sums=transfer.getJSONArray("files");
        if(!id.matches("[0-9a-f-]{36}")||sums.length()!=FILES.length)throw new IOException(BAD_MAPS);
        File dir=new File(root.getCanonicalFile(),id);
        if(!dir.isDirectory()||!dir.getCanonicalFile().equals(dir))throw new IOException(BAD_MAPS);
        ByteArrayOutputStream stored=new ByteArrayOutputStream();
        try(ZipOutputStream zip=new ZipOutputStream(stored)) {
            for(int i=0;i<FILES.length;i++) {
                if(Thread.currentThread().isInterrupted())throw new InterruptedIOException();
                byte[] raw=PbrVerify054.read(dir,FILES[i],i==4?65536:1024*1024);
                if(!ArtifactPhoto.sha(raw).equals(sums.opt(i)))throw new IOException(BAD_MAPS);
                zip.putNextEntry(new ZipEntry(FILES[i]));
                zip.write(raw);
                zip.closeEntry();
                if(stored.size()>CAP)throw new IOException(BAD_MAPS);
            }
        }
        if(stored.size()>CAP)throw new IOException(BAD_MAPS);
        return stored.toByteArray();
    }
}
