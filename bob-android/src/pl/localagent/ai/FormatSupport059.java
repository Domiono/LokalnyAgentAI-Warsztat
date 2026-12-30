package pl.localagent.ai;

import java.net.URI;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.regex.Pattern;

/** Only feed complete affirmative sentences to the existing GLB / glTF comparison. */
final class FormatSupport059 {
    private static final Pattern NEGATIVE = Pattern.compile(
        "\\b(?:no|not|never|cannot|neither|nor|without|unsupported|except|unless|"
        + "avoid|only|excluded?|excludes|missing|fails?|failed|deprecated|older|"
        + "instead|disabled?|disables|unable|(?:does|do|is|was|were|are|has|have|had|ca|wo|would|could|should|did)n['’]t)\\b|\\?");
    private static final Pattern TEXTURE = Pattern.compile("\\btextures?\\b");
    private static final Pattern PACKED = Pattern.compile("\\bsingle\\s+\\.glb\\s+(?:binary\\s+)?file\\b");
    private static final Pattern MESH = Pattern.compile("\\b(?:mesh(?:es)?|models?|geometry)\\b");
    private static final Pattern CONTAINS = Pattern.compile("\\b(?:packed|contains?|includes?|with)\\b");
    private static final Pattern EXTERNAL = Pattern.compile(
        "\\b(?:separate|along with|referenced|references|external|individual)\\b");
    private static final Pattern GLTF = Pattern.compile("\\bgltf\\b");
    private static final Pattern FILE = Pattern.compile("\\.gltf\\b");
    private static final Pattern BINARY = Pattern.compile("\\.bin\\b");
    private static final Pattern SEPARATELY = Pattern.compile("\\bseparately\\b");
    private static final Pattern EXPORT = Pattern.compile("\\bexport(?:ed|ing|s)?\\b");
    private static final Pattern OPTIONAL = Pattern.compile("\\b(?:can|may|supports?|optionally|possible)\\b");

    static List<String> proof(String url, List<String> rows) {
        String host = URI.create(url).getHost();
        boolean blender = "docs.blender.org".equalsIgnoreCase(host);
        if (!blender && !"docs.godotengine.org".equalsIgnoreCase(host)) return Collections.emptyList();
        String packed = null, separate = null, supported = null;
        for (int i = 0; i < Math.min(rows.size(), 324); ++i) {
            String row = rows.get(i);
            if (row == null || row.length() < 20 || row.length() > 1000) continue;
            for (String line : row.trim().split("(?<=[.!?])\\s+")) {
                if (line.length() < 20 || line.length() > 350
                        || ".!?".indexOf(line.charAt(line.length() - 1)) < 0) continue;
                String text = line.toLowerCase(Locale.ROOT);
                if (!TEXTURE.matcher(text).find()) continue;
                boolean main = blender && PACKED.matcher(text).find() && MESH.matcher(text).find()
                    && CONTAINS.matcher(text).find();
                boolean external = blender && FILE.matcher(text).find() && BINARY.matcher(text).find()
                    && EXTERNAL.matcher(text).find();
                boolean engine = !blender && GLTF.matcher(text).find() && SEPARATELY.matcher(text).find()
                    && EXPORT.matcher(text).find();
                if (!main && !external && !engine) continue;
                if (NEGATIVE.matcher(text).find()) return Collections.emptyList();
                if (main) {
                    if (packed == null) packed = line;
                } else if (external) {
                    if (separate == null) separate = line;
                } else if (OPTIONAL.matcher(text).find() && supported == null) {
                    supported = line;
                }
            }
        }
        if (blender && packed != null && separate != null) return Arrays.asList(packed, separate);
        if (!blender && supported != null) return Collections.singletonList(supported);
        return Collections.emptyList();
    }
}
