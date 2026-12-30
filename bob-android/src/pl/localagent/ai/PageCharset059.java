package pl.localagent.ai;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.Charset;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Element;

/** Only explicitly supported encodings. Never copy response bytes into error messages. */
final class PageCharset059 {
    static final class Invalid extends IOException {
        Invalid() { super("Nie potwierdziłem kodowania tekstu strony."); }
    }

    private static final Pattern CONTROLS = Pattern.compile("[\\x00-\\x08\\x0b\\x0e-\\x1f\\x7f-\\x9f]");

    private static String name(String raw) throws Invalid {
        switch (raw.trim().toLowerCase(Locale.ROOT)) {
            case "utf-8": case "utf8": return "UTF-8";
            case "ascii": case "us-ascii": return "US-ASCII";
            case "windows-1250": case "cp1250": return "windows-1250";
            case "windows-1252": case "cp1252": return "windows-1252";
            case "iso-8859-2": case "iso8859-2": case "latin2": return "ISO-8859-2";
            case "iso-8859-1": case "iso8859-1": case "latin1": return "ISO-8859-1";
            default: throw new Invalid();
        }
    }

    private static String declared(String type) throws Invalid {
        if (type.length() > 16384 || type.indexOf(',') >= 0) throw new Invalid();
        String[] parts = type.split(";");
        String encoding = null;
        for (int i = 1; i < parts.length; i++) {
            String[] pair = parts[i].split("=", 2);
            if (!"charset".equalsIgnoreCase(pair[0].trim())) continue;
            if (pair.length != 2 || encoding != null) throw new Invalid();
            String label = pair[1].trim();
            if (label.length() >= 2 && "\"'".indexOf(label.charAt(0)) >= 0
                    && label.charAt(label.length()-1) == label.charAt(0))
                label = label.substring(1, label.length()-1);
            encoding = name(label);
        }
        return encoding;
    }

    private static String htmlCharset(byte[] raw, int start) throws Invalid {
        // At most the first KiB, never a second parse of the full document.
        String prefix = new String(raw, start, Math.min(1024, raw.length)-start, StandardCharsets.ISO_8859_1);
        if (!prefix.toLowerCase(Locale.ROOT).contains("charset")) return null;
        Set<String> names = new HashSet<>();
        for (Element el : Jsoup.parse(prefix).head().children()) {
            if (!el.normalName().equals("meta")) continue;
            if (el.hasAttr("charset")) names.add(name(el.attr("charset")));
            if ("content-type".equalsIgnoreCase(el.attr("http-equiv").trim())) {
                String encoding = declared(el.attr("content"));
                if (encoding != null) names.add(encoding);
            }
        }
        if (names.size() > 1) throw new Invalid();
        return names.isEmpty() ? null : names.iterator().next();
    }

    static String decode(byte[] raw, String type) throws Invalid {
        String encoding = declared(type);
        boolean bom = raw.length >= 3 && raw[0] == (byte)0xef && raw[1] == (byte)0xbb && raw[2] == (byte)0xbf;
        int start = bom ? 3 : 0;
        if ("text/html".equalsIgnoreCase(type.split(";",2)[0].trim())) {
            String meta = htmlCharset(raw, start);
            if (encoding != null && meta != null && !encoding.equals(meta)) throw new Invalid();
            if (encoding == null) encoding = meta;
        }
        if (bom && encoding != null && !encoding.equals("UTF-8")) throw new Invalid();
        try {
            Charset cs = encoding == null ? StandardCharsets.UTF_8 : Charset.forName(encoding);
            String text = cs.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
                .onUnmappableCharacter(CodingErrorAction.REPORT)
                .decode(ByteBuffer.wrap(raw, start, raw.length-start)).toString();
            if (CONTROLS.matcher(text).find()) throw new Invalid();
            return text;
        } catch (CharacterCodingException | IllegalArgumentException unsupported) {
            throw new Invalid();
        }
    }
}
