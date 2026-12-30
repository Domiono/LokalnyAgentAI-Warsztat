"""Offline cross-checks for the acceptance criteria. These never report live success."""
from contextlib import redirect_stdout
from dataclasses import replace
import io
from itertools import count
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import online_research059 as live

with patch.dict(sys.modules, {"android_controls": SimpleNamespace(adb=None, tap=None)}):
    import android_online059 as android


FIRST = "This synthetic glTF example describes export of a texture."
SECOND = "The next synthetic glTF example describes several textures."
TEXT = ("Porównuję wyłącznie dwa wskazane adresy.\nSprawdziłem publiczne strony (2 ze znalezionych wyników).\n"
        f"[S1] „{FIRST}”\n[S2] „{SECOND}”")
PAIR = live.Evidence(TEXT, ("Otwórz źródło 1 · docs.blender.org",
                            "Otwórz źródło 2 · docs.godotengine.org"),
                     (f"{live.GODOT}\nPróba 2/2 · źródło [S2]\n{SECOND}",
                      f"{live.BLENDER}\nPróba 1/2 · źródło [S1]\n{FIRST}"),
                     ((1, live.BLENDER), (2, live.GODOT)))


class Checks(unittest.TestCase):
    def test_detect_credentials_or_malformed_domains_in_fixed_prompts(self):
        for prompt in (live.COMPARE, live.CANCEL, live.ASK_PYTHON, live.REFRESH, live.QUOTE, live.RESUME):
            self.assertTrue(prompt.isascii() and len(prompt) <= 300)
            self.assertNotRegex(prompt, r"@|token|key=|http://")
        self.assertEqual(live.COMPARE.count("https://"), 2)
        self.assertEqual(live.CANCEL.count("https://"), 2)

    def test_pair_requires_two_live_passages_preview_and_source_buttons(self):
        self.assertTrue(live.documented_pair(PAIR))
        for bad in (replace(PAIR, text=TEXT.replace(FIRST, "No body")),
                    replace(PAIR, text=TEXT.replace("glTF", "other")),
                    replace(PAIR, text=TEXT.replace("texture", "other")),
                    replace(PAIR, text=TEXT.replace("[S1]", "[S2]")),
                    replace(PAIR, previews=PAIR.previews[:1]),
                    replace(PAIR, previews=(PAIR.previews[0], PAIR.previews[1].replace(FIRST, SECOND))),
                    replace(PAIR, previews=(PAIR.previews[0], PAIR.previews[1].replace("org/", "org.example/"))),
                    replace(PAIR, buttons=PAIR.buttons[:1]),
                    replace(PAIR, links=((1, live.GODOT), (2, live.BLENDER)))):
            self.assertFalse(live.documented_pair(bad))

    def test_diagnose_without_marking_partial_reads_successful(self):
        for view, expected in (
                (replace(PAIR, buttons=()), "ui-source-button-not-visible"),
                (replace(PAIR, text=""), "ui-answer-not-visible"),
                (replace(PAIR, previews=()), "ui-no-preview"),
                (replace(PAIR, text=TEXT.replace("glTF", "other")), "quotation-missing-topic"),
                (replace(PAIR, previews=PAIR.previews[:1]), "ui-missing-preview-url"),
                (replace(PAIR, text=TEXT.replace(FIRST, FIRST + " More text.")), "preview-quotation-mismatch"),
                (live.Evidence("Porównuję wyłącznie dwa wskazane adresy. błąd odczytu 2"), "page-read-failure"),
                (live.Evidence("Porównuję wyłącznie dwa wskazane adresy. limit 2"), "rate-limit")):
            self.assertEqual(live.source_issue(view, live.BLENDER), expected)
            self.assertFalse(live.documented_pair(view))
        self.assertEqual(live.source_issue(PAIR, live.BLENDER), "matched")

    def test_one_missing_page_does_not_invalidate_an_independently_read_source(self):
        view = replace(PAIR, previews=PAIR.previews[:1])
        self.assertIsNone(live.source_position(view, live.BLENDER))
        self.assertEqual(live.source_position(view, live.GODOT), 2)
        self.assertFalse(live.documented_pair(view))

    def test_local_hint_is_not_a_confirmed_definition(self):
        raw = f"Fragment dokumentacji [S1] „{live.PHRASE}”\n[S1] {live.PYTHON}"
        view = live.Evidence(raw, ("Otwórz źródło 1 · docs.python.org",))
        self.assertEqual(live.python_url(view), live.PYTHON)
        self.assertIsNone(live.python_url(replace(view, buttons=())))
        self.assertIsNone(live.python_url(replace(view, text="Python 3.12 KeyError")))
        self.assertIsNone(live.python_url(replace(view, text=raw + " Nie udało mi się potwierdzić")))

    def test_resume_requires_both_exact_quotes_at_the_original_numbers(self):
        def restored(text):
            return live.restored_pair(live.Evidence(text), PAIR, live.BLENDER, live.GODOT)
        text = ("Wróciłem do ostatniego zachowanego researchu.\nBez ponownego wyszukiwania.\n"
                f"[S1] {live.BLENDER}\n• „{FIRST}”\n[S2] {live.GODOT}\n• „{SECOND}”")
        self.assertTrue(restored(text))
        for bad in (text.replace(FIRST, SECOND), text.replace(live.BLENDER, live.GODOT),
                    text.replace("[S2]", "[S1]"), text.replace(SECOND, ""), text + "\n[S3] other",
                    text.replace(live.BLENDER, live.BLENDER + "/longer"),
                    text.replace("Bez ponownego wyszukiwania", "Ponownie odczytano")):
            self.assertFalse(restored(bad))

    def test_independent_cancel_and_resume_do_not_retry_or_credit_the_refused_domain(self):
        first = "The name of a file includes the relevant path."
        second = "A path can be chosen for this file on export."
        a, b = live.PYTHON, live.GODOT_FILES
        pages = live.Evidence(TEXT.replace(FIRST, first).replace(SECOND, second),
                              ("Otwórz źródło 1 · docs.python.org", "Otwórz źródło 2 · docs.godotengine.org"),
                              (f"{a}\nźródło [S1]\n{first}", f"{b}\nźródło [S2]\n{second}"), ((1, a), (2, b)))
        self.assertFalse(live.documented_pair(pages))
        self.assertEqual(live.source_position(pages, a, live.FILE_TERMS), 1)
        self.assertIsNone(live.source_position(pages, a))
        commands = []
        class OtherDocs:
            def send(self, command, *args, **kwargs):
                commands.append(command)
                if command == live.RESUME:
                    return live.Evidence("Wróciłem do ostatniego zachowanego researchu.\nBez ponownego wyszukiwania.\n"
                                         f"[S1] {a}\n• „{first}”\n[S2] {b}\n• „{second}”")
                return pages

            def cancel(self, command):
                commands.append(command)
                return live.Evidence("Odczyt przerwany. Nie zapisałem niepełnej odpowiedzi.")
        result = live.Report("test")
        with redirect_stdout(io.StringIO()):
            result.step("two-documented-sources", False, "incomplete-or-unverified-pair")
            live.independent_pair(OtherDocs(), result, a)
        self.assertEqual([x["state"] for x in result.rows], ["FAIL", "PASS", "PASS", "PASS"])
        self.assertIn(f"{a} i {b}", commands[0])
        self.assertIn(f"{b} i {a}", commands[1])
        self.assertEqual(commands[2], live.RESUME)
        self.assertNotIn(live.BLENDER, str(commands))
        with patch.object(live.Path, "mkdir"), patch.object(live.Path, "write_text"):
            self.assertEqual(result.save(), 1)

    def test_partial_or_stale_result_cannot_satisfy_stop(self):
        view = live.Evidence("Odczyt przerwany. Nie zapisałem niepełnej odpowiedzi.")
        self.assertTrue(live.stopped(view))
        self.assertFalse(live.stopped(replace(view, buttons=PAIR.buttons)))
        self.assertFalse(live.stopped(replace(view, previews=PAIR.previews)))
        self.assertFalse(live.stopped(replace(view, text=view.text + live.BLENDER)))

    def test_blocked_sites_are_never_passed(self):
        class Blocked:
            def send(self, command, *args, **kwargs):
                if command == live.WARMUP:
                    return live.Evidence("200 bar = 20 MPa.")
                return live.Evidence("Nie potwierdziłem treści witryny.")
        result = live.Report("test")
        with redirect_stdout(io.StringIO()):
            live.exercise(Blocked(), result)
        self.assertEqual([r["check"] for r in result.rows if r["state"] == "PASS"], ["chat-before-network"])
        self.assertEqual(sum(r["state"] == "UNVERIFIED" for r in result.rows), 3)
        self.assertEqual(sum(r["state"] == "NOT_RUN" for r in result.rows), 5)

    @staticmethod
    def chat(text="", enabled=True, focused=True):
        root = ET.Element("hierarchy")
        for kind, value in (("EditText", text), ("Button", "↑")):
            ET.SubElement(root, "node", {"package": "pl.localagent.ai.bob", "text": value,
                                        "class": "android.widget." + kind, "focused": str(focused).lower(),
                                        "enabled": str(enabled or kind == "EditText").lower()})
        return root

    def test_startup_timeout_is_localized_without_exposing_view_contents(self):
        def shell(*args):
            if args[1] == "getprop":
                return b"1"
            return b"0"
        view = ET.fromstring('<root><node package="other" text="sensitive"/></root>')
        report = live.Report("android")
        with patch.object(android, "snapshot", return_value=view), patch.object(android, "adb", side_effect=shell), \
                patch.object(android.time, "monotonic", side_effect=count(0, 20)), patch.object(android.time, "sleep"), \
                patch.object(android, "Report", return_value=report), patch.object(live.Path, "mkdir"), \
                patch.object(live.Path, "write_text") as saved, redirect_stdout(io.StringIO()) as log:
            self.assertEqual(android.run(), 1)
        self.assertEqual(report.rows, [{"check": "android-startup-chat", "state": "FAIL",
                                        "reason": "initial-composer-timeout-non-bob-view"}])
        self.assertNotIn("sensitive", str(saved.call_args) + log.getvalue())

    def test_only_exact_launcher_system_dialog_can_be_closed_once_during_startup(self):
        for name, resource, startup, expected in (
                ("Pixel Launcher", "aerr_close", True, 1),
                ("Pixel Launcher", "aerr_close", False, 0),
                ("Pixel Launcher", "aerr_wait", True, 0),
                ("Bob", "aerr_close", True, 0)):
            with self.subTest(name=name, resource=resource, startup=startup):
                view = self.chat()
                ET.SubElement(view, "node", {"package": "android", "text": name + " isn't responding"})
                close = ET.SubElement(view, "node", {"package": "android", "text": "Close app", "enabled": "true",
                                                     "resource-id": "android:id/" + resource})
                with patch.object(android, "snapshot", return_value=view), patch.object(android, "tap") as tap, \
                        patch.object(android.time, "monotonic", side_effect=count(0, 5)), \
                        patch.object(android.time, "sleep"), patch.object(android, "adb") as adb, \
                        redirect_stdout(io.StringIO()), self.assertRaises(android.UiTimeout):
                    android.wait_for(android.composer, purpose="composer", startup=startup)
                self.assertEqual((tap.call_count, adb.call_count), (expected, expected))
                if expected:
                    tap.assert_called_once_with(close)
                    adb.assert_called_once_with("shell", "am", "start", "-W", "-n", android.APP)

    def test_bad_snapshot_is_retried_and_not_reported_as_a_missing_document(self):
        good = self.chat()
        with patch.object(android, "snapshot", side_effect=[ET.ParseError("sensitive"), good]), \
                patch.object(android.time, "sleep"):
            self.assertIs(android.wait_for(android.composer, purpose="composer"), good[0])
        with patch.object(android, "snapshot", side_effect=ET.ParseError("sensitive")), \
                patch.object(android.time, "monotonic", side_effect=count(0, 10)), \
                patch.object(android.time, "sleep"), redirect_stdout(io.StringIO()) as log:
            with self.assertRaisesRegex(android.UiTimeout, "^composer-timeout-dump-ParseError$"):
                android.wait_for(android.composer, purpose="composer")
        self.assertNotIn("sensitive", log.getvalue())

    def test_send_requires_focus_exact_text_and_active_button(self):
        for focused, exact, enabled in ((False, True, True), (True, False, True),
                                        (True, True, False), (True, True, True)):
            with self.subTest(focused=focused, exact=exact, enabled=enabled):
                view = self.chat("hello" if exact else "hel", enabled, focused)
                with patch.object(android, "snapshot", return_value=view), patch.object(android, "tap") as tap, \
                        patch.object(android.time, "monotonic", side_effect=count(0, 10)), \
                        patch.object(android.time, "sleep"), patch.object(android, "adb") as adb, \
                        redirect_stdout(io.StringIO()):
                    if focused and exact and enabled:
                        android.type_request("hello")
                        self.assertEqual(tap.call_args.args, (view[1],))
                    else:
                        with self.assertRaises(android.UiTimeout):
                            android.type_request("hello")
                        tap.assert_called_once_with(view[0])
                    self.assertEqual(adb.call_count, int(focused))

    def test_failed_phase_keeps_network_context_without_exception_contents(self):
        driver = android.Android.__new__(android.Android)
        for outage, expected in ((True, "offline-refusal"), (False, "retry-after-network")):
            driver.disconnected = outage
            with patch.object(android, "type_request", side_effect=RuntimeError("sensitive")), \
                    redirect_stdout(io.StringIO()) as log, self.assertRaises(android.FailedStep) as raised:
                driver.send(live.REFRESH, ())
            self.assertEqual((raised.exception.step, raised.exception.reason), (expected, "RuntimeError"))
            self.assertNotIn("sensitive", log.getvalue())

    def test_android_previous_buttons_do_not_belong_to_cancelled_message(self):
        root = ET.fromstring('''<root><node><node text="old"/><node text="Otwórz źródło 1 · docs.python.org"/></node>
                           <node><node text="stopped"/></node></root>''')
        self.assertEqual(android.current_buttons(root, "stopped"), ())
        self.assertEqual(len(android.current_buttons(root, "old")), 1)

    def test_android_preview_uses_the_line_with_an_exact_url(self):
        root = ET.Element("hierarchy")
        for kind, text in (("Button", "Podgląd pracy"), ("Button", "Poprzednia"),
                           ("TextView", "manual\n" + PAIR.previews[0])):
            ET.SubElement(root, "node", {"package": "pl.localagent.ai.bob",
                                        "class": "android.widget." + kind, "text": text})
        with patch.object(android, "tap"), patch.object(android, "snapshot", return_value=root):
            captured, _ = android.opened_previews(root)
        self.assertEqual(captured, ["manual\n" + PAIR.previews[0]])

    def test_single_diagnostic_is_tied_to_the_affected_domain_only(self):
        header = "Porównuję wyłącznie dwa wskazane adresy.\nSprawdziłem publiczne strony (1 ze znalezionych wyników).\n"
        for label, code in (("HTTP 403", "http-403"), ("brak adresu serwera", "dns"),
                            ("niespójne nagłówki HTTP", "invalid-headers"),
                            ("niepotwierdzone kodowanie tekstu", "charset"), ("secret", "page-read-failure")):
            text = header + f"Nie odczytałem docs.blender.org ({label}).\n"
            self.assertEqual(live.source_issue(live.Evidence(text), live.BLENDER), code)
            self.assertEqual(live.source_issue(live.Evidence(text), live.GODOT), "ui-source-button-not-visible")
            self.assertIsNone(live.read_issue("„\n" + text, "docs.blender.org"))

    def test_long_android_reply_is_kept_before_scrolling_down_to_buttons(self):
        reply, buttons = ET.Element("hierarchy"), ET.Element("hierarchy")
        for root, kind, text in ((reply, "TextView", TEXT), (buttons, "Button", "Podgląd pracy"),
                                 (buttons, "Button", PAIR.buttons[0]), (buttons, "Button", PAIR.buttons[1])):
            ET.SubElement(root, "node", {"package": "pl.localagent.ai.bob",
                                        "class": "android.widget." + kind, "text": text})
        with patch.object(android, "finished", return_value=reply), \
                patch.object(android, "swipe") as swipe, patch.object(android, "snapshot", return_value=buttons), \
                patch.object(android, "opened_previews", return_value=(PAIR.previews, buttons)), \
                redirect_stdout(io.StringIO()):
            found = android.collect(("Porównuję wyłącznie",), preview=True)
        swipe.assert_called_once_with(reply, False)
        self.assertTrue(live.documented_pair(found))

    def test_cellular_limits_are_restored_even_on_timeout(self):
        for available in (True, False):
            with self.subTest(available=available):
                calls = []
                normal = (b"minimum latency:  0 ms\r\nmaximum latency:  0 ms\r\n"
                          b"upload speed:  0 bits/s\r\ndownload speed: 0 bits/s")
                def shell(*args):
                    calls.append(args)
                    if args == ("emu", "network", "status"):
                        return normal
                    if args[0] == "shell" and args[1].startswith("dumpsys"):
                        return b"1" if available else b"0"
                    return b""
                with patch.object(android, "setting", return_value="1"), \
                        patch.object(android, "adb", side_effect=shell), patch.object(android.time, "sleep"), \
                        redirect_stdout(io.StringIO()):
                    with self.assertRaises(TimeoutError), android.latency():
                        raise TimeoutError("synthetic")
                for command in (("emu", "network", "speed", "gprs"), ("emu", "network", "speed", "full"),
                                ("emu", "network", "delay", "1500"), ("emu", "network", "delay", "none"),
                                ("shell", "svc", "wifi", "disable"), ("shell", "svc", "wifi", "enable")):
                    self.assertEqual(calls.count(command), 1)

    def test_custom_or_unknown_emulator_profile_is_left_unchanged(self):
        for status in (b"minimum latency: 10 ms\nmaximum latency: 20 ms\n"
                       b"upload speed: 800 bits/s\ndownload speed: 800 bits/s", b"unknown"):
            with patch.object(android, "adb", return_value=status) as adb, \
                    patch.object(android, "setting", return_value="1"), redirect_stdout(io.StringIO()):
                with android.latency():
                    pass
                self.assertEqual([call.args for call in adb.call_args_list], [("emu", "network", "status")] * 3)

    def test_emulator_connectivity_restores_even_if_qa_fails(self):
        android_driver = android.Android.__new__(android.Android)
        calls = []
        def shell(*args):
            calls.append(args)
            return b""
        with patch.object(android, "setting", side_effect=lambda key: "1" if key == "wifi_on" else "0"), \
                patch.object(android, "adb", side_effect=shell), patch.object(android.time, "sleep"):
            with self.assertRaisesRegex(RuntimeError, "test-interruption"):
                with android_driver.offline():
                    raise RuntimeError("test-interruption")
        self.assertIn(("shell", "cmd", "connectivity", "airplane-mode", "disable"), calls)
        self.assertIn(("shell", "svc", "wifi", "enable"), calls)


if __name__ == "__main__":
    unittest.main()
