"""Install seven synthetic HTTPS responses in a disposable QA checkout only.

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
                || "https://example.org/bob-c".equals(address)
                || "https://example.org/bob-retry".equals(address)
                || "https://example.org/bob-offline-a".equals(address)
                || "https://example.org/bob-offline-b".equals(address)
                || "https://example.org/bob-stop".equals(address)) {
            validate(new URI(address));
            if (address.contains("-offline-")) throw new UnknownHostException("Synthetic outage");
            int retry = address.endsWith("-retry") ? QA_RETRY.incrementAndGet() : 0;
            if (retry == 2) throw new EOFException("Synthetic interrupted body");
            if (retry > 4) throw new AssertionError("Unexpected refresh");
            // Hold the first comparison or the second refresh long enough for
            // an emulator accessibility dump. The next explicit retry succeeds.
            if ((address.endsWith("-stop") && QA_STOP_ONCE.compareAndSet(false,true)) || retry == 3) {
                for (int i=0; i<30; ++i) {
                    Thread.sleep(1000);
                    ResearchStop059.check();
                }
            }
            String amount = address.endsWith("-stop") ? "6 GB" : (address.endsWith("-b") ? "8 GB" : "4 GB");
            if (retry != 0) amount = retry == 4 ? "14 GB" : "10 GB";
            String title = address.endsWith("-a") ? "" : "<title>Program wykorzystuje 91 GB na dysku.</title>";
            String additional = address.endsWith("-b") ? "<p>Instalacja wymaga 24 GB na dysku.</p>" : "";
            return extractPage(address, title
                + "<p hidden>Program wymaga co najmniej 99 GB wolnej pamięci RAM.</p>"
                + "<p>Program wymaga co najmniej " + amount + " wolnej pamięci RAM.</p>" + additional);
        }'''
    state = ("    private static final java.util.concurrent.atomic.AtomicInteger QA_RETRY = "
             "new java.util.concurrent.atomic.AtomicInteger();\n"
             "    private static final java.util.concurrent.atomic.AtomicBoolean QA_STOP_ONCE = "
             "new java.util.concurrent.atomic.AtomicBoolean();\n")
    path.write_text(source.replace(start, state + start + stub), encoding="utf-8")
    print("QA only: 7 exact example.org page fixtures installed.")


if __name__ == "__main__":
    main()
