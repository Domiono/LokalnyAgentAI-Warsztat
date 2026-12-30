"""Install three synthetic HTTPS responses in a disposable QA checkout only.

Run from bob-android with BOB_TEST_ONLY=1 and --test-only. Never invoke from
a release workflow. The app still executes its normal parsing, research,
citation, history and UI paths. No user-provided data is inserted.
"""
import os
from pathlib import Path
import sys


def main():
    if os.environ.get("BOB_TEST_ONLY") != "1" or sys.argv[1:] != ["--test-only"]:
        raise SystemExit("QA only. Requires BOB_TEST_ONLY=1 and --test-only.")
    if Path.cwd().resolve() != Path(__file__).resolve().parent:
        raise SystemExit("Run in a disposable bob-android test checkout.")
    path = Path("src/pl/localagent/ai/PublicWeb.java")
    if path.is_symlink() or Path.cwd().resolve() not in path.resolve().parents:
        raise SystemExit("Expected the test checkout's PublicWeb.java.")
    source = path.read_text(encoding="utf-8")
    start = '    static Page readPage(String address)throws Exception{'
    marker = "// QA RESEARCH 059 ONLY"
    if source.count(start) != 1 or marker in source:
        raise SystemExit("Unexpected or already changed public reader.")
    stub = '''
        // QA RESEARCH 059 ONLY
        if ("https://example.org/bob-a".equals(address)
                || "https://example.org/bob-b".equals(address)
                || "https://example.org/bob-c".equals(address)) {
            validate(new URI(address));
            String amount = address.endsWith("-b") ? "8 GB" : "4 GB";
            String title = address.endsWith("-a") ? "" : "<title>QA RAM</title>";
            return extractPage(address, title
                + "<p hidden>Program wymaga co najmniej 99 GB wolnej pamięci RAM.</p>"
                + "<p>Program wymaga co najmniej " + amount + " wolnej pamięci RAM.</p>");
        }'''
    path.write_text(source.replace(start, start + stub), encoding="utf-8")
    print("QA only: 3 exact example.org page fixtures installed.")


if __name__ == "__main__":
    main()
