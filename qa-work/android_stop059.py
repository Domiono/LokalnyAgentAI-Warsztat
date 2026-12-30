"""Run once after the internet suite on a disposable Android QA emulator."""
import re
import time
import xml.etree.ElementTree as ET

from android_controls import adb, capture, dump, send_text, wait_for


def reply(part):
    def match(root):
        items = [n for n in root.iter("node") if n.get("class") == "android.widget.TextView"
                 and part in n.get("text", "")]
        return items[-1] if items else None
    for attempt in range(10):
        root = ET.fromstring(dump())
        visible = match(root)
        if visible is not None:
            return visible.get("text")
        if attempt >= 1:
            scroll = next((n for n in root.iter("node")
                           if n.get("class") == "android.widget.ScrollView"), None)
            if scroll is not None:
                a, b, c, d = map(int, re.findall(r"\d+", scroll.get("bounds", "")))
                if d - b > 140:
                    x = str((a+c)//2)
                    adb("shell", "input", "swipe", x, str(b+45), x, str(d-45), "450")
        time.sleep(.6)
    raise RuntimeError("Missing chat reply " + part)


def compare(first, second):
    return (f"Porownaj strony https://example.org/bob-{first} i https://example.org/bob-{second}"
            " na temat program RAM")


def main():
    if adb("shell", "getprop", "ro.kernel.qemu").strip() != b"1":
        raise RuntimeError("Run on a disposable Android emulator.")
    send_text(compare("b", "c"))
    initial = reply("[S1] 8 GB, [S2] 4 GB")
    assert "bob-stop" not in initial
    send_text(compare("stop", "c"))
    button = wait_for(lambda root: next(
        (n for n in root.iter("node") if n.get("text") == "Przerwij odczyt"
         and n.get("enabled") == "true"), None), timeout=22)
    a, b, c, d = map(int, re.findall(r"\d+", button.get("bounds", "")))
    assert c > a and d > b
    point = f"{(a+c)//2} {(b+d)//2}"
    adb("shell", f"input tap {point}; input tap {point}")
    stopped = reply("Odczyt przerwany. Nie zapisałem niepełnej odpowiedzi.")
    assert "https://" not in stopped
    capture("stop059-stopped")
    send_text("Wroc do ostatniego wyszukiwania")
    old = reply("Wróciłem do ostatniego zachowanego researchu")
    assert "bob-b" in old and "bob-c" in old and "bob-stop" not in old
    capture("stop059-old")
    send_text(compare("stop", "c"))
    retry = reply("[S1] 6 GB, [S2] 4 GB")
    assert "[S1] 8 GB" not in retry
    send_text("Pokaz odczyt zrodla S1")
    recalled = reply("Źródło S1 z ostatniego wyszukiwania")
    assert "https://example.org/bob-stop" in recalled and "6 GB" in recalled
    send_text("Przelicz 200 bar na MPa")
    reply("200 bar = 20 MPa.")
    capture("stop059-retry")
    print("PASS Android UI double stop, old answer, distinct retry and ordinary chat", flush=True)


if __name__ == "__main__":
    main()
