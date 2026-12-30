package pl.localagent.ai;

import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONObject;

/** Accept data-only Blender recipes. The caller opens the named file inside the selected project. */
final class RecipeImport059 {
    static final Pattern COMMAND = Pattern.compile(
            "(?iu)(?:wczytaj|zaimportuj|otw[óo]rz)\\s+(?:mi\\s+)?(?:lokalnie\\s+)?"
                    + "(?:recept[ęe]\\s+(?:3d|blendera)|szkic\\s+3d)(?:\\s+z\\s+(?:pliku|projektu))?(?:\\s+(.*))?");
    static final Pattern PART = Pattern.compile("(?iu)[a-z0-9ąćęłńóśźż_() .-]+");
    static final String HELP = "Podaj plik JSON w wybranym projekcie, np. „Wczytaj receptę 3D z pliku recipe.json”.";
    static final String INVALID = "Nie wczytałem recepty 3D. Sprawdź plik JSON w projekcie. "
            + "Obsługuję UTF-8 do 64 KiB, do 8 materiałów i do 40 części, bez powtórzonych pól.";

    static String request(String text) {
        return request(text, COMMAND);
    }

    static String request(String text, Pattern command) {
        Matcher match = command.matcher(text.trim());
        if (!match.matches()) return null;
        String raw = match.group(1)==null ? "" : match.group(1).trim().replaceFirst("(?<![?!])[?!]+$","");
        if (raw.endsWith(".")) raw = raw.substring(0, raw.length()-1);
        if (raw.length()>=2) {
            String quotes = raw.substring(0,1)+raw.substring(raw.length()-1);
            if ("\"\"".equals(quotes) || "„”".equals(quotes) || "''".equals(quotes))
                raw = raw.substring(1,raw.length()-1);
        }
        return raw;
    }

    static boolean validPath(String raw) {
        if (raw.length()>160 || !raw.toLowerCase(Locale.ROOT).endsWith(".json")) return false;
        String[] parts = raw.split("/",-1);
        if (parts.length>8) return false;
        for (String part : parts) {
            if (!PART.matcher(part).matches() || part.startsWith(".") || part.startsWith(" ")
                    || part.endsWith(".") || part.endsWith(" ")) return false;
        }
        return true;
    }

    static JSONObject readData(InputStream stream, int cap) throws Exception {
        if (stream==null) throw new IOException("Brak odczytu recepty.");
        byte[] raw = ArtifactPhoto.readBounded(stream, cap);
        String text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();
        if (text.startsWith("\ufeff")) text = text.substring(1);
        JsonFormat052.validate(text);
        return new JSONObject(text);
    }

    static JSONObject read(InputStream stream) throws Exception {
        return CreativeProtocol.validate(readData(stream, LocalBlender059.CAP));
    }

    static String describe(JSONObject recipe) throws Exception {
        int count = recipe.getJSONArray("materials").length();
        return "Wczytałem lokalną receptę 3D. Model składa się z "+recipe.getJSONArray("parts").length()
                +" części i korzysta z "+count+(count==1?" materiału.":" materiałów.")
                +" Możesz zapisać sprawdzoną receptę JSON do Blendera na komputerze.";
    }
}
