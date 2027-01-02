"""Private localhost browser interface. No cloud API or third-party web scripts."""
import argparse, difflib, hmac, json, os, secrets, sqlite3, threading, webbrowser, time, re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from agent import Agent, Memory, Workspace, LocalModel, digest
from github_control import RepoSession, Transport, Journal, GitHubError
from sandbox_jobs import SandboxJobs
from chat_agent import ChatAgent
from workshop import OWNER,REPO,KEY,TOKEN_URL,is_workshop,public_status,WindowsCredential

PAGE = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bob AI · Lokalny Agent AI</title>
<style nonce="NONCE">
:root{color-scheme:dark;font:16px system-ui;background:#101827;color:#e5edf8}*{box-sizing:border-box}
body{margin:0}header{background:#172338;display:flex;align-items:center;justify-content:space-between;padding:18px 24px;border-bottom:1px solid #293d59;gap:12px;flex-wrap:wrap}
h1{font-size:23px;margin:0}small,.muted{color:#a7b8cc}main{max-width:920px;margin:24px auto;padding:0 16px}
.card{background:#172338;border:1px solid #293d59;border-radius:15px;padding:20px;margin-bottom:16px}
h2{font-size:17px;margin:0 0 12px}.pill{font-size:12px;padding:6px 10px;border:1px solid #3b8c76;border-radius:99px;color:#8ee4c5}
textarea,input,select{font:inherit;color:#e5edf8;background:#101827;border:1px solid #334964;border-radius:10px;padding:11px;width:100%}textarea{min-height:110px;resize:vertical}
button{border:0;border-radius:8px;background:#58d4bf;color:#103028;font:600 14px system-ui;padding:10px 14px;cursor:pointer;margin:6px 6px 6px 0}
button.secondary{color:#e5edf8;background:#2c3f59}button:disabled{opacity:.45;cursor:default}
pre{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.55;background:#101827;padding:14px;border-radius:10px;font:14px ui-monospace,monospace;max-height:380px;overflow:auto}
.local-app-preview{width:100%;height:520px;border:1px solid #687880;background:#17212a}.bubble:has(.local-app-preview){width:92%}#chat-image{max-width:100%}#ghrememberkey{width:auto} [hidden]{display:none!important}.chatlog{max-height:430px;overflow:auto;display:flex;flex-direction:column;gap:8px}.bubble{white-space:pre-wrap;overflow-wrap:anywhere;padding:12px;border-radius:14px;max-width:92%;background:#293a50}.bubble.user{align-self:flex-end;background:#20594e}.bubble.assistant{align-self:flex-start}#answer{white-space:pre-wrap;line-height:1.55;min-height:36px}.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}label{display:block;color:#a7b8cc;margin:6px 0}
.proposal{border-top:1px solid #334964;padding-top:12px;margin-top:12px}.notice{font-size:13px;color:#a7b8cc}#status{font-size:13px;color:#8ee4c5}

body{height:100dvh;display:flex;flex-direction:column;overflow:hidden;background:#171719;color:#f1f1f2}
header{background:#1b1b1e;padding:10px 18px;flex-shrink:0;border-bottom:1px solid #36363a}header h1{font-size:20px;margin:0}header small{display:none}
#session-help{width:min(590px,100%);box-sizing:border-box;align-self:center;overflow:auto;line-height:1.55;padding:24px}
#session-help h2{font-size:21px;color:#90e0cb}
#session-help p{margin:10px 0}
main{width:100%;max-width:none;flex:1;min-height:0;display:block;margin:0;padding:0;overflow:hidden}
main .chat-page{height:100%;box-sizing:border-box;display:flex;flex-direction:column;margin:0;background:#171719;border:0;border-radius:0;padding:0;min-height:0;max-width:none}
.chat-page>h2,.chat-page>.intro{display:none}
.chat-stream{flex:1;min-height:0;overflow:auto;width:min(760px,100%);box-sizing:border-box;align-self:center;padding:18px 20px}
.chatlog{max-height:none;overflow:visible;display:flex;gap:14px}
.bubble{font-size:16px;line-height:1.55;border-radius:20px;padding:12px 16px;max-width:90%;background:#222226}.bubble.user{background:#343437;color:#f8f8f8}.bubble.assistant{background:transparent}
.bubble img{display:block;max-width:100%;max-height:70vh;border-radius:12px;margin:10px 0}
.bubble a{display:inline-block;margin:4px 8px 0 0;color:#9be2ca}
.composer{flex-shrink:0;width:min(760px,100%);align-self:center;box-sizing:border-box;padding:10px 16px;background:#171719;border-top:1px solid #2e2e31}
.composer textarea{border-radius:24px;background:#303034;resize:vertical;min-height:46px;color:white;box-sizing:border-box;padding:14px 16px}
.composer .row{align-items:flex-end;flex-wrap:nowrap}.composer .row textarea{flex:1;min-width:0;width:auto}.composer .row button{flex-shrink:0}.composer button{margin:0 0 4px 0}.composer #chat-send{border-radius:22px;background:#f1f1f1;color:#171719}
.chat-page #chat-action{border-radius:14px;padding:0 0 0 12px}.chat-page #chat-action:empty{display:none}
#browser066-panel{height:100%;overflow:auto;margin:0;background:#171719;border:0;border-radius:0}#browser066-text{max-height:none;white-space:pre-wrap}#browser066-current{overflow-wrap:anywhere}#browser066-links button{display:block;width:100%;text-align:left;overflow-wrap:anywhere}#browser066-visual{color:#9be2ca}
.tools-page{height:100%;box-sizing:border-box;padding:14px 18px;overflow:auto;background:#202025}.tools-page .card{max-width:760px;margin:10px auto}
#chat-progress{font-size:12px;color:#a6a7ab;padding:2px 6px}#work-preview{border:1px solid #44484e;border-radius:12px;padding:10px;margin:6px 0;color:#e5edf8}#work-preview summary{cursor:pointer;overflow-wrap:anywhere}#work-preview[open] #work-preview-live{display:none}#work-preview-live{color:#c3d8e6}#work-preview-title{font-weight:bold;margin:4px 0}#work-preview-address{overflow-wrap:anywhere;font-size:12px;color:#a6a7ab}#work-preview-body{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px;max-height:160px;overflow:auto}
.local-app-preview{width:100%;height:520px;border:1px solid #687880;background:#17212a}.bubble:has(.local-app-preview){width:92%}#chat-image{max-width:100%}#tools-toggle{background:#333337;color:#fff;border-radius:12px}
#chat-size{padding:3px 6px 6px;color:#c1c6cd;text-align:right}
#chat-size:not([hidden]){display:block}
#chat-size.over-budget{color:#ffb6aa}
#chat-input[aria-invalid="true"]{border-color:#fa9387}
#chat-input{min-width:0}
.composer textarea{max-height:min(28dvh,210px)}
#chat-auto-toggle{font-size:12px;background:transparent;color:#a6c2b9;padding:5px 8px 4px;margin:4px 0 0}
#chat-auto-toggle:hover,#chat-auto-toggle:focus-visible{background:#2c3333;color:#ddfff5}
#chat-progress{overflow-wrap:anywhere;max-height:4.7em;overflow:auto}
#chat-history .bubble:last-child{scroll-margin:10px}
#chat-input:focus-visible,#chat-send:focus-visible,#tools-toggle:focus-visible{outline:2px solid #65d8be;outline-offset:2px}
@media (max-height:480px){
 header{padding:3px 12px}
 header h1{font-size:17px}
 header #tools-toggle{padding:7px 12px;margin:0}
 .composer{padding:4px 10px 6px}
 .composer textarea{padding:8px 14px;max-height:64px;min-height:40px}
 #chat-progress{max-height:2.7em}
 #chat-auto-toggle{padding:3px 6px;margin:0}
 .chat-stream{padding:7px 12px}
 .bubble{padding:9px 13px}
}
</style></head><body>
<header><div><h1>Bob AI</h1><small>Programowanie • pamięć • GitHub</small></div><div class="row"><button id="browser066-toggle" class="secondary">WWW</button><button id="tools-toggle">Narzędzia</button></div></header>
<section id="session-help" hidden role="alert" tabindex="-1">
<h2>Otwórz ponownie rozmowę z Bobem</h2>
<p>Ta karta nie ma dostępu do lokalnej sesji. W oknie, z którego uruchomiłeś Boba, otwórz ponownie pełny adres wyświetlony przy starcie.</p>
<p>Jeśli tamto okno jest zamknięte, uruchom Boba ponownie. Wybierz ten sam projekt i tę samą bazę pamięci, aby wrócić do zapisanej rozmowy.</p>
<p class="muted">Pełny adres daje dostęp do sesji. Zachowaj go dla siebie.</p>
</section>
<main><section class="card chat-page" id="chat-page"><div class="chat-stream" id="chat-stream"><p id="workshop-status" class="notice">Warsztat GitHub: Domiono/LokalnyAgentAI-Warsztat</p><a id="workshop-auth" href="#github-setup">Nadaj dostęp do GitHuba</a><div id="chat-history" class="chatlog" aria-live="polite"></div><details id="work-preview" hidden><summary>Podgląd pracy<span id="work-preview-live" aria-live="polite"></span></summary><p id="work-preview-status" aria-live="polite"></p><div id="work-preview-title"></div><div id="work-preview-address"></div><a id="work-preview-open" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" hidden>Zobacz odczytaną stronę (nowa karta)</a><p id="work-preview-body"></p><button id="work-preview-pause" type="button" class="secondary">Wstrzymaj podgląd</button><div class="row"><button id="work-preview-prev" type="button" class="secondary" disabled>Poprzednia</button><button id="work-preview-next" type="button" class="secondary" disabled>Następna</button></div><p id="work-preview-count"></p><small>Numer w nawiasie, np. [S1], odpowiada linkowi w odpowiedzi. Pominiętych stron nie cytuję.</small></details><div id="chat-action"></div><div id="turn070-choice" aria-live="polite"></div><details id="turn070-panel"><summary>Doprecyzowanie rozmowy (test)</summary><button id="turn070-enable" type="button" class="secondary" disabled>Włącz doprecyzowanie</button><button id="turn070-disable" type="button" class="secondary" hidden disabled>Wyłącz doprecyzowanie</button><p id="turn070-status"></p></details>PROGRAM_PILOT_PANEL070<details id="docx076-panel"><summary>Dokument DOCX (lokalny podgląd)</summary><small>Wybierz pojedynczy DOCX z urządzenia lub wpisz dokładną ścieżkę w bieżącym projekcie. Wybrane bajty trafiają tylko do lokalnego Boba (127.0.0.1), nie do internetu ani modelu. Kontekst wygasa po zmianie rozmowy.</small><input id="docx076-file" type="file" accept=".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document" aria-label="Wybierz dokument DOCX" hidden/><label for="docx076-path">Wybrany dokument</label><input id="docx076-path" maxlength="200" autocomplete="off"/><button id="docx076-offer" type="button">Sprawdź zakres</button><button id="docx076-read" type="button" hidden>Odczytaj ten dokument</button><button id="docx076-accept" type="button" hidden>Zachowaj kontekst w tej sesji</button><button id="docx076-question" type="button" hidden>Powiąż pytanie z pola rozmowy</button><button id="docx076-discard" type="button" hidden>Zakończ podgląd</button><p id="docx076-status" aria-live="polite"></p><pre id="docx076-result"></pre></details><details id="pilot070-read"><summary>Plan lokalny (test)</summary><button id="pilot070-enable" type="button" class="secondary">Włącz test odczytu</button><div id="pilot070-controls" hidden><label><input id="pilot071-current" type="checkbox"> Tylko aktualne warunki (bez osobnego celu)</label><p id="pilot071-current-note" hidden>Podaj nazwy plików i konkretne warunki. Np. plik.wav ma co najmniej 8000 Hz. Odczyt dopiero po osobnym zatwierdzeniu.</p><div id="pilot071-legacy-goal"><label for="pilot070-goal">Cel odczytu</label><textarea id="pilot070-goal" rows="2"></textarea></div><label for="pilot070-rules">Warunki porównania</label><textarea id="pilot070-rules" rows="2"></textarea><button id="pilot070-prepare" type="button">Pokaż plan</button><button id="pilot074-health" type="button" class="secondary">Pokaż plan odczytu bez warunków</button><pre id="pilot070-preview"></pre><button id="pilot070-select" type="button" hidden>Uruchom lokalnie</button><button id="pilot070-discard" type="button" hidden>Anuluj plan</button><button id="pilot077-review" type="button" class="secondary" hidden>Pokaż odzyskany plan do zatwierdzenia</button><button id="pilot070-resume" type="button" class="secondary">Wznów zapisany plan</button><button id="pilot070-stop" type="button" class="secondary" hidden>Przerwij odczyt</button><button id="pilot070-disable" type="button" class="secondary">Wyłącz test</button><p id="pilot070-status" aria-live="polite"></p><section id="pilot074-pending" hidden><pre id="pilot074-partial"></pre><label for="pilot074-failed">Niepotwierdzony plik</label><select id="pilot074-failed"></select><button id="pilot074-retry" type="button" class="secondary">Sprawdź zakres ponowienia</button><button id="pilot074-accept" type="button" class="secondary">Sprawdź zapis częściowy</button><button id="pilot074-discard" type="button" class="secondary">Sprawdź odrzucenie planu</button><p id="pilot074-choice"></p><button id="pilot074-confirm" type="button" hidden>Potwierdź wybraną czynność</button></section></div></details><details id="pilot070-public"><summary>Plan publiczny (test)</summary><small>Test odczytu dwóch wskazanych adresów, nie pełne wyszukiwanie internetu. Tylko jawnie zatwierdzone publiczne strony, bez kont i bez wysyłania kryteriów.</small><button id="public070-enable" type="button" class="secondary">Włącz test publiczny</button><div id="public070-controls" hidden><label for="public070-url-a">Pierwszy adres HTTPS</label><input id="public070-url-a" autocomplete="off"/><label for="public070-url-b">Drugi adres HTTPS</label><input id="public070-url-b" autocomplete="off"/><label for="public070-topic">Temat porównania</label><input id="public070-topic" autocomplete="off"/><label for="public070-phrase">Dosłowny fragment (opcjonalnie)</label><input id="public070-phrase" autocomplete="off"/><details><summary>Dokładny kontekst liczby (opcjonalnie)</summary><label for="public070-before">Tekst przed liczbą</label><input id="public070-before"/><label for="public070-unit">Jednostka (np. kg)</label><input id="public070-unit"/><label for="public070-after">Tekst po jednostce</label><input id="public070-after"/></details><button id="public070-review" type="button">Pokaż zakres publiczny</button><pre id="public070-preview"></pre><button id="public070-select" hidden type="button">Odczytaj zatwierdzone adresy</button><button id="public070-recover" type="button" class="secondary">Pokaż zapisane odczyty (bez sieci)</button><button id="public070-retry" type="button" class="secondary" hidden>Sprawdź zakres ponowienia</button><button id="public070-stop" type="button" class="secondary" hidden>Przerwij publiczny odczyt</button><p id="public070-status" aria-live="polite"></p><pre id="public070-result" aria-live="polite"></pre><div id="public070-sources"></div><button id="public070-publish" hidden type="button">Zapisz odczyt w rozmowie</button><button id="public070-discard" type="button" class="secondary">Odrzuć aktywny plan</button><button id="public070-disable" type="button" class="secondary">Wyłącz test publiczny</button></div></details><details id="geometry070-panel"><summary>Warsztat 3D lokalnie (test)</summary><button id="geometry070-enable" type="button" class="secondary" disabled>Włącz test modelowania</button><div id="geometry070-controls" hidden><p>Łącz proste bryły bez kodu. Wymiary i środek w cm, Z = wysokość. Jeden zamknięty model, podgląd geometrii.</p><div id="geometry070-parts"></div><button id="geometry070-add" type="button">Dodaj bryłę</button><button id="geometry070-remove" type="button" class="secondary">Usuń ostatnią</button><div id="geometry070-material"></div><div id="geometry070-bounds"></div><div id="geometry070-checks"></div><button id="geometry070-add-check" type="button">Dodaj kontrolę</button><button id="geometry070-remove-check" type="button" class="secondary">Usuń kontrolę</button><details id="geometry070-assembly"><summary>Osobne edytowalne części (test)</summary><small>Ustaw jedną część w formularzu powyżej, dodaj ją do zestawu z nazwą i położeniem. Zdefiniuj styki między częściami; każda może mieć własny materiał i punkt obrotu. Zamknięcie tej sekcji nie zmienia zwykłego modelu.</small><div id="geometry070-assembly-fields"></div><button id="geometry070-assembly-add" type="button">Dodaj tę część</button><button id="geometry070-assembly-remove" type="button">Usuń ostatnią część</button><ol id="geometry070-assembly-list"></ol><div id="geometry070-contact-list"></div><button id="geometry070-contact-add" type="button">Dodaj styk</button><button id="geometry070-contact-remove" type="button">Usuń ostatni styk</button><button id="geometry070-assembly-prepare" type="button">Sprawdź zestaw części</button></details><details id="geometry070-spatial"><summary>Proste części — bez pól technicznych</summary><p id="geometry070-spatial-goal"></p><small>Ręcznie wybierz części i ich wymiary. Nie jest to automatyczny odczyt opisu. Bob sam dobierze punkty kontroli i sprawdzi geometrię. Z = wysokość, jednostka cm.</small><div id="geometry070-spatial-parts"></div><button id="geometry070-spatial-add" type="button">Dodaj prostą część</button><div id="geometry070-spatial-contacts"></div><button id="geometry070-spatial-contact" type="button">Dodaj styk części</button><button id="geometry070-spatial-prepare" type="button">Sprawdź dokładny plan części</button><details id="geometry070-saved"><summary>Zmień poprzedni model (test)</summary><small>Ręczna zmiana ostatniego modelu zachowanego w tej samej rozmowie i projekcie. Możesz zmienić wymiary, położenie, punkt obrotu i materiał, dodać otwory lub część styczną w Z. Istniejące otwory i styki zachowuję; ich zastąpienie wymaga nowego planu. Zachowanie lokalne nie oznacza zapisu pliku w projekcie. Brak automatycznej interpretacji opisu.</small><button id="geometry070-saved-enable" type="button">Włącz lokalne zachowywanie modeli</button><button id="geometry070-saved-adopt" type="button">Zachowaj zweryfikowany model do późniejszej zmiany</button><button id="geometry070-saved-current" type="button">Wczytaj poprzedni model do formularza</button><button id="geometry070-saved-prepare" type="button">Sprawdź zmianę poprzedniego modelu</button><button id="geometry070-saved-run" type="button" hidden>Uruchom sprawdzoną zmianę lokalnie</button><button id="geometry070-saved-keep" type="button" hidden>Zachowaj tę zmianę</button><button id="geometry070-saved-discard" type="button" hidden>Anuluj zmianę</button><button id="geometry070-saved-undo" type="button">Cofnij do poprzedniej zachowanej wersji</button><button id="geometry070-saved-export" type="button">Pobierz zachowany GLB…</button><pre id="geometry070-saved-summary"></pre><img id="geometry070-saved-preview" alt="Zweryfikowana zmiana geometrii" hidden></details></details><button id="geometry070-prepare" type="button">Sprawdź plan</button><pre id="geometry070-summary"></pre><button id="geometry070-select" type="button" hidden>Uruchom lokalnie</button><img id="geometry070-preview" alt="Zweryfikowana geometria modelu 3D" hidden><details id="geometry070-revision" hidden><summary>Zmień jedną część</summary><div id="geometry070-revision-fields"></div><button id="geometry070-revision-prepare" type="button">Sprawdź zmianę części</button></details><button id="geometry070-save" type="button" hidden>Zapisz GLB…</button><button id="geometry070-discard" type="button" class="secondary">Odrzuć</button><button id="geometry070-disable" type="button" class="secondary" disabled>Wyłącz test</button></div><p id="geometry070-status" aria-live="polite"></p><details id="geometry070-storage"><summary>Zarządzaj lokalnie zachowanymi modelami 3D</summary><small>Dotyczy wyłącznie oddzielnego magazynu zachowanych modeli Warsztatu 3D. Zamknięcie zachowuje dane; usunięcie wymaga osobnego potwierdzenia wszystkich wersji. Pliki pobrane lub zapisane w projekcie pozostają.</small><button id="geometry070-storage-open" type="button">Otwórz istniejący magazyn modeli</button><button id="geometry070-storage-close" type="button">Wyłącz zachowywanie modeli (zachowaj dane)</button><button id="geometry070-storage-erase" type="button">Sprawdź zakres usunięcia zachowanych modeli</button><p id="geometry070-storage-status" aria-live="polite"></p></details></details>
<details id="experience070-panel"><summary>Pamięć metod (test)</summary><button id="experience070-enable" type="button">Włącz pamięć</button><button id="experience070-offer" type="button" hidden>Zapamiętaj ostatnią sprawdzoną metodę</button><button id="experience070-list" type="button" hidden>Pokaż metody projektu</button><button id="experience070-erase" type="button" hidden>Usuń wszystkie metody z urządzenia</button><div id="experience070-rows"></div><p id="experience070-status" aria-live="polite"></p></details><div id="chat-local"></div><details id="diagnosis-info" hidden><summary>Szczegóły diagnozy</summary><pre id="diagnosis-detail"></pre></details><div id="chat-artifact"></div><details id="chat-starters"><summary>Co możesz teraz zrobić?</summary><div id="chat-starter-options" aria-live="polite"></div><div id="chat-recall"></div></details></div><div class="composer"><button id="docx076-choose" type="button" class="secondary">Dodaj dokument DOCX…</button><div id="chat-progress" aria-live="polite">Gotowe</div><button id="research-stop" class="secondary" type="button" hidden>Przerwij odczyt</button><button id="model-stop" class="secondary" type="button" title="Zatrzymaj tę odpowiedź i zwolnij model z pamięci" hidden>Przerwij odpowiedź</button><div class="row"><textarea id="chat-input" rows="2" placeholder="Napisz wiadomość" aria-label="Wiadomość" aria-keyshortcuts="Control+Enter" aria-describedby="chat-size"></textarea><button id="chat-send" type="button" title="Wyślij (Ctrl+Enter)">↑ Wyślij</button></div><small id="chat-size" hidden></small><label for="turn-ceiling071">Dostęp tej wiadomości:</label><select id="turn-ceiling071" aria-label="Dostęp tej wiadomości"><option value="legacy">Standardowo</option><option value="local_only">Tylko lokalnie (bez publicznych i zdalnych odczytów)</option></select><p id="turn-ceiling-status071" aria-live="polite"></p><button class="secondary" id="chat-auto-toggle">Włącz automatyczne zadania</button></div></section><section id="browser066-panel" class="card" hidden><h2>Internet Boba</h2><p class="muted">Publiczne strony i wyszukiwanie · odczyt tekstu, bez logowania i skryptów.</p><button id="browser072-ceiling" class="secondary" type="button" aria-pressed="false">WWW: standardowo</button><label for="browser066-address">Adres lub hasło do wyszukania</label><input id="browser066-address" autocomplete="off"/><div class="row"><button id="browser066-open">Otwórz adres</button><button id="browser066-search">Szukaj w sieci</button><button id="browser066-wiki" class="secondary">Wikipedia</button><button id="browser066-github" class="secondary">GitHub</button></div><div class="row"><button id="browser066-back" class="secondary" disabled>Wstecz</button><button id="browser066-forward" class="secondary" disabled>Dalej</button><button id="browser066-share" disabled>Do rozmowy</button><a id="browser066-visual" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" hidden>Pełna strona (nowa karta)</a></div><p id="browser066-status" role="status">Wpisz publiczny adres HTTPS lub hasło.</p><div id="browser066-current" class="muted"></div><pre id="browser066-text"></pre><div id="browser066-links"></div><details id="browser071-review"><summary>Przegląd zachowanych cytatów (test)</summary><fieldset id="browser071-controls" style="border:0;padding:0;margin:0;min-width:0" aria-busy="false"><button id="browser071-enable">Włącz przegląd cytatów</button><button id="browser071-disable" hidden>Wyłącz i usuń cytaty z sesji</button><div id="browser071-live" hidden><p>Źródła są tymczasowe. Porównanie korzysta tylko z odczytanych cytatów, nie potwierdza prawdziwości ich treści.</p><button id="browser071-pin">Przypnij aktualny odczyt</button><div id="browser071-pins"></div><label>Pytanie<input id="browser071-question" maxlength="200"/></label><label>Dokładny fragment<input id="browser071-phrase" maxlength="260"/></label><label>Tekst przed liczbą<input id="browser071-before" maxlength="160"/></label><label>Jednostka<input id="browser071-unit" maxlength="10"/></label><label>Tekst po liczbie<input id="browser071-after" maxlength="160"/></label><button id="browser071-compare">Porównaj wybrane cytaty bez internetu</button><button id="browser071-revision" type="button" hidden>Porównaj z wcześniejszym odczytem tego adresu</button><hr/><label>Publiczny katalog dokumentacji (HTTPS, kończy się /)<input id="browser071-root" maxlength="550"/></label><button id="browser071-links">Wskaż sekcje dokumentacji</button><div id="browser071-references"></div><label>Symbol z dokumentacji<input id="browser071-symbol" maxlength="100"/></label><label>Dokładny fragment do sprawdzenia<input id="browser071-linkphrase" maxlength="260"/></label><hr/><details><summary>Sprawdź konkretne pola w publicznych źródłach</summary><p>Podaj zwykłe pytanie i dokładne nazwy pól z dokumentacji. Jedno zatwierdzenie pozwoli wyszukać i odczytać do 5 publicznych stron; nie zgaduję wartości ani aktualności. Puste pole jednostki oznacza tekst.</p><label>Pytanie publiczne<input id="browser071-typed-question" maxlength="350"/></label><div><label>Pole 1<input id="browser071-typed-label1" maxlength="157"/></label><label>Jednostka 1<input id="browser071-typed-unit1" maxlength="12"/></label></div><div><label>Pole 2 (opcjonalne)<input id="browser071-typed-label2" maxlength="157"/></label><label>Jednostka 2<input id="browser071-typed-unit2" maxlength="12"/></label></div><div><label>Pole 3 (opcjonalne)<input id="browser071-typed-label3" maxlength="157"/></label><label>Jednostka 3<input id="browser071-typed-unit3" maxlength="12"/></label></div><button id="browser071-typed-search">Przejrzyj zakres wyszukiwania</button></details><pre id="browser071-result"></pre></div></fieldset><p id="browser071-status" role="status"></p></details></section><section class="card"><h2>Projekt i narzędzia zaawansowane</h2>ZIP_RESTORE_PANEL079<p id="project" class="muted">Ładowanie…</p><p id="network" class="notice"></p>
<label for="task">Co chcesz zrobić?</label><textarea id="task" placeholder="Np. znajdź błąd w calculator.py i zaproponuj poprawkę"></textarea>
<div class="row"><button id="send">Wyślij zadanie</button><button class="secondary" id="route-task">Dobierz narzędzie AI</button><pre id="route-result">Nie wybrano narzędzia.</pre><button id="route-use" class="secondary" disabled>Otwórz proponowane narzędzie</button><button class="secondary" id="list">Pokaż pliki</button>
<label for="search-query">Szukaj w kodzie projektu</label><input id="search-query" placeholder="np. nazwa funkcji"/><label for="search-directory">Podkatalog (opcjonalnie)</label><input id="search-directory" placeholder="np. scripts/"/><button class="secondary" id="search-project">Szukaj fragmentu</button>
<span id="status"></span></div></section>
<section class="card"><h2>Odpowiedź agenta</h2><div id="answer" class="muted">Tu pojawi się wynik.</div></section>
<section class="card"><h2>Propozycje zmian</h2><div id="proposals" class="muted">Brak zmian do zatwierdzenia.</div><p class="notice">Agent nie zapisuje plików samodzielnie. Przeczytaj różnicę i zatwierdź wybraną propozycję.</p></section>
<section class="card"><h2>Pamięć doświadczeń</h2><label for="lesson-task">Zadanie</label><input id="lesson-task" placeholder="Np. testowanie kalkulatora"/><label for="lesson">Sprawdzony wniosek</label><textarea id="lesson" placeholder="Co faktycznie zadziałało?"></textarea><button id="remember">Zapisz wniosek</button><p class="notice">Pamięć pozostaje na urządzeniu; nie jest to trening wag modelu.</p></section>
<section class="card" id="github-setup"><h2>GitHub: wybrane repozytorium i testy CI</h2>
<p class="notice">Warsztat jest już wybrany. Jednorazowo otwórz GitHub, wybierz wyłącznie LokalnyAgentAI-Warsztat, wygeneruj klucz i wklej go poniżej, nie do rozmowy. Windows może zachować klucz szyfrowany dla Twojego konta. Zmiany i uruchomienia nadal zatwierdzasz.</p>
<label for="ghowner">Właściciel</label><input id="ghowner" value="Domiono" placeholder="nazwa użytkownika lub organizacji"/>
<label for="ghrepo">Repozytorium</label><input id="ghrepo" value="LokalnyAgentAI-Warsztat" placeholder="nazwa repozytorium"/>
<p><a target="_blank" rel="noopener noreferrer" id="ghauthorize" href="https://github.com/settings/personal-access-tokens/new?name=LokalnyAgentAI&amp;description=Warsztat+AI&amp;target_name=Domiono&amp;expires_in=90&amp;contents=write&amp;actions=write&amp;pull_requests=write">1. Otwórz GitHub i nadaj dostęp</a></p><label for="ghtoken">2. Klucz dostępu</label><input id="ghtoken" type="password" autocomplete="off"/>
<label><input id="ghrememberkey" type="checkbox" checked/> Zapamiętaj dostęp do warsztatu na tym urządzeniu</label><button id="ghconnect">3. Połącz GitHub</button><button class="secondary" id="ghdisconnect">Rozłącz</button>
<button class="secondary" id="ghstartup">Sprawdź / przywróć warsztat GitHub (online)</button><p id="ghstatus" class="notice">Niepołączono. Nie sprawdzałem sieci.</p><div id="ghplan"></div>
<label for="ghbranch">Gałąź agenta</label><select id="ghbranch"></select>
<button class="secondary" id="ghpr">Przygotuj draft PR</button>
<label for="ghworkflow">Istniejący workflow</label><select id="ghworkflow"></select>
<button class="secondary" id="ghworkflows">Odczytaj workflow</button><button id="ghdispatch">Przygotuj zlecenie testu</button>
<label for="ghrun">Zapisany numer testu</label><select id="ghrun"></select>
<button class="secondary" id="ghcheck">Sprawdź wynik</button><button class="secondary" id="ghartifacts">Pliki wynikowe</button><a id="ghartifact-link" target="_blank" rel="noopener noreferrer"></a>
<button class="secondary" id="ghremember">Zapisz wniosek z udanego CI</button>
<pre id="ghresult">Brak danych.</pre>
</section>
<section class="card"><h2>Narzędzia programistyczne</h2>
<p class="notice">Analiza plików Godot / Blender / GLB bez wykonywania kodu. Wynik statyczny nie zastępuje testu w silniku.</p>
<button class="secondary" id="inspect-godot">Sprawdź projekt Godot</button>
<label for="inspect-path">Ścieżka w projekcie</label><input id="inspect-path" placeholder="np. model.glb, main.tscn, script.py"/>
<button class="secondary" id="inspect-file">Sprawdź plik</button>
<pre id="inspect-result">Brak analizy.</pre>
<h2>Izolowane testy Python (Windows Sandbox)</h2>
<p class="notice">Wymaga dostępnej funkcji Windows Sandbox (Pro/Enterprise/Education). Tworzy małą kopię tekstowego projektu i konfigurację z wyłączoną siecią. Oryginał nie jest mapowany, tylko kopia wejścia jest do odczytu. Gość ma zapis do odrębnego pustego katalogu wyniku. Kod nie jest uruchamiany na hoście. Otwórz plik .wsb świadomie. Wynik można potem wczytać.</p>
<button id="sandbox-prepare">Przygotuj pakiet testów Python</button>
<label for="godot-engine">Ścieżka do zaufanego Godot .exe (opcjonalna)</label><input id="godot-engine" placeholder="C:\\Godot\\Godot.exe"/>
<label for="godot-script">Ścieżka GDScript w małym projekcie</label><input id="godot-script" placeholder="math.gd"/>
<button class="secondary" id="sandbox-godot">Przygotuj test składni Godot</button>
<label for="sandbox-id">Identyfikator pakietu</label><input id="sandbox-id" placeholder="ID z przygotowanego pakietu"/>
<button class="secondary" id="sandbox-read">Odczytaj raport</button><button class="secondary" id="sandbox-remember">Zapisz sprawdzony wniosek z raportu</button>
<pre id="sandbox-result">Brak zadania.</pre>
</section>
<section class="card">
<h2>Warsztat 3D – Blender</h2>
<p class="notice">Proste rekwizyty z brył, tekstur proceduralnych i materiałów PBR. Model przygotowuje receptę JSON, nie kod wykonywalny. Po przeglądzie można zlecić zaufanemu Blenderowi budowę GLB, BLEND i render PNG w nowym katalogu. To nie jest generator realistycznych ludzi ani zdjęć.</p>
<label for="creative-task">Opisz model</label><textarea id="creative-task" rows="3" placeholder="Ławka parkowa z drewnem i metalem"></textarea>
<button id="creative-plan">Zaproponuj model 3D</button>
<label for="creative-id">ID recepty</label><input id="creative-id" readonly/>
<pre id="creative-result">Nie przygotowano recepty.</pre>
<label for="creative-engine">Zaufany zainstalowany Blender</label><input id="creative-engine" placeholder="C:\\Program Files\\Blender Foundation\\Blender 4.3\\blender.exe"/>
<button class="secondary" id="creative-render">Zatwierdź i wygeneruj model</button>
<img id="creative-image" style="max-width:100%;display:none" alt="Rzeczywisty render z Blendera"/>
</section>
<section class="card">
<h2>Obrazy AI – opcjonalny SD-Turbo</h2>
<p class="notice">Tworzy obrazy 512×512 z osobnego modelu lokalnego, nie zdjęcia prawdziwych zdarzeń. Wybierz wcześniej pobrany, zweryfikowany model Q4. Model waży ok. 1,85 GB. Nie pobieramy go automatycznie. Sprawdź licencję i warunki autora.</p>
<label for="photo-task">Opis obrazu (angielski zwykle działa najlepiej)</label><textarea id="photo-task" rows="3" placeholder="Photorealistic quiet coastal cafe, warm daylight"></textarea>
<label for="photo-steps">Kroki</label><select id="photo-steps"><option selected>4</option></select>
<label for="photo-seed">Ziarno</label><input id="photo-seed" type="number" value="1234"/>
<button id="photo-plan">Przygotuj zadanie obrazu</button>
<pre id="photo-result">Brak zadania.</pre>
<a id="photo-model-link" target="_blank" rel="noopener noreferrer"></a>
<label for="photo-model">Ścieżka do zweryfikowanego SD-Turbo Q4 GGUF</label><input id="photo-model" placeholder="Plik modelu"/>
<label for="photo-engine">Opcjonalna ścieżka sd-cli (pusta = dołączony silnik Windows)</label><input id="photo-engine"/>
<button class="secondary" id="photo-render">Zatwierdź i wygeneruj obraz</button>
<img id="photo-image" style="max-width:100%;display:none" alt="Wygenerowany obraz AI"/>
</section>
<section class="card">
<h2>Materiały PBR – tekstury do gry</h2>
<p class="notice">Cztery bezszwowe mapy PNG (kolor, normalne, szorstkość, wysokość). Wybierz proceduralny materiał albo wskaż nieprzezroczysty PNG, aby stworzyć powtarzalną teksturę. Mapy wyliczone z fotografii są przybliżeniem, nie pomiarem fizycznym. Wyniki w osobnym katalogu.</p>
<label for="material-kind">Typ</label><select id="material-kind"><option value="asphalt">Asfalt</option><option value="brick">Cegła</option><option value="concrete">Beton</option><option value="wood">Drewno</option><option value="stone">Kamień</option><option value="metal">Metal</option><option value="fabric">Tkanina</option><option value="sand">Piasek</option></select>
<label for="material-size">Rozdzielczość</label><select id="material-size"><option>256</option><option selected>512</option><option>1024</option></select>
<label for="material-seed">Ziarno</label><input id="material-seed" type="number" value="1234"/>
<button id="material-preset">Przygotuj materiał</button>
<label for="material-task">Opcjonalny opis AI</label><textarea id="material-task" rows="2" placeholder="Szara chropowata nawierzchnia betonowa"></textarea>
<button id="material-plan">Niech AI dobierze parametry</button>
<button class="secondary" id="material-render">Zatwierdź i wygeneruj cztery mapy</button>
<label for="material-source">Albo: ścieżka do wybranego PNG (np. z generatora obrazów)</label><input id="material-source"/>
<label for="material-rough">Szorstkość ze zdjęcia (0,1–1)</label><input id="material-rough" type="number" value="0.8" min="0.1" max="1" step="0.1"/>
<label for="material-strength">Siła wysokości (0,2–4)</label><input id="material-strength" type="number" value="1.5" min="0.2" max="4" step="0.1"/>
<button class="secondary" id="material-from-photo">Zatwierdź konwersję PNG na materiał</button>
<pre id="material-result">Brak materiału.</pre>
<label for="material-map">Podgląd mapy</label><select id="material-map"><option>basecolor.png</option><option>normal.png</option><option>roughness.png</option><option>height.png</option></select>
<img id="material-image" style="max-width:100%;display:none" alt="Wygenerowana mapa materiału"/>
</section>
<button class="secondary" id="close">Zakończ pracę agenta</button></main>
<script nonce="NONCE">
const token=location.hash.slice(1);history.replaceState(null,"",location.pathname);
const main=document.querySelector("main");const toolsPage=document.createElement("div");toolsPage.className="tools-page";toolsPage.hidden=true;
for(const node of Array.from(main.children).slice(1))if(node.id!=="browser066-panel")toolsPage.append(node);
const clear=document.createElement("button");clear.id="chat-clear";clear.textContent="Wyczyść rozmowę";toolsPage.prepend(clear);main.append(toolsPage);
let toolsOpen=false,browser066Open=false;function showTools(open){toolsOpen=open;browser066Open=false;document.getElementById("browser066-panel").hidden=true;document.getElementById("browser066-toggle").textContent="WWW";toolsPage.hidden=!open;document.getElementById("chat-page").hidden=open;document.getElementById("tools-toggle").textContent=open?"Czat":"Narzędzia"}
document.getElementById("tools-toggle").onclick=()=>showTools(!toolsOpen);
let browser066Entry=null;
function browser066Draw(r){
 const previous=browser066Entry;browser066Entry=r.entry;if(previous&&(!r.entry||previous.id!==r.entry.id)){el("browser071-references").replaceChildren();browser071Offer=null}el("browser066-status").textContent=r.message;
 el("browser066-back").disabled=!r.back;el("browser066-forward").disabled=!r.forward;el("browser066-share").disabled=!r.entry;
 el("browser066-current").textContent=r.entry?r.entry.address:"";el("browser066-text").textContent=r.entry?r.entry.text:"";
 browser072ScopeDraw();
 const links=el("browser066-links");links.replaceChildren();if(r.entry){el("browser066-address").value=r.entry.address;
 for(const [i,row] of r.entry.links.entries()){const b=document.createElement("button");b.className="secondary";b.textContent=row.label+" · "+row.url;b.onclick=()=>browser066Act("link",{index:i+1,id:r.entry.id});links.append(b)}}
}
async function browser066Act(op,data={}){if(busy)return;busy=true;browser071Lock(true);const entry=browser066Entry;el("browser066-status").textContent="Pracuję…";try{const r=await api("browser066",{op,id:entry?entry.id:null,network_ceiling071:el("turn-ceiling071").value,...data});browser066Draw(r);if(el("browser071-review").open)browser071Draw(await api("browser066",{op:"review_status",network_ceiling071:el("turn-ceiling071").value}));if(r.chat){showTools(false);resetPreview();await chatResult(r.chat);status("Przeniesiono zapisany odczyt.")}el("browser071-status").textContent="Gotowe."}catch(e){el("browser066-status").textContent=e.message;el("browser071-status").textContent="Nie potwierdzono operacji: "+e.message}finally{browser071Lock(false);busy=false}}
function browser066ShowPanel(){toolsOpen=false;browser066Open=true;toolsPage.hidden=true;el("chat-page").hidden=true;el("browser066-panel").hidden=false;el("browser066-toggle").textContent="Czat";el("tools-toggle").textContent="Narzędzia";browser072ScopeDraw()}
function browser066Show(){if(busy)return;if(browser066Open){showTools(false);return}browser066ShowPanel();browser066Act("view")}
document.getElementById("browser066-toggle").onclick=browser066Show;
document.getElementById("browser066-open").onclick=()=>browser066Act("open",{address:el("browser066-address").value});
for(const [id,scope] of [["search","web"],["wiki","wiki"],["github","github"]])document.getElementById("browser066-"+id).onclick=()=>browser066Act("search",{scope,query:el("browser066-address").value});
for(const op of ["back","forward","share"])document.getElementById("browser066-"+op).onclick=()=>browser066Act(op);
document.getElementById("workshop-auth").onclick=e=>{e.preventDefault();showTools(true);document.getElementById("github-setup").scrollIntoView()};
const previewCache=new Map();let autoWorkshop=false;
function autoLabel(v){autoWorkshop=v;document.getElementById("chat-auto-toggle").textContent=v?"Automatyczne zadania: włączone":"Włącz automatyczne zadania"}
document.getElementById("chat-auto-toggle").onclick=async()=>{if(busy)return;if(!autoWorkshop&&!confirm("Włączyć automatyczne zdjęcia i modele w publicznym, sprawdzonym warsztacie GitHub? Opis i wynik są publiczne. Tylko recepty, bez zmian main i bez płatnych usług."))return;try{const r=await api("chat_auto",{enabled:!autoWorkshop});autoLabel(r.auto_workshop)}catch(e){status(e.message)}};
const el=id=>document.getElementById(id);
let busy=false;let ghConnected=false;let currentProposals=[];
let chatEpoch068=BOB_CHAT_EPOCH068;
function chatSnapshot068(r){if(r&&Array.isArray(r.history)&&Number.isSafeInteger(r.chat_epoch068)&&r.chat_epoch068>=0){if(r.chat_epoch068>=chatEpoch068){chatRender(r.history);chatEpoch068=r.chat_epoch068}return true}return false}
let expired059=false;
function sessionLost059(){
 expired059=true;
 ghConnected=false;
 main.hidden=true;
 el("tools-toggle").hidden=true;
 el("browser066-toggle").hidden=true;
 el("session-help").hidden=false;
 el("session-help").focus();
 return Error("Otwórz pełny adres z okna uruchomionego Boba.");
}
async function api(action,data={}){
 if(!token||expired059)throw sessionLost059();
 const response=await fetch("/api/"+action,{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify(data),credentials:"omit",cache:"no-store"});
 if(response.status===403)throw sessionLost059();
 let value=await response.json();if(!response.ok)throw Error(value.error||"Błąd "+response.status);return value;
}
ZIP_RESTORE_JS079
// DOCX evidence is deliberately local-only, volatile and inert text.
let docx076RetireView=()=>{};
(function(){
 const d=k=>el("docx076-"+k);let cap=null,selectedFile=null;
 const buttons=["offer","read","accept","question","discard"];
 function draw(r){
  cap=r.token?r:null;d("status").textContent=r.notice||"Zakończono lokalny podgląd.";
  d("result").textContent=r.receipt?([(r.path||r.selected_name)+" · SHA-256 "+r.receipt.source_sha,r.question?"Pytanie: "+r.question:"",...r.receipt.blocks.map(b=>b.location+" [segment "+b.explicit_page_start+"–"+b.explicit_page_end+"] "+b.text)].join("\\n")):r.path||r.selected_name||"";
  d("read").hidden=!["offered","attachment_offered"].includes(r.phase);d("accept").hidden=r.phase!=="preview";d("question").hidden=r.phase!=="accepted";d("discard").hidden=!cap;
 }
 docx076RetireView=epoch=>{if(cap&&Number.isSafeInteger(epoch)&&epoch>cap.chat_epoch){selectedFile=null;d("file").value="";draw({phase:"idle",notice:"Rozmowa się zmieniła. Wybierz dokument ponownie."});}};
 async function act(op,data,run=null){
  if(busy)return;busy=true;buttons.forEach(k=>d(k).disabled=true);el("chat-send").disabled=true;d("choose").disabled=true;d("file").disabled=true;
  try{const r=await (run?run():api("docx076_"+op,data));if(Number.isSafeInteger(r.chat_epoch)&&r.chat_epoch<chatEpoch068)throw Error("Rozmowa się zmieniła. Wybierz dokument ponownie.");draw(r);}
  catch(e){selectedFile=null;d("file").value="";draw({phase:"idle",notice:String(e.message||"Nie potwierdzono sesji.")});}
  finally{busy=false;buttons.forEach(k=>d(k).disabled=false);el("chat-send").disabled=false;d("choose").disabled=false;d("file").disabled=false;}
 }
 d("choose").onclick=()=>{if(!busy){d("panel").open=true;d("file").click();}};
 d("file").onchange=()=>{
  const file=d("file").files?.[0];if(!file||busy)return;
  if(!Number.isSafeInteger(file.size)||file.size<1||file.size>4194304){d("status").textContent="DOCX musi mieć najwyżej 4 MiB. Poprzedni podgląd bez zmian.";d("file").value="";return;}
  return act("offer_attachment",{name:file.name,size:file.size,confirmation:true},async()=>{
   const r=await api("docx076_offer_attachment",{name:file.name,size:file.size,confirmation:true});selectedFile=file;return r;
  });
 };
 d("offer").onclick=()=>{if(busy)return;selectedFile=null;d("file").value="";return act("offer",{path:d("path").value,confirmation:true});};
 d("read").onclick=()=>{
  if(!cap||busy)return;if(cap.phase!=="attachment_offered")return act("read",{token:cap.token,confirmation:true});
  const file=selectedFile,grant=cap;
  return act("attachment_bytes",{},async()=>{
   if(!file||file.size!==grant.size||file.name!==grant.selected_name||!crypto.subtle)throw Error("Wybierz ten dokument ponownie.");
   const raw=await file.arrayBuffer();if(raw.byteLength!==grant.size||selectedFile!==file||cap!==grant)throw Error("Wybór dokumentu się zmienił.");
   const sha=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw)),b=>b.toString(16).padStart(2,"0")).join("");
   if(selectedFile!==file||cap!==grant||!token||expired059)throw Error("Wybór dokumentu się zmienił.");
   const response=await fetch("/api/docx076_attach_bytes",{method:"POST",headers:{"Content-Type":"application/octet-stream","X-Agent-Token":token,"X-Bob-DOCX-Token":grant.token,"X-Bob-DOCX-SHA256":sha},body:raw,credentials:"omit",cache:"no-store"});
   selectedFile=null;d("file").value="";
   if(response.status===403)throw sessionLost059();
   const result=await response.json();if(!response.ok)throw Error(result.error||"Nie potwierdzono odczytu.");
   if(result.receipt?.source_sha!==sha)throw Error("Nie potwierdzono zgodności bajtów.");
   return result;
  });
 };
 d("accept").onclick=()=>cap&&act("accept",{token:cap.token,review_sha:cap.review_sha,confirmation:true});
 d("question").onclick=()=>cap&&act("question",{token:cap.token,question:el("chat-input").value,confirmation:true});
 d("discard").onclick=()=>{if(!cap||busy)return;selectedFile=null;d("file").value="";return act("discard",{token:cap.token,confirmation:true});};
})();
let browser071Offer=null,browser071Session=null;let browser071RevisionPin=null;
function browser071Draw(r){
 browser071Session=r.session||null;browser071RevisionPin=typeof r.revision_pin071==="string"?r.revision_pin071:null;el("browser071-revision").hidden=!browser071RevisionPin;
 el("browser071-enable").hidden=r.enabled;el("browser071-disable").hidden=!r.enabled;el("browser071-live").hidden=!r.enabled;
 el("browser071-pin").disabled=!r.can_pin;el("browser071-links").disabled=!r.can_link;
 const prev=new Set(Array.from(el("browser071-pins").querySelectorAll("input:checked")).map(x=>x.value));const pins=el("browser071-pins");pins.replaceChildren();
 for(const row of r.pins||[]){const label=document.createElement("label"),input=document.createElement("input"),remove=document.createElement("button"),line=document.createElement("div"),session=r.session,valid=r.pin_status072?.[row.receipt_id]===true;input.type="checkbox";input.value=row.receipt_id;input.disabled=!valid;input.checked=valid&&prev.has(row.receipt_id);label.append(input,document.createTextNode(row.url+" · "+new Date(row.captured_ms).toISOString()+(valid?"":" · odczyt wygasł (nie można porównać)")));remove.type="button";remove.textContent="Odepnij odczyt";remove.onclick=()=>browser071Work(async()=>{if(confirm("Odpiąć tylko ten odczyt?\\n"+row.url+"\\n"+new Date(row.captured_ms).toISOString()+"\\nBez internetu. Inne przypięte źródła pozostaną.")){browser071Draw(await browser071Api("review_remove_pin072",{session,receipt_id:row.receipt_id,confirmation:true}));browser071Offer=null;el("browser071-references").replaceChildren()}});line.append(label,remove);pins.append(line)}
 if(!r.enabled){el("browser071-references").replaceChildren();browser071Offer=null}el("browser071-result").textContent=r.result?browser071Result(r.result):"";
}
function browser071RevisionResult(r){
 const l=["Dwa odczyty tego samego adresu (bez nowego połączenia).",r.before.url,"Przed: "+new Date(r.before.captured_ms).toISOString()+" · "+r.before.raw_sha.slice(0,12),"Teraz: "+new Date(r.after.captured_ms).toISOString()+" · "+r.after.raw_sha.slice(0,12),r.same_body_bytes?"Identyczne pobrane bajty.":"Pobrane bajty różnią się.","Porównuję tylko zachowane cytaty. Nie potwierdzono prawdziwości ani kompletnej zmiany strony."];
 const labels={observed_measure_changed:"różne odczytane wartości w tym samym opisie",observed_measure_same:"ta sama odczytana wartość w tym samym opisie",literal_in_both:"fragment obecny w obu odczytach",before_not_observed:"fragmentu nie odnaleziono w wcześniejszym odczycie",after_not_observed:"fragmentu nie odnaleziono w nowszym odczycie",neither_observed:"fragmentu nie odnaleziono w żadnym zachowanym odczycie",ambiguous_observation:"kilka pasujących kontekstów – wynik niejednoznaczny"};
 for(const c of r.criteria||[]){l.push(c.id+": "+(labels[c.state]||"niepotwierdzone"));for(const e of c.before||[])l.push("Przed: „"+e.context+"” — "+e.url);for(const e of c.after||[])l.push("Teraz: „"+e.context+"” — "+e.url);}
 return l.join("\\n");
}
function browser071Result(r){
 if(r.kind==="browser_same_url_revision071_HOLD")return browser071RevisionResult(r);
 const l=["Wynik ostatniej operacji.",r.network_attempted?"Odczyt wskazanego adresu.":"Zachowane cytaty, bez nowego połączenia.","Prawdziwość twierdzeń niepotwierdzona."];
 if(r.prior_reference)l.push("Wybrana sekcja: "+r.prior_reference.url+"#"+r.prior_reference.fragment);
 if(r.state==="missing_observation")l.push("Brak potwierdzonego odczytu sekcji.");
 if(r.kind==="typed_research071_HOLD"){l.push("Nie potwierdzono aktualności ani pełnej odpowiedzi.","Pytanie wysłane do wyszukiwarki: "+r.query);if(r.search_state==="unavailable")l.push("Wyszukiwarka niedostępna. Nie ponawiam.");if(r.next_step?.kind==="new_explicit_goal_required")l.push("Brakujące pola wymagają osobnego zatwierdzonego wyszukania.")}
 const labels={observed_context_only:"odczytany kontekst",conflicting_declarations:"sprzeczne deklaracje",unknown:"brak odczytanego dowodu",unknown_limited:"niepełne dowody",observed_declarations:"odczytane deklaracje (niezależność niepotwierdzona)",single_publisher_domain:"deklaracja z jednej domeny"};
 for(const c of r.criteria||[]){l.push(c.id+": "+(labels[c.state]||"niepotwierdzone"));for(const e of c.evidence||[]){l.push(e.url,e.context);if(Number.isFinite(e.captured_ms))l.push("Odczyt: "+new Date(e.captured_ms).toISOString())}}
 return l.join("\\n");
}
function browser071ComparePreview(plan,question){return [...plan.goal.urls,question,...plan.goal.criteria.map(c=>c.id+": "+(c.kind==="measure"?c.text.join(" [liczba] "):c.text[0]))].join("\\n")}
function browser071FollowPreview(plan,question){return [plan.link.url+"#"+plan.link.fragment,question,plan.link.context].join("\\n")}
function browser071Lock(active){const controls=el("browser071-controls");controls.disabled=active;el("browser072-ceiling").disabled=active;controls.setAttribute("aria-busy",String(active));if(active)el("browser071-status").textContent="Trwa operacja przeglądarki…"}
async function browser071Work(fn){if(busy){el("browser071-status").textContent="Trwa operacja. Poczekaj na jej zakończenie.";return}busy=true;browser071Lock(true);try{await fn();el("browser071-status").textContent="Gotowe."}catch(e){el("browser071-status").textContent="Nie potwierdzono operacji: "+e.message}finally{browser071Lock(false);busy=false}}
function browser071Api(op,data={}){return api("browser066",{op,network_ceiling071:el("turn-ceiling071").value,...((op==="review_enable"||op==="review_status")?{}:{session:browser071Session}),...data})}
function browser072ScopeDraw(){const local=el("turn-ceiling071").value==="local_only",toggle=el("browser072-ceiling"),link=el("browser066-visual");toggle.textContent=local?"WWW: lokalnie (bez nowych połączeń)":"WWW: standardowo";toggle.setAttribute("aria-pressed",String(local));link.hidden=true;link.removeAttribute("href");const e=browser066Entry;if(!local&&e&&typeof e.visual==="string"){try{const u=new URL(e.visual);if(u.protocol==="https:"&&!u.username&&!u.password&&!u.search&&!u.hash&&(u.port===""||u.port==="443")){link.href=e.visual;link.hidden=false}}catch(_){} }}
el("browser066-visual").onclick=e=>{if(busy||el("turn-ceiling071").value==="local_only"){e.preventDefault();el("browser066-status").textContent="Nie otwieram nowego połączenia w tym zakresie."}};
el("browser072-ceiling").onclick=()=>browser071Work(async()=>{const select=el("turn-ceiling071"),old=select.value,next=old==="local_only"?"legacy":"local_only";if(next==="local_only"){select.value=next;browser072ScopeDraw()}try{const status=await api("browser066",{op:"review_status",network_ceiling071:next});if(status.enabled)browser071Draw(await api("browser066",{op:"review_scope_changed072",session:status.session,confirmation:true,network_ceiling071:next}));else browser071Draw(status);el("browser071-references").replaceChildren();browser071Offer=null;select.value=next;browser072ScopeDraw();el("browser066-status").textContent=next==="local_only"?"Tryb lokalny WWW i następnej wiadomości. Zachowane cytaty pozostają dostępne.":"Zakres standardowy WWW i następnej wiadomości. Nie uruchomiłem połączenia."}catch(e){if(next==="legacy")select.value=old;browser072ScopeDraw();throw e}});

el("browser071-review").addEventListener("toggle",()=>{if(el("browser071-review").open)browser071Work(async()=>browser071Draw(await browser071Api("review_status")))});
el("browser071-enable").onclick=()=>browser071Work(async()=>{if(confirm("Włączyć tymczasowy przegląd odczytanych publicznych źródeł? Stare odczyty bez dowodu nie mogą być przypięte."))browser071Draw(await browser071Api("review_enable",{confirmation:true}))});
el("browser071-disable").onclick=()=>browser071Work(async()=>{if(confirm("Usunąć tymczasowe cytaty i zakończyć przegląd?")){browser071Offer=null;el("browser071-references").replaceChildren();browser071Draw(await browser071Api("review_disable",{confirmation:true}))}});
el("browser071-pin").onclick=()=>browser071Work(async()=>{const r=await browser071Api("review_pin",{id:browser066Entry.id});if(confirm("Przypiąć dokładnie ten odczyt?\\n"+r.preview.url+"\\n"+r.preview.rows.join("\\n")))browser071Draw(await browser071Api("review_pin_approve",{token:r.token,display_sha:r.display_sha,confirmation:true}))});
el("browser071-compare").onclick=()=>browser071Work(async()=>{const ids=Array.from(el("browser071-pins").querySelectorAll("input:checked")).map(x=>x.value);const r=await browser071Api("review_compare",{ids,question:el("browser071-question").value,phrase:el("browser071-phrase").value,before:el("browser071-before").value,unit:el("browser071-unit").value,after:el("browser071-after").value});if(confirm("Porównać lokalnie te źródła i warunki?\\n"+browser071ComparePreview(r.plan,r.display_question)))browser071Draw(await browser071Api("review_compare_run",{token:r.token,plan_sha:r.plan_sha,confirmation:true}))});
el("browser071-revision").onclick=()=>browser071Work(async()=>{if(!browser071RevisionPin||!browser066Entry)return;const r=await browser071Api("review_revision_prepare",{id:browser066Entry.id,pin_id:browser071RevisionPin,question:el("browser071-question").value,phrase:el("browser071-phrase").value,before:el("browser071-before").value,unit:el("browser071-unit").value,after:el("browser071-after").value});const p=r.plan;const message=["Porównać dwa zachowane odczyty tego samego adresu bez internetu?",p.before.url,"Przed: "+new Date(p.before.captured_ms).toISOString()+" · "+p.before.raw_sha.slice(0,12),"Teraz: "+new Date(p.after.captured_ms).toISOString()+" · "+p.after.raw_sha.slice(0,12),r.display_question,...p.goal.criteria.map(c=>c.id+": "+(c.kind==="measure"?c.text.join(" [liczba] "):c.text[0])),"Tylko ograniczone zachowane cytaty, nie pełna zmiana strony."].join("\\n");if(confirm(message))browser071Draw(await browser071Api("review_revision_run",{token:r.token,plan_sha:r.plan_sha,confirmation:true}));});
el("browser071-links").onclick=()=>browser071Work(async()=>{const r=await browser071Api("review_links",{id:browser066Entry.id,root:el("browser071-root").value});browser071Offer=r.offer_token;const box=el("browser071-references");box.replaceChildren();for(const [i,row] of r.links.entries()){const b=document.createElement("button");b.textContent=row.label+" · "+row.url+"#"+row.fragment+"\\n"+row.context;b.onclick=()=>browser071Work(async()=>{const plan=await browser071Api("review_follow_prepare",{offer_token:r.offer_token,index:i,symbol:el("browser071-symbol").value,phrase:el("browser071-linkphrase").value});if(confirm((plan.network_required?"Odczytać jeden wskazany publiczny adres?":"Sprawdzić zachowaną sekcję bez internetu?")+"\\n"+browser071FollowPreview(plan.plan,plan.display_question))){browser071Draw(await browser071Api("review_follow_run",{token:plan.token,plan_sha:plan.plan_sha,confirmation:true}));box.replaceChildren()}});box.append(b)}});


el("browser071-typed-search").onclick=()=>browser071Work(async()=>{const fields=[];for(let i=1;i<=3;i++){const label=el("browser071-typed-label"+i).value.trim(),unit=el("browser071-typed-unit"+i).value.trim();if(label||unit)fields.push({label,unit})}const r=await browser071Api("review_typed_prepare",{question:el("browser071-typed-question").value,fields});const message=[r.question,"Publiczne zapytanie: "+r.plan.query,...r.plan.criteria.map(x=>x.prefix+(x.unit?"[liczba] "+x.unit:"[tekst]")),"Do 5 dokładnych publicznych odczytów, bez ponawiania zablokowanej wyszukiwarki."].join("\\n");if(confirm(message))browser071Draw(await browser071Api("review_typed_run",{token:r.token,plan_sha:r.plan_sha,confirmation:true}))});
let previewPaused=false,previewPages=[],previewIndex=-1,latestPreviewStatus="";
function resetPreview(){previewPages=[];previewIndex=-1;latestPreviewStatus="";previewPaused=false;const box=el("work-preview");box.hidden=true;box.open=false;el("work-preview-status").textContent="";drawPreview()}
function drawPreview(){
 const previewName=previewPaused?"podgląd wstrzymany":latestPreviewStatus;
 el("work-preview-live").textContent=previewName?" · "+previewName.slice(0,120):"";
 if(!previewPaused)el("work-preview-status").textContent=latestPreviewStatus;
 const current=previewPages[previewIndex]||null;
 el("work-preview-title").textContent=current?(current.title||"Odczytana strona"):"";
 el("work-preview-address").textContent=current?current.url:"";
 const visual=el("work-preview-open");visual.hidden=true;visual.removeAttribute("href");
 if(current&&typeof current.url==="string"){try{const u=new URL(current.url);if(u.protocol==="https:"&&!u.username&&!u.password&&!u.search&&!u.hash&&(u.port===""||u.port==="443")&&/^[a-z0-9.-]+[.][a-z]{2,}$/i.test(u.hostname)){visual.href=current.url;visual.hidden=false}}catch(e){}}

 el("work-preview-body").textContent=current?current.text:"";
 el("work-preview-pause").textContent=previewPaused?"Wznów podgląd":"Wstrzymaj podgląd";
 el("work-preview-prev").disabled=previewIndex<=0;
 el("work-preview-next").disabled=previewIndex+1>=previewPages.length;
 el("work-preview-count").textContent=previewPages.length===0?"Nie odczytano jeszcze strony.":("Odczyt "+(previewIndex+1)+" z "+previewPages.length+(previewPaused?" · podgląd wstrzymany":""));
 if(el("work-preview").open)el("chat-stream").scrollTop=el("chat-stream").scrollHeight
}
el("work-preview-pause").onclick=()=>{previewPaused=!previewPaused;if(!previewPaused)previewIndex=previewPages.length-1;drawPreview()};
el("work-preview-prev").onclick=()=>{if(previewIndex>0){previewIndex--;previewPaused=true;drawPreview()}};
el("work-preview-next").onclick=()=>{if(previewIndex+1<previewPages.length){previewIndex++;previewPaused=true;drawPreview()}};
function previewProgress(msg){latestPreviewStatus=msg;el("work-preview").hidden=false;drawPreview()}
function previewPage(page){if(previewPages.length===16){previewPages.shift();previewIndex=Math.max(0,previewIndex-1)}previewPages.push(page);if(!previewPaused||previewIndex<0)previewIndex=previewPages.length-1;el("work-preview").hidden=false;drawPreview()}
let activeResearch=null;
function researchButton(control){
 activeResearch=control;
 el("research-stop").hidden=!control;
 el("research-stop").disabled=!control;
}
el("research-stop").onclick=()=>{
 if(!activeResearch||activeResearch.signal.aborted)return;
 el("research-stop").disabled=true;
 status("Przerywam po bieżącej operacji sieciowej…");
 activeResearch.abort();
};
let activeGeneration059=null, preparingCoder067=false;
function modelButton059(control,preparing=false){
 activeGeneration059=control;preparingCoder067=!!control&&preparing;
 el("model-stop").textContent=preparingCoder067?"Przerwij przygotowanie modelu":"Przerwij odpowiedź";
 el("model-stop").title=preparingCoder067?"Przerwij przed uruchomieniem zadania kodowania":"Zatrzymaj tę odpowiedź i zwolnij model z pamięci";
 el("model-stop").hidden=!control;
 el("model-stop").disabled=!control;
 if(control)status("Lokalny model pisze odpowiedź…");
}
el("model-stop").onclick=()=>{
 if(!activeGeneration059||activeGeneration059.signal.aborted)return;
 el("model-stop").disabled=true;
 status(preparingCoder067?"Przerywam przygotowanie modelu…":"Przerywam odpowiedź i zwalniam model…");
 activeGeneration059.abort();
};
async function chatStream(text,network_ceiling071){
 if(!token||expired059)throw sessionLost059();
 pilot070Forget();
 const control=new AbortController();
 try{
 const response=await fetch("/api/chat_stream",{method:"POST",signal:control.signal,headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify({text,turn_epoch068:chatEpoch068,network_ceiling071}),credentials:"omit",cache:"no-store"});
 if(response.status===403)throw sessionLost059();
 if(!response.ok){let v=await response.json();throw Error(v.error||"Błąd "+response.status)}
 const reader=response.body.getReader(),decoder=new TextDecoder();let pending="",result=null;
 while(true){const {done,value}=await reader.read();pending+=decoder.decode(value||new Uint8Array(),{stream:!done});let lines=pending.split("\\n");pending=lines.pop();
  for(const line of lines){if(!line)continue;const event=JSON.parse(line);if(event.research_active===true)researchButton(control);if(event.research_active===false)researchButton(null);if(event.model_active===true)modelButton059(control,event.coder_preparing067===true);if(event.model_loading===true)status("Wczytuję lokalny model…");if(event.model_active===false)modelButton059(null);if(event.progress){status(event.progress);previewProgress(event.progress)}if(event.preview)previewPage(event.preview);if(event.error)throw Error(event.error);if(event.result)result=event.result}
  if(done)break;
 }
 if(!result)throw Error("Przerwano połączenie z Bobem. Sprawdź historię rozmowy.");return result;
 }catch(error){
  if(!control.signal.aborted)throw error;
  resetPreview();
  // This request runs after the single-threaded server has finished the
  // stopped stream. A completion that already won the race stays visible.
  const snapshot=await api("chat_history");
  const latest=snapshot.history[snapshot.history.length-1];
  snapshot.poll_status=latest?.role==="assistant"&&latest.content.startsWith("Odczyt przerwany.")
   ?"Odczyt przerwany.":latest?.role==="assistant"&&latest.content.startsWith("Odpowiedź przerwana.")
   ?"Odpowiedź przerwana.":"Sprawdź wynik ostatniej operacji w historii.";
  return snapshot;
 }finally{modelButton059(null);researchButton(null)}
}
function status(s){el("status").textContent=s;el("chat-progress").textContent=s}
function answer(s){el("answer").textContent=s;el("answer").classList.remove("muted")}
function render(items){
 currentProposals=items;
 const local=el("chat-local");local.replaceChildren();
 for(const item of items){const card=document.createElement("div");card.className="proposal";const title=document.createElement("p");title.textContent=item.undo?"Cofnięcie gotowe do zatwierdzenia":"Poprawka gotowa do zapisania";card.append(title);const detail=document.createElement("details");const summary=document.createElement("summary");summary.textContent="Szczegóły: "+item.path;detail.append(summary);const diff=document.createElement("pre");diff.textContent=item.diff;detail.append(diff);card.append(detail);const yes=document.createElement("button");yes.textContent=item.undo?"Cofnij poprawkę":item.group?"Zapisz grupę":"Zapisz poprawkę";yes.onclick=async()=>{if(busy||!confirm((item.undo?"Przywrócić oryginalną treść w ":"Zapisać zmianę w ")+item.path+"?"))return;try{const r=await api("apply",{id:item.id});render(r.proposals);if(r.history&&!chatSnapshot068(r))chatRender(r.history);status(r.blocked?"Zapis zatrzymany.":item.undo?"Cofnięto poprawkę.":"Zapisano poprawkę.")}catch(e){status(e.message)}};card.append(yes);const no=document.createElement("button");no.textContent="Odrzuć";no.className="secondary";no.onclick=async()=>{if(busy)return;try{render((await api("discard",{id:item.id})).proposals);status("Odrzucono.")}catch(e){status(e.message)}};card.append(no);local.append(card)}
 const box=el("proposals");box.replaceChildren();
 if(!items.length){box.textContent="Brak zmian do zatwierdzenia.";return;}
 for(const item of items){
  const block=document.createElement("div");block.className="proposal";
  const title=document.createElement("strong");title.textContent=item.path;block.append(title);
  const pre=document.createElement("pre");pre.textContent=item.diff;block.append(pre);
  const approve=document.createElement("button");approve.textContent=item.undo?"Zatwierdź cofnięcie":item.group?"Zatwierdź całą grupę":"Zatwierdź zapis";
  approve.addEventListener("click",async()=>{if(busy||!confirm((item.undo?"Przywrócić oryginalną treść w ":"Zapisać zmianę w ")+item.path+"?"))return;try{const r=await api("apply",{id:item.id});render(r.proposals);if(r.history&&!chatSnapshot068(r))chatRender(r.history);status(r.blocked?"Zapis zatrzymany.":item.group?"Zapisano całą grupę.":"Zapisano plik.");}catch(e){status(e.message)}});block.append(approve);
  const reject=document.createElement("button");reject.textContent="Odrzuć";reject.className="secondary";
  reject.addEventListener("click",async()=>{if(busy)return;try{render((await api("discard",{id:item.id})).proposals);status("Odrzucono propozycję.");}catch(e){status(e.message)}});block.append(reject);
  if(ghConnected&&!item.undo){const stage=document.createElement("button");stage.className="secondary";stage.textContent=item.group?"Przygotuj wspólny commit GitHub":"Przygotuj nową gałąź GitHub";stage.addEventListener("click",async()=>{if(busy)return;try{showPlan(await api("gh_plan_file",{id:item.id}));}catch(e){el("ghstatus").textContent=e.message;}});block.append(stage)}
  box.append(block);
 }
}
async function run(){
 if(busy||!el("task").value.trim())return;busy=true;el("send").disabled=true;status("Model pracuje…");
 try{const r=await api("task",{text:el("task").value});answer(r.answer);render(r.proposals);status("Gotowe.")}
 catch(e){answer(e.message);status("Przerwano.");}finally{busy=false;el("send").disabled=false;}
}
// Keep only four open previews and at most 8 MiB of base64 in the cache.
// A cleared conversation can reuse SQLite row IDs. Invalidate in-flight reads too.
let previewSession=0;
const openPreviews=new Map();
const MAX_PREVIEWS=4;
const MAX_CACHE_CHARS=8*1024*1024;
function rememberPreview(id,media){
 const size=item=>item.data.length;
 if(size(media)>MAX_CACHE_CHARS)return;
 previewCache.delete(id);previewCache.set(id,media);
 let total=0;for(const m of previewCache.values())total+=size(m);
 while(previewCache.size>MAX_PREVIEWS||total>MAX_CACHE_CHARS){
  const first=previewCache.keys().next().value;
  total-=size(previewCache.get(first));previewCache.delete(first);
 }
}
let previewDecodeQueue068=Promise.resolve();
async function loadChatPreview068(id,current){
 const response=await fetch("/api/chat_media",{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify({id,preview_only:true,binary_large068:true}),credentials:"omit",cache:"no-store"});
 if(response.status===403)throw sessionLost059();
 if(!response.ok){const failure=await response.json();throw Error(failure.error||"Podgląd niedostępny.")}
 if(response.headers.get("Content-Type")!=="image/png")return response.json();
 const length=Number(response.headers.get("Content-Length")),width=Number(response.headers.get("X-Bob-Preview-Width")),height=Number(response.headers.get("X-Bob-Preview-Height"));
 if(!Number.isInteger(length)||length<33||length>6*1024*1024||!Number.isInteger(width)||!Number.isInteger(height)||Math.min(width,height)<1||Math.max(width,height)>2048||Math.max(width,height)<=768)throw Error("Nieprawidłowy podgląd PNG.");
 const original=await response.blob();
 if(original.size!==length||original.type!=="image/png")throw Error("Niepełny podgląd PNG.");
 if(!current())return null;
 const scale=Math.min(1,768/Math.max(width,height)),w=Math.max(1,Math.round(width*scale)),h=Math.max(1,Math.round(height*scale));
 const resize=async()=>{
  if(!current()||typeof createImageBitmap!=="function")return null;
  let bitmap=null,canvas=null;
  try{
   bitmap=await createImageBitmap(original,{resizeWidth:w,resizeHeight:h,resizeQuality:"medium"});
   if(bitmap.width!==w||bitmap.height!==h)throw Error("Niepotwierdzony wymiar podglądu.");
   if(!current())return null;
   canvas=document.createElement("canvas");canvas.width=w;canvas.height=h;
   const ctx=canvas.getContext("2d");if(!ctx)throw Error("Brak pomniejszonego podglądu.");
   ctx.drawImage(bitmap,0,0);
   return await new Promise(resolve=>canvas.toBlob(resolve,"image/png"));
  }catch(e){return null}
  finally{if(bitmap)bitmap.close();if(canvas){canvas.width=0;canvas.height=0}}
 };
 // Browser decoders may temporarily expand the original before scaling.
 // Keep one large resize in flight; stale rows skip work after clear/eviction.
 const pending=previewDecodeQueue068.then(resize,resize);
 previewDecodeQueue068=pending.then(()=>{},()=>{});
 const thumbnail=await pending;
 // If this browser cannot resize, retain the exact downloadable file and
 // make the limited preview explicit; never silently decode a full image.
 return current()?{original,thumbnail,has_archive:response.headers.get("X-Bob-Has-Archive")==="1"}:null;
}
function attachChatPreview(node,row,initial){
 const id=row.media_id,session=previewSession;
 const open=document.createElement("button");
 open.className="secondary";open.type="button";open.textContent="Pokaż podgląd";
 const panel=document.createElement("div");
 node.append(open,panel);
 let generation=0,localUrls=[];
 function release(keepCache=false){
  generation++;panel.replaceChildren();open.hidden=false;
  for(const url of localUrls)URL.revokeObjectURL(url);
  localUrls=[];
  openPreviews.delete(id);if(!keepCache)previewCache.delete(id);
 }
 const load=async()=>{
  if(!node.isConnected||session!==previewSession||open.hidden)return;
  const stamp=++generation;
  while(openPreviews.size>=MAX_PREVIEWS)openPreviews.values().next().value();
  openPreviews.set(id,release);
  open.hidden=true;
  const current=()=>stamp===generation&&session===previewSession&&node.isConnected;
  try{
   const media=previewCache.get(id)||await loadChatPreview068(id,current);
   if(!media||!current())return;
   if(!media.original)rememberPreview(id,media);
   const img=document.createElement("img");
   img.alt="Wygenerowany obraz";
   img.onload=()=>{if(current()&&initial&&node===el("chat-history").lastElementChild)
                     placeLatestReply()};
   let downloadUrl;
   if(media.original){
    downloadUrl=URL.createObjectURL(media.original);localUrls.push(downloadUrl);
    if(media.thumbnail){img.src=URL.createObjectURL(media.thumbnail);localUrls.push(img.src)}
    else{const note=document.createElement("p");note.textContent="Pomniejszony podgląd niedostępny. Oryginał PNG można pobrać.";panel.append(note)}
   }else{img.src="data:image/png;base64,"+media.data;downloadUrl=img.src}
   const a=document.createElement("a");
   a.textContent=row.comparison_png?"Zapisz porównanie PNG":row.diff_png?"Zapisz mapę różnic":row.resized_png?"Zapisz kopię PNG":"Zapisz obraz (PNG)";
   a.download=row.comparison_png?"Bob-porownanie.png":row.diff_png?"Bob-roznice.png":row.resized_png?"Bob-kopia.png":"LokalnyAgentAI-obraz.png";
   a.href=downloadUrl;
   if(!media.original||media.thumbnail)panel.append(img);
   panel.append(a);
   if(media.has_archive){
    const zip=document.createElement("a");zip.textContent="Zapisz pliki (ZIP)";zip.href="#";
    let downloading=false;
    zip.onclick=async(event)=>{
     event.preventDefault();if(downloading||!current()||expired059)return;
     downloading=true;zip.setAttribute("aria-disabled","true");
     try{
      const response=await fetch("/api/chat_archive",{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify({id}),credentials:"omit",cache:"no-store"});
      if(response.status===403)throw sessionLost059();
      if(!response.ok){const error=await response.json();throw Error(error.error||"Archiwum niedostępne.");}
      const length=Number(response.headers.get("Content-Length"));
      if(response.headers.get("Content-Type")!=="application/zip"||!Number.isInteger(length)||length<1||length>8*1024*1024)throw Error("Nieprawidłowe archiwum.");
      const blob=await response.blob();if(blob.size!==length||blob.type!=="application/zip")throw Error("Niepełne archiwum.");
      if(!current())return; // history cleared or row replaced while reading
      const url=URL.createObjectURL(blob),link=document.createElement("a");
      link.href=url;link.download="LokalnyAgentAI-wynik.zip";document.body.append(link);link.click();link.remove();
      setTimeout(()=>URL.revokeObjectURL(url),2000);
     }catch(e){if(current())status(e.message)}
     finally{downloading=false;zip.removeAttribute("aria-disabled")}
    };
    panel.append(zip);
   }
  }catch(e){if(current()){release();open.textContent="Spróbuj ponownie otworzyć podgląd"}}
 };
 open.onclick=load;
 if(initial)queueMicrotask(load);
}
function chatPhotoDraft(node,recipe){
 const json=JSON.stringify(recipe,null,2);
 const details=document.createElement("details"), summary=document.createElement("summary"), code=document.createElement("pre");
 summary.textContent="Sprawdź opis obrazu";code.textContent=json;details.append(summary,code);node.append(details);
 const link=document.createElement("a");link.textContent="Zapisz opis obrazu (JSON)";link.download="photo.json";
 link.href="data:application/json;charset=utf-8,"+encodeURIComponent(json);node.append(link);
 const button=document.createElement("button");
 button.type="button";button.textContent="Wypełnij formularz SD-Turbo";node.append(button);
 button.onclick=()=>{
  if(busy||!node.isConnected)return;
  const field=el("photo-task");
  if(field.value.trim()&&field.value!==recipe.prompt&&!confirm("Zastąpić poprzedni opis w formularzu obrazu?"))return;
  resetPhotoPlan();
  field.value=recipe.prompt;el("photo-seed").value=String(recipe.seed);el("photo-steps").value=String(recipe.steps);
  el("photo-image").removeAttribute("src");el("photo-image").style.display="none";
  el("photo-result").textContent="Sprawdź opis i wybierz „Przygotuj zadanie obrazu”.";
  showTools(true);field.focus();field.scrollIntoView({block:"center"});
 };
}
function sketchCommand(node,text){
 if(busy||!node.isConnected)return;
 const field=el("chat-input");
 if(field.value.trim()){status("W polu wiadomości jest już tekst. Nie zastępuję go.");return;}
 field.value=text;
 field.dispatchEvent(new Event("input",{bubbles:true}));el("chat-send").click();
}
function chatPbrControls(node,mode){
 const add=(label,command)=>{
  const button=document.createElement("button");
  button.type="button";button.textContent=label;
  button.onclick=()=>sketchCommand(node,command);node.append(button);
 };
 if(mode==="sphere"||mode==="both")add("Pokaż na kuli","Pokaż ostatni materiał PBR na kuli");
 if(mode==="both")add("Pokaż na szkicu 3D","Pokaż ostatni materiał PBR na szkicu 3D");
 if(mode==="restore")add("Wróć do szkicu","Pokaż ostatni szkic 3D");
}
function chatLod067(node,item){
 if(!/^[a-f0-9]{24}$/.test(item.job_id)||!item.recipe)return;
 const label=document.createElement("label"),engine=document.createElement("input"),button=document.createElement("button"),note=document.createElement("div");
 label.textContent="Zaufany Blender do uproszczenia LOD";engine.type="text";engine.autocomplete="off";engine.value=el("creative-engine").value;engine.placeholder=el("creative-engine").placeholder;label.append(engine);
 button.type="button";button.textContent="Uprość model LOD lokalnie";note.className="notice";note.setAttribute("role","status");node.append(label,button,note);
 button.onclick=async()=>{if(busy||!node.isConnected)return;const path=engine.value.trim();
  if(!path){engine.focus();note.textContent="Podaj ścieżkę do zainstalowanego Blendera.";return;}
  if(!confirm("Uprościć potwierdzony model lokalnie za pomocą Blender? Nic nie zostanie wysłane do internetu."))return;
  busy=true;button.disabled=true;el("chat-send").disabled=true;note.textContent="Blender upraszcza i sprawdza model…";
  try{const result=await api("chat_lod067",{job_id:item.job_id,engine:path,confirmation:true});await chatResult(result);status("Praca LOD zakończona.");}
  catch(e){note.textContent=e.message;status("Wynik LOD niepotwierdzony.");}
  finally{busy=false;button.disabled=false;el("chat-send").disabled=false;}
 };
}
function chatSceneRender066(node,item){
 if(!/^[a-f0-9]{24}$/.test(item.job_id)||!item.recipe)return;
 const label=document.createElement("label"),engine=document.createElement("input"),button=document.createElement("button"),note=document.createElement("div");
 label.textContent="Zaufany Blender do renderu sceny";engine.type="text";engine.autocomplete="off";engine.value=el("creative-engine").value;engine.placeholder=el("creative-engine").placeholder;label.append(engine);
 button.type="button";button.textContent="Wyrenderuj obraz sceny lokalnie";note.className="notice";note.setAttribute("role","status");node.append(label,button,note);
 button.onclick=async()=>{if(busy||!node.isConnected)return;const path=engine.value.trim();
  if(!path){engine.focus();note.textContent="Podaj ścieżkę do zainstalowanego Blendera.";return;}
  if(!confirm("Wyrenderować potwierdzony model lokalnie za pomocą Blender? Nic nie zostanie wysłane do internetu."))return;
  busy=true;button.disabled=true;el("chat-send").disabled=true;note.textContent="Blender renderuje obraz 512 × 512…";
  try{const result=await api("chat_scene_render066",{job_id:item.job_id,engine:path,confirmation:true});await chatResult(result);status("Render sceny gotowy.");}
  catch(e){note.textContent=e.message;status("Render sceny niepotwierdzony.");}
  finally{busy=false;button.disabled=false;el("chat-send").disabled=false;}
 };
}
function chatBlender(node,item){
 if(!/^[a-f0-9]{24}$/.test(item.job_id)||!item.recipe)return;
 const json=JSON.stringify(item.recipe,null,2);
 const details=document.createElement("details"), summary=document.createElement("summary"), code=document.createElement("pre");
 summary.textContent="Sprawdź receptę 3D";code.textContent=json;details.append(summary,code);node.append(details);
 const link=document.createElement("a");link.textContent="Zapisz receptę 3D (JSON)";link.download="recipe.json";
 link.href="data:application/json;charset=utf-8,"+encodeURIComponent(json);node.append(link);
 if(!item.pbr){
  const glb=document.createElement("button"),glbNote=document.createElement("div");
  glb.type="button";glb.textContent="Zapisz szkic jako GLB";glbNote.setAttribute("role","status");
  glb.onclick=async()=>{
   if(busy||!node.isConnected)return;
   busy=true;glb.disabled=true;el("chat-send").disabled=true;
   glbNote.textContent="Tworzę lokalny model szkicu…";
   try{
    const r=await api("chat_sketch_glb",{job_id:item.job_id});
    if(!node.isConnected)return;
    const a=document.createElement("a");a.textContent="Pobierz GLB szkicu";a.download=r.name;a.href="data:model/gltf-binary;base64,"+r.data;glbNote.replaceChildren(a);
    glbNote.append(document.createTextNode(" · Przybliżone bryły i powierzchnie szkicu, bez Blendera."));
   }catch(e){glbNote.textContent=e.message;}
   finally{busy=false;glb.disabled=false;el("chat-send").disabled=false;}
  };
  node.append(glb,glbNote);
 }
 if(!item.recover&&!item.pbr){
  const view=document.createElement("select"),preview=document.createElement("button");
  view.setAttribute("aria-label","Kierunek szkicu 3D");
  for(const name of ["z ukosa","z przodu","z tyłu","z lewej","z prawej","z góry"]){
   const option=document.createElement("option");option.textContent=name;view.append(option);
  }
  preview.type="button";preview.textContent="Pokaż szkic 3D";
  preview.onclick=()=>sketchCommand(node,"Pokaż ostatni szkic 3D "+view.value);
  node.append(view,preview);
 }
 const label=document.createElement("label"),engine=document.createElement("input");
 label.textContent="Ścieżka do zaufanego Blendera";engine.type="text";engine.autocomplete="off";
 engine.value=el("creative-engine").value;engine.placeholder=el("creative-engine").placeholder;
 engine.style.boxSizing="border-box";label.append(engine);node.append(label);
 const button=document.createElement("button"),note=document.createElement("div");
 const recover=item.recover===true;
 if(recover)label.remove();
 button.type="button";button.textContent=recover?"Odzyskaj zapisany model":"Wyrenderuj lokalnie";
 note.className="notice";note.setAttribute("role","status");node.append(button,note);
 button.onclick=async()=>{
  if(busy||!node.isConnected)return;
  const path=engine.value.trim();
  if(!recover&&!path){engine.focus();note.textContent="Podaj ścieżkę do zainstalowanego Blendera.";return;}
  if(recover&&!confirm("Dołączyć model zapisany przed przerwaniem pracy? Sprawdzę pliki bez uruchamiania Blendera."))return;
  const target=item.pbr?"Wyrenderować model z potwierdzonymi mapami PBR?":"Wygenerować ten model lokalnie?";
  if(!recover&&!confirm(target+" Uruchomię dołączony skrypt w Blenderze z "+path+"."))return;
  busy=true;button.disabled=true;el("chat-send").disabled=true;
  note.textContent=recover?"Sprawdzam zapisany wynik…":"Blender buduje model i renderuje podgląd…";
  try{
   const result=await api("chat_blender_render",{job_id:item.job_id,engine:recover?"":path,recover:recover,confirmation:true});
   await chatResult(result);status("Model gotowy.");
  }catch(e){note.textContent=e.message;status("Renderowanie niepotwierdzone.");}
  finally{busy=false;button.disabled=false;el("chat-send").disabled=false;}
 };
}
function placeLatestReply(){
 const stream=el("chat-stream"), node=el("chat-history").lastElementChild;
 if(node && node.classList.contains("assistant") && !el("chat-local").childElementCount &&
    !el("chat-action").childElementCount && node.offsetHeight+32>stream.clientHeight){
  const y=node.getBoundingClientRect().top-stream.getBoundingClientRect().top;
  stream.scrollTop=Math.max(0,stream.scrollTop+y-6);
 }else stream.scrollTop=stream.scrollHeight;
}
function chatRender(rows){
 // Revoke object URLs even when a row is replaced by a fresh history render.
 while(openPreviews.size)openPreviews.values().next().value(true);
 const initialIds=new Set((rows||[]).filter(r=>r.media_id).slice(-MAX_PREVIEWS).map(r=>r.media_id));
 for(const id of previewCache.keys())if(!initialIds.has(id))previewCache.delete(id);
 el("chat-starters").open=false;el("chat-starter-options").replaceChildren();el("chat-recall").replaceChildren();
 const box=el("chat-history");box.replaceChildren();if(!(rows||[]).length){let welcome=document.createElement("h2");welcome.textContent="Cześć! W czym mogę pomóc?";box.append(welcome);}
 for(const row of rows||[]){const node=document.createElement("div");node.className="bubble "+(row.role==="user"?"user":"assistant");const msg=document.createElement("div");msg.textContent=row.content;const sources=Array.isArray(row.sources)?row.sources.filter(u=>typeof u==="string"&&u.startsWith("https://")).slice(0,9):[];if(sources.length){const marker="Źródła odczytane przez Boba:";const idx=msg.textContent.indexOf(marker);if(idx>=0)msg.textContent=msg.textContent.slice(0,idx).trim();}node.append(msg);
  if(sources.length){for(const [i,url] of sources.entries()){const number=Number.isInteger(row.source_numbers?.[i])&&row.source_numbers[i]>0?row.source_numbers[i]:i+1;const button=document.createElement("button");button.className="secondary";button.textContent="Otwórz źródło "+number+" · "+new URL(url).hostname;button.title=url;button.onclick=async()=>{if(busy)return;busy=true;el("chat-send").disabled=true;status("Odczytuję źródło…");resetPreview();try{const r=await api("chat_send",{text:"Otwórz "+url});await chatResult(r);status("Gotowe.")}catch(e){status(e.message)}finally{busy=false;el("chat-send").disabled=false}};node.append(button);const visual=document.createElement("a");visual.textContent="Zobacz stronę S"+number+" (nowa karta)";visual.href=url;visual.target="_blank";visual.rel="noopener noreferrer";visual.referrerPolicy="no-referrer";visual.title=url;node.append(visual);if(Array.isArray(row.saved_browser067)&&row.saved_browser067.includes(number)&&Number.isInteger(row.saved_browser_message067)){const saved=document.createElement("button");saved.className="secondary";saved.textContent="Zachowany odczyt S"+number+" w WWW";saved.onclick=()=>{if(busy||node!==box.lastElementChild)return;browser066ShowPanel();browser066Act("source067",{message:row.saved_browser_message067,number,url})};node.append(saved);}}}
  if(Array.isArray(row.unread_feed_links)){for(const entry of row.unread_feed_links.slice(0,5)){if(!Number.isInteger(entry.number)||entry.number<1||entry.number>5||typeof entry.url!=="string"||!entry.url.startsWith("https://"))continue;const visual=document.createElement("a");visual.textContent="Zobacz artykuł "+entry.number+" (nieodczytany, nowa karta)";visual.href=entry.url;visual.target="_blank";visual.rel="noopener noreferrer";visual.referrerPolicy="no-referrer";visual.title=entry.url;visual.onclick=ev=>{if(busy||node!==box.lastElementChild)ev.preventDefault()};node.append(visual);}}
  if(Array.isArray(row.tool_catalog058)){for(const entry of row.tool_catalog058.slice(0,8)){if(typeof entry.label!=="string"||typeof entry.message!=="string"||entry.message.length>300)continue;const button=document.createElement("button");button.type="button";button.className="secondary";button.textContent=entry.label;button.onclick=()=>{if(busy||node!==box.lastElementChild)return;const input=el("chat-input");if(input.value.trim()){status("W polu wiadomości jest już tekst. Nie zastępuję go.");return;}input.value=entry.message;input.focus();status("Przykład w polu wiadomości. Dostosuj i wyślij, kiedy chcesz.");};node.append(button);}}
  if(row.unmet_choice075){
   const item=row.unmet_choice075,note=document.createElement("div");note.setAttribute("role","status");
   if(item.state==="choice"&&typeof item.token==="string"&&Number.isSafeInteger(item.epoch)){
    const info=document.createElement("div");info.textContent="Poprzedni cel nie został wykonany. Wybierz tylko zakres dalszej rozmowy; żadne narzędzie nie wystartuje.";
    const same=document.createElement("button"),discard=document.createElement("button");same.type=discard.type="button";same.textContent="Kontynuuj ten sam cel";discard.textContent="Zakończ ten cel";discard.className="secondary";
    const decide=async(choice)=>{
     if(busy||expired059||!node.isConnected||node!==box.lastElementChild)return;
     const input=el("chat-input");if(input.value.trim()){note.textContent="Masz rozpoczętą wiadomość. Najpierw ją wyślij lub usuń z pola.";return;}
     if(item.epoch!==chatEpoch068){note.textContent="Ten wybór nie jest już aktualny.";return;}
     busy=true;same.disabled=discard.disabled=true;el("chat-send").disabled=true;input.disabled=true;
     try{const r=await api("chat_unmet_choice075",{token:item.token,choice,confirmation:true,draft:"",turn_epoch068:item.epoch});await chatResult(r);}
     catch(error){note.textContent=error.message;}
     finally{busy=false;same.disabled=discard.disabled=false;el("chat-send").disabled=false;input.disabled=false;}
    };
    same.onclick=()=>decide("continue");discard.onclick=()=>decide("discard");node.append(info,same,discard,note);
   }else if(item.state==="selected"&&typeof item.goal==="string"&&Array.isArray(item.confirmed)){
    note.textContent=item.notice+" · Cel: "+item.goal+" · Potwierdzone nawiązanie (bez uruchamiania): "+item.confirmed.join(" • ");node.append(note);
   }else if(item.state==="discarded"){note.textContent=item.notice;node.append(note);}
  }
  if(row.local_photo)chatPhotoDraft(node,row.local_photo);
  if(row.silhouette_glb){
   const b=document.createElement("button"),note=document.createElement("div");b.textContent="Zapisz sylwetkę jako GLB";note.setAttribute("role","status");
   b.onclick=async()=>{if(busy)return;busy=true;b.disabled=true;el("chat-send").disabled=true;
    try{const r=await api("chat_silhouette_glb",{});const a=document.createElement("a");a.textContent="Pobierz GLB sylwetki";a.download=r.name;a.href="data:model/gltf-binary;base64,"+r.data;note.replaceChildren(a);}
    catch(e){note.textContent=e.message;}finally{busy=false;b.disabled=false;el("chat-send").disabled=false;}};
   node.append(b,note);
  }
  if(row.local_app064){
   const b=document.createElement("button"),close=document.createElement("button"),panel=document.createElement("div");
   b.textContent="Otwórz podgląd programu";close.textContent="Zamknij podgląd";close.hidden=true;
   close.onclick=()=>{panel.replaceChildren();close.hidden=true;b.hidden=false};
   b.onclick=async()=>{if(!node.isConnected||node!==box.lastElementChild)return;b.disabled=true;
    try{const r=await api("local_app_preview064",{});if(!node.isConnected)return;
     if(!/^[A-Za-z0-9_-]{32,64}$/.test(r.ticket))throw Error("Nieprawidłowy podgląd.");
     const note=document.createElement("p");note.textContent="Tryb próbny, bez zapisu i eksportu CSV.";
     const frame=document.createElement("iframe");frame.title="Odizolowany podgląd programu";frame.className="local-app-preview";frame.setAttribute("sandbox","allow-scripts");frame.src="/preview/"+r.ticket;
     panel.replaceChildren(note,frame);b.hidden=true;close.hidden=false;
    }catch(e){panel.textContent=e.message;}finally{b.disabled=false}
   };node.append(b,close,panel);if(row.local_app_auto064)queueMicrotask(()=>b.click());
  }
  if(row.local_lod067)chatLod067(node,row.local_lod067);
  if(row.local_scene_render066)chatSceneRender066(node,row.local_scene_render066);
  if(row.local_blender)chatBlender(node,row.local_blender);
  if(row.pbr_controls)chatPbrControls(node,row.pbr_controls);
  if(typeof row.table_csv==="string"&&row.table_csv.length<=6000){const a=document.createElement("a");a.textContent="Zapisz tabelę (CSV)";a.download="Bob-tabela.csv";a.href="data:text/csv;charset=utf-8,"+encodeURIComponent(row.table_csv);node.append(a);}
  if(typeof row.conversation_report==="string"&&row.conversation_report.length<=11000){const a=document.createElement("a");a.textContent="Zapisz rozmowę (TXT)";a.download="Bob-rozmowa.txt";a.href="data:text/plain;charset=utf-8,"+encodeURIComponent(row.conversation_report);node.append(a);}
  if(typeof row.research_report==="string"&&row.research_report.length<=12000){const a=document.createElement("a");a.textContent="Zapisz raport źródeł (TXT)";a.download="Bob-zrodla.txt";a.href="data:text/plain;charset=utf-8,"+encodeURIComponent(row.research_report);node.append(a);}
  if(typeof row.table_xlsx069==="string"&&row.table_xlsx069.length<=174764){const a=document.createElement("a");a.textContent="Zapisz arkusz Excel (XLSX)";a.download="Bob-arkusz.xlsx";a.href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,"+row.table_xlsx069;node.append(a);}
  if(typeof row.draft_print_html069==="string"&&row.draft_print_html069.length<=48000){const a=document.createElement("a");a.textContent="Zapisz dokument do druku (HTML)";a.download="Bob-dokument.html";a.href="data:text/html;charset=utf-8,"+encodeURIComponent(row.draft_print_html069);node.append(a);}
  if(typeof row.goal_report_html==="string"&&row.goal_report_html.length<=48000){const a=document.createElement("a");a.textContent="Zapisz raport lokalny (HTML)";a.download="Bob-raport-lokalny.html";a.href="data:text/html;charset=utf-8,"+encodeURIComponent(row.goal_report_html);node.append(a);}
  if(row.docx_import069&&Number.isInteger(row.docx_import069.id)&&row.docx_import069.id>0&&["import","import_build"].includes(row.docx_import069.mode)){
   const id=row.docx_import069.id,mode=row.docx_import069.mode,button=document.createElement("button"),picker=document.createElement("input"),note=document.createElement("div");
   button.type="button";button.textContent=mode==="import_build"?"Wybierz ZIP źródeł i przygotuj APK":"Wybierz ZIP źródeł czytnika";
   picker.type="file";picker.accept=".zip,application/zip";picker.hidden=true;picker.setAttribute("aria-label","ZIP źródeł czytnika DOCX");note.setAttribute("role","status");
   button.onclick=()=>{if(!busy&&node.isConnected&&node===box.lastElementChild&&!expired059)picker.click()};
   picker.onchange=async()=>{
    const file=picker.files?.[0];picker.value="";
    if(!file||busy||!node.isConnected||node!==box.lastElementChild||expired059)return;
    if(file.size<1||file.size>65536){note.textContent="Wybierz oryginalny ZIP źródeł Boba (maks. 64 KiB).";return;}
    const epoch=chatEpoch068;busy=true;button.disabled=true;el("chat-send").disabled=true;
    try{
     const bytes=new Uint8Array(await file.arrayBuffer());if(bytes.length!==file.size||!node.isConnected||node!==box.lastElementChild)throw Error("Wybór nie jest już aktualny.");
     let binary="";for(const v of bytes)binary+=String.fromCharCode(v);
     status("Sprawdzam lokalny ZIP źródeł…");
     const r=await api("chat_docx_import069",{id,data:btoa(binary),turn_epoch068:epoch});
     await chatResult(r);status("Gotowe.");
    }catch(error){note.textContent=error.message;}finally{busy=false;button.disabled=false;el("chat-send").disabled=false;}
   };node.append(button,picker,note);
  }
  if(row.local_bundle069&&Number.isInteger(row.local_bundle069.id)&&row.local_bundle069.id>0){
   const id=row.local_bundle069.id,link=document.createElement("a");link.href="#";link.textContent="Zapisz lokalną kopię (ZIP)";
   let downloading=false;link.onclick=async(e)=>{
    e.preventDefault();if(downloading||!node.isConnected||expired059)return;downloading=true;link.setAttribute("aria-disabled","true");
    try{const response=await fetch("/api/chat_archive",{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify({id}),credentials:"omit",cache:"no-store"});
     if(response.status===403)throw sessionLost059();if(!response.ok){const error=await response.json();throw Error(error.error||"Kopia niedostępna.");}
     const length=Number(response.headers.get("Content-Length"));if(response.headers.get("Content-Type")!=="application/zip"||!Number.isInteger(length)||length<1||length>4259840)throw Error("Nieprawidłowa kopia ZIP.");
     const blob=await response.blob();if(blob.size!==length||blob.type!=="application/zip"||!node.isConnected)return;
     const u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download="Bob-kopia.zip";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);
    }catch(error){if(node.isConnected)status(error.message)}finally{downloading=false;link.removeAttribute("aria-disabled")}
   };node.append(link);
  }
  if(row.app_archive069&&Number.isInteger(row.app_archive069.id)&&row.app_archive069.id>0&&["source_ready","apk_ready"].includes(row.app_archive069.state)){
   const id=row.app_archive069.id,state=row.app_archive069.state,form=row.app_archive069.app_type==="form",calc=row.app_archive069.app_type==="calc",timer=row.app_archive069.app_type==="timer",compose=row.app_archive069.app_type==="compose";
   for(const apk of state==="apk_ready"?[true,false]:[false]){
    const link=document.createElement("a");link.href="#";
    link.textContent=apk?(form?"Pobierz APK formularza":calc?"Pobierz APK kalkulatora":timer?"Pobierz APK minutnika":compose?"Pobierz APK formularza z obliczeniami":"Pobierz APK czytnika"):state==="apk_ready"?"Zapisz APK, źródła i raport (ZIP)":(form?"Zapisz źródła formularza (ZIP)":calc?"Zapisz źródła kalkulatora (ZIP)":timer?"Zapisz źródła minutnika (ZIP)":compose?"Zapisz źródła formularza z obliczeniami (ZIP)":"Zapisz źródła programu (ZIP)");
    let downloading=false;link.onclick=async(e)=>{
     e.preventDefault();if(downloading||!node.isConnected||expired059)return;
     downloading=true;link.setAttribute("aria-disabled","true");
     try{
      const response=await fetch("/api/chat_app_archive069",{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify({id,apk}),credentials:"omit",cache:"no-store"});
      if(response.status===403)throw sessionLost059();
      if(!response.ok){const error=await response.json();throw Error(error.error||"Plik aplikacji niedostępny.");}
      const type=apk?"application/vnd.android.package-archive":"application/zip",length=Number(response.headers.get("Content-Length")),limit=apk?2*1024*1024:8*1024*1024;
      if(response.headers.get("Content-Type")!==type||!Number.isInteger(length)||length<1||length>limit)throw Error("Nieprawidłowy plik aplikacji.");
      const blob=await response.blob();if(blob.size!==length||blob.type!==type)throw Error("Niepełny plik aplikacji.");
      if(!node.isConnected)return;
      const u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download=apk?(form?"Bob-Form.apk":calc?"Bob-Calc.apk":timer?"Bob-Timer.apk":compose?"Bob-Ledger.apk":"Bob-DOCX.apk"):state==="apk_ready"?(form?"Bob-Form-build.zip":calc?"Bob-Calc-build.zip":timer?"Bob-Timer-build.zip":compose?"Bob-Ledger-build.zip":"Bob-DOCX-build.zip"):(form?"Bob-Form-source.zip":calc?"Bob-Calc-source.zip":timer?"Bob-Timer-source.zip":compose?"Bob-Ledger-source.zip":"Bob-DOCX-source.zip");document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);
     }catch(error){if(node.isConnected)status(error.message)}finally{downloading=false;link.removeAttribute("aria-disabled")}
    };node.append(link);
   }
  }
  if(row.media_id)attachChatPreview(node,row,initialIds.has(row.media_id));
  if(row.result_url){const a=document.createElement("a");a.textContent="Pliki wynikowe";a.href=row.result_url;a.target="_blank";a.rel="noopener noreferrer";node.append(a)}
  box.append(node)
 }placeLatestReply();
}
async function chatResult(r){
 docx076RetireView(r.chat_epoch068);
 if(r.poll_status)status(r.poll_status);
 if(r.recovery_done||(r.run_id&&!r.recovery))el("chat-action").replaceChildren();
 if(r.recovery)chatRecovery(r.recovery);
 if(r.history&&!chatSnapshot068(r))chatRender(r.history);
 if(r.recovery_copy&&r.recovery_copy.name==="Bob-kopia-odzyskiwania.zip"&&typeof r.recovery_copy.data==="string"&&r.recovery_copy.data.length<140000){
  const node=el("chat-history").lastElementChild;if(node){const link=document.createElement("a");link.textContent="Pobierz kopię odzyskiwania (ZIP)";link.download=r.recovery_copy.name;link.href="data:application/zip;base64,"+r.recovery_copy.data;node.append(link);}
 }
 if(r.proposals)render(r.proposals);
 if(r.diagnosis_details){el("diagnosis-info").hidden=false;el("diagnosis-info").open=false;el("diagnosis-detail").textContent=r.diagnosis_details;}
 if(r.plan)chatPlan(r.plan);
 if(r.material_job)materialId=r.material_job;
 if(r.history||r.plan||r.recovery||r.proposals)placeLatestReply();
 if(r.frame||r.frame_notice)turn070Render(r);
 programHandoff071Render(r.program_handoff071);
}
function programHandoff071Render(info){
 const old=el("chat-action").querySelector("[data-program-handoff071]");if(old)old.remove();
 if(!info||typeof info.token!=="string"||!Array.isArray(info.actions))return;
 const box=document.createElement("div");box.dataset.programHandoff071="1";el("chat-action").append(box);
 for(const action of info.actions){
  if(!["build","download"].includes(action))continue;
  const b=document.createElement("button");b.type="button";b.textContent=action==="build"?"Zbuduj lokalny APK testowy":"Pobierz te źródła ZIP";box.append(b);
  b.onclick=async()=>{if(busy||!b.isConnected||!token||expired059)return;busy=true;for(const x of box.querySelectorAll("button"))x.disabled=true;
   try{const r=await fetch("/api/pilot071_program_handoff_select",{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify({token:info.token,action,confirmation:true}),credentials:"omit",cache:"no-store"});
    if(r.status===403)throw sessionLost059();
    if(!r.ok||!r.headers.get("Content-Type").startsWith("application/zip")){const x=await r.json();throw Error(x.message||x.error||"Nie potwierdziłem wyniku.");}
    const u=URL.createObjectURL(await r.blob()),a=document.createElement("a");a.href=u;a.download=action==="build"?"Bob-program-test-build.zip":"Bob-program-source.zip";a.click();setTimeout(()=>URL.revokeObjectURL(u),10000);status(action==="build"?"Pobrano testowy pakiet APK. Nie instaluję.":"Pobrano potwierdzone źródła.");
   }catch(e){status(e.message)}finally{busy=false;box.remove();}
  };
 }
}
function chatRecovery(data){
 const box=el("chat-action");box.replaceChildren();
 const message=document.createElement("p");message.textContent="Nie wysyłam ponownego zlecenia. "+(data.paused?"Automatyczne sprawdzanie wstrzymane.":"Sprawdzam istniejące wykonanie.");box.append(message);
 for(const id of data.candidates||[]){const b=document.createElement("button");b.textContent="Wybierz wykonanie "+id;box.append(b);b.onclick=async()=>{if(busy||!confirm("Sprawdzić istniejące wykonanie "+id+"?"))return;busy=true;try{await chatResult(await api("chat_recovery_choose",{id,confirmation:"TAK"}))}catch(e){status(e.message)}finally{busy=false}}}
 const check=document.createElement("button");check.textContent="Sprawdź wynik teraz";box.append(check);check.onclick=async()=>{if(busy)return;busy=true;try{await chatResult(await api("chat_poll",{explicit:true}))}catch(e){status(e.message)}finally{busy=false}};
 const stop=document.createElement("button");stop.className="secondary";stop.textContent="Zakończ lokalne sprawdzanie";box.append(stop);stop.onclick=async()=>{if(busy||!confirm("Zakończyć tylko lokalne sprawdzanie? Zadanie mogło już ruszyć w GitHubie; nie zostanie anulowane ani ponowione."))return;busy=true;try{await chatResult(await api("chat_recovery_stop",{confirmation:"TAK"}))}catch(e){status(e.message)}finally{busy=false}};
}
function chatPlan(p){
 const box=el("chat-action");box.replaceChildren();const info=document.createElement("p");info.textContent=p.warning+" Repozytorium: "+p.repo;box.append(info);const details=document.createElement("details");const summary=document.createElement("summary");summary.textContent="Szczegóły operacji";details.append(summary);const pre=document.createElement("pre");pre.textContent=JSON.stringify(p,null,2);details.append(pre);box.append(details);
 const yes=document.createElement("button");yes.textContent="Zatwierdź dokładnie tę operację";box.append(yes);
 yes.onclick=async()=>{if(busy||!confirm(p.warning+"\\n"+p.repo))return;busy=true;yes.disabled=true;try{const r=await api("gh_execute",{id:p.id,confirmation:"TAK"});box.replaceChildren();connected(r.info);if(r.chat)await chatResult(r.chat);status("Operacja GitHub potwierdzona.")}catch(e){status(e.message);info.textContent=e.message}finally{busy=false}};
 const no=document.createElement("button");no.textContent="Odrzuć";no.className="secondary";box.append(no);no.onclick=async()=>{if(busy)return;try{await api("gh_discard",{id:p.id});box.replaceChildren()}catch(e){status(e.message)}};
}
let starterSequence059=0;
el("chat-starters").addEventListener("toggle",async(event)=>{
 const sequence=++starterSequence059;
 const recall=el("chat-recall");
 recall.replaceChildren();
 const root=event.currentTarget,box=el("chat-starter-options");if(!root.open||busy)return;
 box.replaceChildren();let request;
 try{request=await api("chat_starters")}catch(e){if(root.open)box.textContent="Nie udało się przygotować przykładów.";return;}
 if(!root.open||sequence!==starterSequence059||busy)return;
 const recent=[...el("chat-history").querySelectorAll(".bubble")].slice(-2);
 const previous=request.previous;
 if(typeof previous==="string"&&previous&&recent.length===2&&recent[0].classList.contains("user")&&
    recent[1].classList.contains("assistant")&&recent[0].firstElementChild?.textContent===previous){
  const copy=document.createElement("button");
  copy.type="button";copy.className="secondary";copy.textContent="Edytuj kopię ostatniej wiadomości";
  copy.onclick=()=>{
   if(busy||!copy.isConnected||sequence!==starterSequence059||!recent[0].isConnected)return;
   const field=el("chat-input");
   if(field.value.length){status("W polu wiadomości jest już tekst. Nie zastępuję go.");return;}
   field.value=previous;
   field.dispatchEvent(new Event("input",{bubbles:true}));
   root.open=false;
   field.focus();
   field.setSelectionRange(field.value.length,field.value.length);
   status("Wstawiłem kopię. Możesz ją zmienić i wysłać jako nową wiadomość.");
  };
  recall.append(copy);
 }
 for(const row of (request.starters||[]).slice(0,3)){
  const b=document.createElement("button");b.type="button";b.className="secondary";b.textContent=row.label;
  b.onclick=()=>{if(busy)return;const input=el("chat-input");if(input.value.trim()){status("W polu wiadomości jest już tekst. Nie zastępuję go.");return;}input.value=row.message;input.dispatchEvent(new Event("input",{bubbles:true}));root.open=false;input.focus();status("Opis w polu wiadomości. Wyślij, kiedy chcesz.");};
  box.append(b);
 }
 el("chat-stream").scrollTop=el("chat-stream").scrollHeight;
});
// Only edit the pending draft. A reply must never erase the next message.
const chatField059=el("chat-input"), chatSend059=el("chat-send");
let chatRevision059=0;
function chatLength059(){
 const count=Array.from(chatField059.value.trim()).length, label=el("chat-size");
 label.hidden=count<7200;
 label.textContent=count<7200?"":(count+" / 8000"+(count>8000?" · Skróć tekst o "+(count-8000):""));
 label.classList.toggle("over-budget",count>8000);
 chatField059.setAttribute("aria-invalid",count>8000?"true":"false");
 return count;
}
chatField059.addEventListener("input",()=>{chatRevision059++;chatLength059()});
chatField059.addEventListener("keydown",event=>{
 if(event.key!=="Enter"||!event.ctrlKey||event.metaKey||event.altKey||event.shiftKey||
    event.isComposing||event.keyCode===229)return;
 event.preventDefault();
 if(!event.repeat&&!busy&&!chatSend059.disabled)chatSend059.click();
});
chatSend059.addEventListener("click",async()=>{
 const outgoing=chatField059.value, message=outgoing.trim(), revision=chatRevision059, ceiling071=el("turn-ceiling071").value;
 if(busy||!message)return;
 if(chatLength059()>8000){status("Wiadomość jest za długa. Skróć ją przed wysłaniem.");return;}
 busy=true;chatSend059.disabled=true;el("turn-ceiling071").disabled=true;
 try{
  const perform=async lock=>{
   if(!lock){status("Bob już pracuje w innym oknie. Nie wysłałem wiadomości; tekst czeka tutaj.");return;}
   if(revision!==chatRevision059||chatField059.value!==outgoing){status("Tekst zmienił się przed wysłaniem. Wyślij go ponownie.");return;}
   el("turn070-choice").replaceChildren();chatField059.value="";chatLength059();status("Agent pracuje…");resetPreview();
   let delivered=false;
   try{
    const result=await chatStream(message,ceiling071);delivered=true;
    await chatResult(result);
    if(result.network_ceiling071===ceiling071){el("turn-ceiling-status071").textContent=ceiling071==="local_only"?"Ta wiadomość: lokalnie.":"Ta wiadomość: standardowo.";if(!result.frame_draft&&revision===chatRevision059&&!chatField059.value)el("turn-ceiling071").value="legacy";}
    status(result.poll_status||"Gotowe.");
   }catch(error){
    if(!delivered&&revision===chatRevision059&&!chatField059.value){chatField059.value=outgoing;chatLength059();}
    status(error.message);
    try{const r=await api("chat_history");if(!chatSnapshot068(r))chatRender(r.history)}catch(_){}
   }
  };
  if(navigator.locks&&typeof navigator.locks.request==="function")
   await navigator.locks.request("bob-local-chat068",{ifAvailable:true},perform);
  else await perform(true); // server epoch also refuses any stale queued send
 }catch(error){status(error.message)}
 finally{busy=false;chatSend059.disabled=false;el("turn-ceiling071").disabled=false}
});
function turn070Render(r){
 const box=el("turn070-choice");box.replaceChildren();
 const draft=r.frame_draft;if(typeof draft!=="string")return;
 // Restore the exact user draft only if the editor is still empty. Never
 // overwrite a newly typed draft or dispatch a selection as a new send.
 if(!chatField059.value){chatField059.value=draft;chatLength059();}
 if(chatField059.value.trim()!==draft)return;
 const q=document.createElement("p");q.textContent=r.frame_notice||r.frame.question;box.append(q);
 const choices=r.frame?.choices||[];
 for(const item of choices){
  if(!["new","continue","retry","cancel"].includes(item.id)||typeof item.label!=="string")continue;
  const b=document.createElement("button");b.type="button";b.className="secondary";b.textContent=item.label;box.append(b);
  b.onclick=async()=>{if(busy||!b.isConnected||chatField059.value.trim()!==draft){status("Tekst się zmienił. Wyślij go ponownie.");return;}busy=true;b.disabled=true;
   try{const x=await api("turn070_choose",{token:r.frame.token,draft,choice:item.id,confirmation:true});const v=x.frame_choice;box.replaceChildren();
    if(v.status==="historical_evidence"){const p=document.createElement("p");p.textContent=v.answer;box.append(p);chatField059.value="";}
    else if(v.status==="retry_draft"){chatField059.value=v.draft;status("Polecenie czeka. Wyślij je ponownie, gdy chcesz.");}
    else if(v.status==="new_draft"){status("Dopisz nowy cel wprost. Niczego nie wykonałem.");}
    else if(v.status==="cancelled"){chatField059.value="";status("Anulowano.");}
    chatLength059();placeLatestReply();
   }catch(e){status(e.message)}finally{busy=false;b.disabled=false}
  };
 }
 box.scrollIntoView({block:"end"});
}
let turn070Pending=false,turn070Known=false,turn070RefreshWanted=false,turn070Epoch=0,turn070CanEnable=false;
function turn070Controls(){
 el("turn070-enable").disabled=turn070Pending||!turn070Known||!turn070CanEnable;
 el("turn070-disable").disabled=turn070Pending||!turn070Known;
}
function turn070Notice(message){el("turn070-status").textContent=message;}
function turn070Apply(r){
 if(typeof r.enabled!=="boolean"||typeof r.read_enabled!=="boolean")throw Error("Nie potwierdziłem stanu doprecyzowania.");
 el("turn070-enable").hidden=r.enabled;el("turn070-disable").hidden=!r.enabled;
 turn070Known=true;turn070CanEnable=r.read_enabled;
 turn070Notice(r.read_enabled?(r.enabled?"Doprecyzowanie włączone. Nie uruchamia narzędzi.":"Doprecyzowanie wyłączone."): "Najpierw włącz test planu lokalnego, potem otwórz ten panel ponownie.");
}
async function turn070PanelRequest(action=null){
 const panel=el("turn070-panel");
 if(turn070Pending||!panel.open)return;
 if(action){
  const button=el(action==="turn070_enable"?"turn070-enable":"turn070-disable");
  if(busy||!turn070Known||button.hidden||button.disabled)return;
  busy=true;
 }
 turn070Pending=true;turn070Known=false;turn070Controls();
 const epoch=turn070Epoch;
 turn070Notice(action?"Zapisuję wybór…":"Sprawdzam stan doprecyzowania…");
 try{
  if(action){
   await api(action,{confirmation:true});
   if(action==="turn070_disable")el("turn070-choice").replaceChildren();
  }
  // Old status cannot update a later open panel or unlock newer controls.
  const r=await api("turn070_status");
  if(epoch===turn070Epoch&&panel.open)turn070Apply(r);
 }catch(e){
  if(epoch===turn070Epoch&&panel.open)turn070Notice(e.message||"Nie potwierdziłem stanu doprecyzowania.");
 }finally{
  turn070Pending=false;if(action)busy=false;turn070Controls();
  const refresh=turn070RefreshWanted;turn070RefreshWanted=false;
  if(refresh&&panel.open)void turn070PanelRequest();
 }
}
el("turn070-panel").addEventListener("toggle",()=>{
 turn070Epoch++;turn070Known=false;turn070Controls();
 turn070RefreshWanted=el("turn070-panel").open&&turn070Pending;
 if(el("turn070-panel").open){
  turn070Notice("Sprawdzam stan doprecyzowania…");
  if(!turn070Pending)void turn070PanelRequest();
 }
});
el("turn070-enable").onclick=()=>turn070PanelRequest("turn070_enable");
el("turn070-disable").onclick=()=>turn070PanelRequest("turn070_disable");
let pilot070Token=null,pilot070Abort=null,pilot071CurrentBody=null,pilot074HealthBody=null,pilot074Receipt=null,pilot074Operation=null;
let pilot077Recovered=null;
PROGRAM_PILOT_JS070
function pilot070State(enabled){el("pilot070-enable").hidden=enabled;el("pilot070-controls").hidden=!enabled;}
function pilot070Update(msg){el("pilot070-status").textContent=msg;status(msg);}
function pilot070Forget(){pilot077Recovered=null;el("pilot077-review").hidden=true;pilot070Token=null;pilot071CurrentBody=null;pilot074HealthBody=null;pilot074Receipt=null;pilot074Operation=null;el("pilot074-pending").hidden=true;el("pilot074-confirm").hidden=true;el("pilot074-choice").textContent="";el("pilot074-partial").textContent="";el("pilot074-failed").textContent="";el("pilot071-current").disabled=false;el("pilot070-preview").textContent="";el("pilot070-select").hidden=true;el("pilot070-discard").hidden=true;}
(()=>{const E=id=>document.getElementById(id),P="geometry070-",p=id=>E(P+id),rows=[],rays=[];let draft=null,review=null,spatialOwner=false,retiring=null;
 function num(parent,label,value){let l=document.createElement("label"),i=document.createElement("input");l.textContent=label;i.type="number";i.step="any";i.value=String(value);i.setAttribute("aria-label",label);l.append(i);parent.append(l);return i}
 function pick(parent,label,options){let l=document.createElement("label"),s=document.createElement("select");l.textContent=label;s.setAttribute("aria-label",label);for(const [v,t] of options){let o=document.createElement("option");o.value=v;o.textContent=t;s.append(o)}l.append(s);parent.append(l);return s}
 function triple(parent,name,defaults){return ["X","Y","Z"].map((x,i)=>num(parent,name+" "+x+" (cm)",defaults[i]))}
 function value(i){if(!i.value.trim()||!Number.isFinite(i.valueAsNumber))throw Error("Uzupełnij wszystkie liczby.");return i.valueAsNumber}
 function vals(x){return x.map(value)}
 function section(parent,title){let d=document.createElement("fieldset"),l=document.createElement("legend");l.textContent=title;d.append(l);parent.append(d);return d}
 function addPart(){if(rows.length>=6)return;let base=rows.length===0,e=section(p("parts"),base?"Bryła początkowa":"Kolejna bryła"),o=base?null:pick(e,"Działanie",[["union","Dodaj"],["difference","Wytnij"],["intersection","Część wspólna"]]),s=pick(e,"Kształt",[["box","Prostopadłościan"],["sphere","Kula"],["cylinder","Walec / stożek"]]),note=document.createElement("p");e.append(note);
  let dims=["A","B","C"].map(x=>num(e,"Wymiar "+x+" (cm)",base?40:10)),center=triple(e,"Środek",[0,0,0]);function labels(){note.textContent=s.value==="box"?"A/B/C = szerokość/głębokość/wysokość.":s.value==="sphere"?"A = promień kuli.":"A = wysokość, B/C = promienie dolny/górny." ;dims[1].disabled=dims[2].disabled=s.value==="sphere"}s.onchange=labels;labels();rows.push({e,o,s,dims,center})}
 function addRay(){if(rays.length>=8)return;let e=section(p("checks"),"Pionowa kontrola od punktu ponad modelem"),origin=triple(e,"Początek",[0,0,50]),mode=pick(e,"Co ma być pod punktem?",[["hit","Pierwsza powierzchnia"],["clear","Wolny przelot"]]),dist=num(e,"Oczekiwana odległość (cm)",30);mode.onchange=()=>dist.disabled=mode.value==="clear";rays.push({e,origin,mode,dist})}
 addPart();addRay();let material=["Czerwony","Zielony","Niebieski","Metaliczność","Szorstkość"].map((x,i)=>num(p("material"),x+" (0–100%)",[37,52,63,12,70][i]));
 let lo=triple(p("bounds"),"Najniższy punkt",[-20,-20,-20]),hi=triple(p("bounds"),"Najwyższy punkt",[20,20,20]),holes=num(p("bounds"),"Liczba otworów przelotowych",0);
 function payload(){return {parts:rows.map(r=>({form:r.s.value,op:r.o?r.o.value:"base",dimensions_cm:r.s.value==="sphere"?[value(r.dims[0]),0,0]:vals(r.dims),center_cm:vals(r.center)})),material:vals(material),min_cm:vals(lo),max_cm:vals(hi),holes:value(holes),checks:rays.map(r=>({origin_cm:vals(r.origin),clear:r.mode.value==="clear",distance_cm:r.mode.value==="clear"?0:value(r.dist)}))}}
 const components=[],contacts=[];let ef=p("assembly-fields"),nameLabel=document.createElement("label"),nameInput=document.createElement("input");nameLabel.textContent="Nazwa części (litery a–z, cyfry, _)";nameInput.id="geometry070-component-name";nameInput.value="czesc1";nameLabel.append(nameInput);ef.append(nameLabel);
 const placement=triple(ef,"Położenie części",[0,0,0]),pivot=triple(ef,"Punkt obrotu części",[0,0,0]);
 function redraw(){p("assembly-list").replaceChildren();for(const q of components){const li=document.createElement("li");li.textContent=q.name+" · położenie "+q.origin_cm.join("/")+" cm · punkt obrotu "+q.pivot_cm.join("/")+" cm";p("assembly-list").append(li)}nameInput.value="czesc"+(components.length+1)}
 function assemblyPayload(){return {assembly:components.slice(),contacts:contacts.map(q=>({lower:q.lower.value,upper:q.upper.value,samples_cm:q.samples.map(vals)}))}}
 function addContact(){if(components.length<2||contacts.length>=15)return;let e=section(p("contact-list"),"Styk — trzy różne punkty na wspólnej poziomej powierzchni"),options=components.map(q=>[q.name,q.name]),lower=pick(e,"Dolna część",options),upper=pick(e,"Górna część",options);upper.selectedIndex=1;let samples=[triple(e,"Punkt 1",[0,0,0]),triple(e,"Punkt 2",[5,0,0]),triple(e,"Punkt 3",[0,5,0])];contacts.push({e,lower,upper,samples})}
 let rf=p("revision-fields"),target=pick(rf,"Część do zmiany",[]),revMat=["Czerwony","Zielony","Niebieski","Metaliczność","Szorstkość"].map(x=>num(rf,"Nowy "+x+" (0–100%)",0)),revPivot=triple(rf,"Nowy punkt obrotu",[0,0,0]),revParts=[];
 function showRevision(parts){revParts=parts;target.replaceChildren();for(const q of revParts){let o=document.createElement("option");o.value=q.name;o.textContent=q.name;target.append(o)}function fill(){let q=revParts.find(x=>x.name===target.value);if(!q)return;revMat.forEach((v,i)=>v.value=String(q.material[i]));revPivot.forEach((v,i)=>v.value=String(q.pivot_cm[i]))}target.onchange=fill;fill();p("revision").hidden=parts.length<2}
 function reset(){draft=null;review=null;spatialOwner=false;p("summary").textContent="";p("select").hidden=true;p("save").hidden=true;p("preview").hidden=true;p("preview").removeAttribute("src");p("revision").hidden=true}
 function show(s){p("status").textContent=s}
 let known=false,available=false,enabled=false,loading=false,running=false,refresh=false,panelEpoch=0;
 function controls(){p("enable").disabled=running||loading||!known||!available;p("disable").disabled=running||loading||!known||!enabled}
 function apply(x){if(typeof x.enabled!=="boolean"||typeof x.available!=="boolean")throw Error("Nie potwierdziłem lokalnego warsztatu.");known=true;available=x.available;enabled=x.enabled;p("enable").hidden=enabled;p("controls").hidden=!enabled;if(!available)show("Brak potwierdzonego lokalnego silnika geometrii.")}
 async function readStatus(){
  if(!p("panel").open)return;if(loading||running){refresh=true;return}
  loading=true;known=false;controls();const epoch=panelEpoch;
  try{const x=await api("pilot070_geometry_status",{});if(epoch===panelEpoch&&p("panel").open)apply(x)}
  catch(e){if(epoch===panelEpoch&&p("panel").open)show(e.message)}
  finally{loading=false;controls();const again=refresh;refresh=false;if(again&&p("panel").open)void readStatus()}
 }
 async function task(fn){
  if(busy||running||loading||!known||retiring)return;
  busy=true;running=true;const locked=Array.from(p("controls").querySelectorAll("input,select,button"),e=>[e,e.disabled]);
  for(const [e] of locked)e.disabled=true;controls();
  try{await fn()}catch(e){reset();show(e.message)}finally{
   for(const [e,was] of locked)e.disabled=was;running=false;busy=false;controls();if(refresh&&p("panel").open){refresh=false;void readStatus()}
  }
 }
 p("panel").addEventListener("toggle",()=>{panelEpoch++;spOpenSerial++;spScope=null;p("spatial-goal").textContent="";if(p("spatial").open)p("spatial").open=false;known=false;controls();if(p("panel").open)void readStatus()});
 p("enable").onclick=()=>task(async()=>{if(!confirm("Włączyć lokalny test modelowania? Bez internetu i zapisu w projekcie."))return;let x=await api("pilot070_geometry_enable",{confirmation:true});if(x.enabled!==true)throw Error("Nie potwierdziłem włączenia.");apply({available,enabled:true})});
 p("disable").onclick=()=>task(async()=>{let x=await api("pilot070_geometry_disable",{confirmation:true});if(x.enabled!==false)throw Error("Nie potwierdziłem wyłączenia.");reset();spOpenSerial++;spScope=null;p("spatial-goal").textContent="";p("spatial").open=false;apply({available,enabled:false})});
 p("add").onclick=addPart;p("remove").onclick=()=>{if(rows.length>1)rows.pop().e.remove()};p("add-check").onclick=addRay;p("remove-check").onclick=()=>{if(rays.length>1)rays.pop().e.remove()};
 function changed(){savedRetire();if(draft||review){const old=review?review.token:draft,spatial=spatialOwner;reset();show("Formularz zmieniony. Sprawdź nowy plan.");if(spatial&&old){retiring=api("pilot070_geometry_discard",{token:old,confirmation:true}).catch(e=>show("Poprzedni plan stracił ważność. Sprawdź nowy.")).finally(()=>{retiring=null;controls()})}}}
 const spRows=[],spContacts=[];let spScope=null,spOpenSerial=0;
 function spNames(){return spRows.map((r,i)=>r.name.value.trim())}
 function spNameOptions(){let names=spNames();for(const q of spContacts){let a=q.lower.value,b=q.upper.value;for(const x of [q.lower,q.upper]){x.replaceChildren();for(const n of names){let o=document.createElement("option");o.value=n;o.textContent=n;x.append(o)}}q.lower.value=names.includes(a)?a:"";q.upper.value=names.includes(b)?b:""}}
 function spHole(part){if(part.holes.length>=5)return;const e=section(part.hbox,"Otwór przelotowy"),shape=pick(e,"Kształt otworu",[["circle","Okrągły"],["box","Prostokątny"]]),axis=pick(e,"Kierunek otworu",[["z","Z (pionowo)"],["x","X (bokiem)"],["y","Y (bokiem)"]]),w=num(e,"Średnica / szerokość otworu (cm)",4),d=num(e,"Głębokość prostokątnego otworu (cm)",4),x=num(e,"Środek otworu X (cm)",0),y=num(e,"Środek otworu Y (cm)",0);d.disabled=true;shape.onchange=()=>d.disabled=shape.value==="circle";function relabel(input,t){input.parentNode.firstChild.nodeValue=t;input.setAttribute("aria-label",t)}function plane(clear){let uv={z:["X","Y"],x:["Y","Z"],y:["X","Z"]}[axis.value];if(!uv)throw Error("Wybierz kierunek otworu.");relabel(w,"Średnica / wymiar otworu "+uv[0]+" (cm)");relabel(d,"Wymiar prostokątnego otworu "+uv[1]+" (cm)");relabel(x,"Środek otworu "+uv[0]+" (cm)");relabel(y,"Środek otworu "+uv[1]+" (cm)");if(clear){x.value="";y.value="";w.value="";d.value=""}}let row={e,shape,axis,w,d,x,y,plane};axis.onchange=()=>plane(true);part.holes.push(row);const rm=document.createElement("button");rm.type="button";rm.textContent="Usuń otwór";rm.onclick=()=>{part.holes.splice(part.holes.indexOf(row),1);e.remove();changed()};e.append(rm);changed()}
 function spHolePayload(a){const z=[value(a.x),value(a.y)],out={shape:a.shape.value,size:[value(a.w),a.shape.value==="circle"?value(a.w):value(a.d)]};if(a.axis.value==="z")out.xy=z;else if(["x","y"].includes(a.axis.value)){out.axis=a.axis.value;out.uv=z}else throw Error("Wybierz kierunek otworu.");return out}
 function spAdd(){if(spRows.length>=6)return;let id="czesc"+(spRows.length+1),i=1;while(spNames().includes(id))id="czesc"+(++i);const e=section(p("spatial-parts"),"Parametry jednej części"),label=document.createElement("label"),name=document.createElement("input");label.textContent="Krótka nazwa bez spacji";name.value=id;name.setAttribute("aria-label","Nazwa prostej części");label.append(name);e.append(label);const shape=pick(e,"Kształt części",[["box","Prostopadłościan"],["circle","Walec okrągły"]]),w=num(e,"Szerokość / średnica (cm)",30),d=num(e,"Głębokość prostopadłościanu (cm)",20),h=num(e,"Wysokość (cm)",4),center=triple(e,"Środek części",[0,0,2]),pivot=triple(e,"Punkt obrotu względem części",[0,0,-2]),material=["Czerwony","Zielony","Niebieski","Metaliczność","Szorstkość"].map((x,i)=>num(e,x+" (0–100%)",[37,52,63,12,70][i])),hbox=document.createElement("div");e.append(hbox);const row={e,name,shape,w,d,h,center,pivot,material,hbox,holes:[]};spRows.push(row);shape.onchange=()=>d.disabled=shape.value==="circle";name.onchange=spNameOptions;const ah=document.createElement("button"),rm=document.createElement("button");ah.type=rm.type="button";ah.textContent="Dodaj otwór przelotowy";rm.textContent="Usuń część";ah.onclick=()=>spHole(row);rm.onclick=()=>{spRows.splice(spRows.indexOf(row),1);e.remove();spContacts.splice(0).forEach(q=>q.e.remove());changed()};e.append(ah,rm);spNameOptions();changed()}
 function spContact(){if(spRows.length<2||spContacts.length>=15){show("Najpierw dodaj dwie części.");return}const e=section(p("spatial-contacts"),"Styk części"),axis=pick(e,"Kierunek styku",[["z","Z (od dołu do góry)"],["x","X (od mniejszej do większej)"],["y","Y (od mniejszej do większej)"]]),options=spNames().map(n=>[n,n]),lower=pick(e,"Dolna część",options),upper=pick(e,"Górna część",options);function labels(){let z=axis.value==="z";for(const [v,t] of [[lower,z?"Dolna część":"Część po stronie mniejszej współrzędnej"],[upper,z?"Górna część":"Część po stronie większej współrzędnej"]]){v.parentNode.firstChild.nodeValue=t;v.setAttribute("aria-label",t)}}axis.onchange=labels;upper.selectedIndex=1;const row={e,lower,upper,axis,labels},rm=document.createElement("button");spContacts.push(row);rm.type="button";rm.textContent="Usuń styk";rm.onclick=()=>{spContacts.splice(spContacts.indexOf(row),1);e.remove();changed()};e.append(rm);changed()}
 function spPayload(){return {parts:spRows.map(q=>({id:q.name.value.trim(),shape:q.shape.value,dimensions:[value(q.w),q.shape.value==="circle"?value(q.w):value(q.d),value(q.h)],center:vals(q.center),pivot:vals(q.pivot),material:vals(q.material),holes:q.holes.map(spHolePayload)})),contacts:spContacts.map(q=>{const edge=[q.lower.value,q.upper.value];if(["x","y"].includes(q.axis.value))edge.push(q.axis.value);else if(q.axis.value!=="z")throw Error("Wybierz kierunek styku.");return edge})}}

 p("spatial").addEventListener("toggle",()=>{const serial=++spOpenSerial,outer=panelEpoch;spScope=null;p("spatial-goal").textContent="";if(!p("spatial").open)return;task(async()=>{let x;try{x=await api("pilot070_geometry_spatial_context",{})}catch(e){show(e.message);return}if(serial!==spOpenSerial||outer!==panelEpoch||!p("spatial").open||!p("panel").open||typeof x.scope!=="string"||typeof x.goal!=="string"||typeof x.context!=="string")return;spScope=x.scope;p("spatial-goal").textContent=x.context})});
 p("spatial-add").onclick=spAdd;p("spatial-contact").onclick=spContact;
 p("spatial-prepare").onclick=()=>task(async()=>{if(!spScope)throw Error("Otwórz ponownie formularz, żeby potwierdzić aktualny cel.");const spec=spPayload();if(spec.parts.length<2||!spec.contacts.length)throw Error("Dodaj przynajmniej dwie części i ich styk.");if(!confirm("Potwierdzić ręcznie wybrane parametry części? Model jeszcze nie powstanie."))return;let x;try{x=await api("pilot070_geometry_spatial_prepare",{scope:spScope,spec,confirmation:true})}catch(e){show(e.message);return}reset();spatialOwner=true;draft=x.token;p("summary").textContent=x.summary;p("select").hidden=false;show("Sprawdź dokładny plan części. Niczego jeszcze nie utworzyłem.")});

 let savedCurrent=null,savedDraft=null,savedPreview=null;
 const sv=id=>p("saved-"+id),sa=(n,d={})=>api("pilot070_geometry_saved_"+n,d);
 function savedClear(){savedDraft=savedPreview=null;sv("run").hidden=sv("keep").hidden=sv("discard").hidden=true;sv("preview").hidden=true;sv("preview").removeAttribute("src")}
 function savedSet(x){savedClear();savedCurrent=x;sv("summary").textContent="Zachowany model: "+x.sha.slice(0,12)+". Pola części możesz zmienić; wykonanie dopiero po osobnym zatwierdzeniu.";sv("undo").disabled=!x.can_undo}
 function savedFill(spec){if(!spec||!Array.isArray(spec.parts)||!Array.isArray(spec.contacts)||spec.parts.some(r=>!Array.isArray(r.holes)||r.holes.some(a=>!(Object.keys(a).sort().join(",")==="shape,size,xy"&&Array.isArray(a.xy)&&a.xy.length===2||Object.keys(a).sort().join(",")==="axis,shape,size,uv"&&["x","y"].includes(a.axis)&&Array.isArray(a.uv)&&a.uv.length===2)))||spec.contacts.some(a=>!Array.isArray(a)||!(a.length===2||a.length===3&&["x","y"].includes(a[2]))))throw Error("Nieobsługiwany zapis otworów lub styków. Formularz bez zmian.");spRows.splice(0).forEach(q=>q.e.remove());spContacts.splice(0).forEach(q=>q.e.remove());for(const r of spec.parts){spAdd();let q=spRows.at(-1);q.name.value=r.id;q.shape.value=r.shape;q.shape.onchange();q.w.value=r.dimensions[0];q.d.value=r.dimensions[1];q.h.value=r.dimensions[2];q.center.forEach((v,i)=>v.value=r.center[i]);q.pivot.forEach((v,i)=>v.value=r.pivot[i]);q.material.forEach((v,i)=>v.value=r.material[i]);for(const a of r.holes){spHole(q);let h=q.holes.at(-1);h.shape.value=a.shape;h.shape.onchange();h.w.value=a.size[0];h.d.value=a.size[1];h.axis.value=a.axis||"z";if(a.axis)h.plane(false);const coords=a.axis?a.uv:a.xy;h.x.value=coords[0];h.y.value=coords[1]}}spNameOptions();for(const a of spec.contacts){spContact();let q=spContacts.at(-1);q.lower.value=a[0];q.upper.value=a[1];q.axis.value=a[2]||"z";q.labels()}}
 sv("enable").onclick=()=>task(async()=>{if(!confirm("Włączyć oddzielne lokalne zachowywanie modeli? Zapis jest prywatny dla tej aplikacji, nie w projekcie."))return;let x=await sa("status");if(!x.available)throw Error("Brak potwierdzonego chronionego magazynu.");if(!x.enabled)await sa("enable",{confirmation:true});sv("summary").textContent="Lokalne zachowywanie włączone."});
 sv("adopt").onclick=()=>task(async()=>{if(!review||!spatialOwner||!confirm("Zachować dokładnie bieżący zweryfikowany model do późniejszej zmiany?"))return;const x=await sa("adopt",{...review,confirmation:true});reset();savedSet(x);show("Zachowano zweryfikowane bajty lokalnie; nie zapisano pliku w projekcie.")});
 sv("current").onclick=()=>task(async()=>{if(savedDraft||savedPreview)throw Error("Najpierw anuluj albo zachowaj bieżącą zmianę.");let x=await sa("current");savedSet(x);savedFill(x.spec)});
 sv("prepare").onclick=()=>task(async()=>{if(!savedCurrent||savedDraft||savedPreview)throw Error("Wczytaj poprzedni model.");if(!confirm("Sprawdzić ręcznie zmienione parametry? Teraz niczego nie wykonam."))return;let x=await sa("prepare",{version:savedCurrent.version,sha:savedCurrent.sha,spec:spPayload(),confirmation:true});savedDraft=x.token;sv("summary").textContent=x.summary;sv("run").hidden=sv("discard").hidden=false});
 sv("run").onclick=()=>task(async()=>{if(!savedDraft||!confirm("Uruchomić dokładnie sprawdzoną zmianę lokalnie?"))return;let x=await sa("run",{token:savedDraft,confirmation:true});savedDraft=null;savedPreview={token:x.token,sha:x.sha};sv("run").hidden=true;sv("preview").src="data:image/png;base64,"+x.preview64;sv("preview").hidden=false;sv("keep").hidden=false;sv("summary").textContent="Zweryfikowana zmiana. Zachowaj albo anuluj; poprzedni model nadal jest zapisany."});
 sv("keep").onclick=()=>task(async()=>{if(!savedPreview||!confirm("Zachować tę zmianę jako kolejną lokalną wersję?"))return;let x=await sa("keep",{...savedPreview,confirmation:true});savedSet(x);savedFill(x.spec)});
 sv("discard").onclick=()=>task(async()=>{let token=savedPreview?savedPreview.token:savedDraft;if(token)await sa("discard",{token,confirmation:true});savedClear();if(savedCurrent)savedFill(savedCurrent.spec);sv("summary").textContent="Anulowano zmianę. Poprzedni model pozostał."});
 sv("undo").onclick=()=>task(async()=>{if(!savedCurrent||savedDraft||savedPreview||!confirm("Wrócić do poprzedniej zachowanej wersji? Nowsze bajty pozostaną w magazynie."))return;let x=await sa("undo",{version:savedCurrent.version,sha:savedCurrent.sha,confirmation:true});savedSet(x);savedFill(x.spec)});
 sv("export").onclick=()=>task(async()=>{if(!savedCurrent||savedDraft||savedPreview||!confirm("Pobrać dokładny zachowany GLB?"))return;let x=await sa("export",{version:savedCurrent.version,sha:savedCurrent.sha,confirmation:true});let raw=Uint8Array.from(atob(x.glb64),v=>v.charCodeAt(0)),u=URL.createObjectURL(new Blob([raw],{type:"model/gltf-binary"})),a=document.createElement("a");a.href=u;a.download=x.filename;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)});
 // Editing any visible spatial fields/buttons invalidates only this saved owner.
 async function storageTask(fn){if(busy||running||loading||retiring)return;busy=true;try{await fn()}catch(e){p("storage-status").textContent="Nie potwierdziłem operacji magazynu: "+e.message+". Niczego dodatkowo nie usuwam."}finally{busy=false}}
 async function storageOpen(){let s=await sa("status");if(!s.available)throw Error("Brak chronionego magazynu.");if(!s.enabled)await sa("manage_open",{confirmation:true})}
 p("storage-open").onclick=()=>storageTask(async()=>{if(!confirm("Otworzyć tylko istniejący chroniony magazyn zachowanych modeli? Nie utworzę nowego ani nie usunę danych."))return;await storageOpen();p("storage-status").textContent="Otworzono istniejący magazyn. Możesz zamknąć go bez usuwania albo sprawdzić zakres usunięcia."});
 p("storage-close").onclick=()=>storageTask(async()=>{if(!confirm("Wyłączyć zachowywanie modeli? Zapisane wersje pozostaną, niezachowany podgląd zostanie odrzucony."))return;let s=await sa("status");if(s.enabled)await sa("disable",{confirmation:true});savedClear();savedCurrent=null;p("storage-status").textContent="Zamknięto magazyn. Zachowane wersje pozostały."});
 p("storage-erase").onclick=()=>storageTask(async()=>{if(!confirm("Sprawdzić zawartość istniejącego magazynu? Na tym etapie niczego nie usunę."))return;await storageOpen();let x=await sa("erase_offer",{});if(!x.all_saved_spatial||!x.exported_files_untouched||!Number.isInteger(x.versions)||!Number.isInteger(x.scopes)||typeof x.token!=="string")throw Error("Niepotwierdzony zakres usunięcia.");p("storage-status").textContent="Zakres: wszystkie "+x.versions+" lokalnie zachowane wersje w "+x.scopes+" zakresach rozmowy/projektu. Pliki pobrane, projekty, rozmowa i inne magazyny pozostaną.";if(!confirm("Usunąć WSZYSTKIE "+x.versions+" lokalnie zachowane wersje modeli ("+x.scopes+" zakresów)? Tego nie można cofnąć w magazynie. Nie usunę pobranych plików, projektu, rozmów ani innych magazynów."))return;let y=await sa("erase_confirm",{token:x.token,confirmation:true});if(y.erased_versions!==x.versions||y.erased_scopes!==x.scopes||y.enabled!==false||!y.exported_files_untouched)throw Error("Niepotwierdzony wynik usunięcia.");savedClear();savedCurrent=null;p("storage-status").textContent="Usunięto zapisane wersje i lokalny wpis klucza magazynu. Pobrania i inne dane pozostały. Nie jest to gwarancja bezpiecznego wymazania nośnika lub kopii zapasowych."});
 function savedRetire(){if(savedDraft||savedPreview){const t=savedPreview?savedPreview.token:savedDraft;savedClear();retiring=sa("discard",{token:t,confirmation:true}).catch(e=>show(e.message)).finally(()=>{retiring=null;controls()})}}
 p("controls").addEventListener("input",e=>{if(!p("revision").contains(e.target))changed()});p("controls").addEventListener("change",e=>{if(!p("revision").contains(e.target))changed()});
 for(const id of ["add","remove","add-check","remove-check"]){p(id).addEventListener("click",changed);}
 p("assembly-add").onclick=()=>{try{if(components.length>=6)throw Error("Limit 6 części.");const n=nameInput.value.trim();if(!/^[a-z][a-z0-9_]{0,23}$/.test(n)||components.some(q=>q.name===n))throw Error("Podaj osobną krótką nazwę.");components.push({name:n,origin_cm:vals(placement),pivot_cm:vals(pivot),form:payload()});redraw();changed();show("Dodano część do zestawu. Ustaw kolejną bryłę w formularzu powyżej.")}catch(e){show(e.message)}};
 p("assembly-remove").onclick=()=>{if(components.length){components.pop();while(contacts.length)contacts.pop().e.remove();redraw();changed();show("Usuń i dodaj ponownie styki po zmianie części.")}};
 p("contact-add").onclick=()=>{addContact();changed()};p("contact-remove").onclick=()=>{if(contacts.length)contacts.pop().e.remove();changed()};
 p("assembly-prepare").onclick=()=>task(async()=>{const form=assemblyPayload();if(form.assembly.length<2||form.contacts.length<1)throw Error("Dodaj co najmniej dwie części i ich styk.");let x=await api("pilot070_geometry_prepare",{form});reset();draft=x.token;p("summary").textContent=x.summary;p("select").hidden=false;show("Sprawdź plan zestawu. Niczego jeszcze nie utworzyłem.")});
 p("revision-prepare").onclick=()=>task(async()=>{if(!review||!confirm("Sprawdzić nowy materiał i punkt obrotu tej części?"))return;let t=review.token,x,spatial=spatialOwner;try{x=await api("pilot070_geometry_revise",{token:t,name:target.value,material:vals(revMat),pivot_cm:vals(revPivot),confirmation:true})}catch(e){show(e.message);return}reset();spatialOwner=spatial;draft=x.token;p("summary").textContent=x.summary;p("select").hidden=false;show("Sprawdź zmianę. Przy wykonaniu zachowam pozostałe części.")});
 p("prepare").onclick=()=>task(async()=>{reset();let x=await api("pilot070_geometry_prepare",{form:payload()});draft=x.token;p("summary").textContent=x.summary;p("select").hidden=false;show("Sprawdź plan. Niczego jeszcze nie utworzyłem.")});
 p("select").onclick=()=>task(async()=>{if(!draft||!confirm("Uruchomić dokładnie pokazany plan lokalnie?"))return;let t=draft;draft=null;p("select").hidden=true;show("Tworzę i weryfikuję geometrię…");let x=await api("pilot070_geometry_select",{token:t,confirmation:true});review={token:x.token,sha:x.sha};p("summary").textContent=x.summary;p("preview").src="data:image/png;base64,"+x.preview64;p("preview").hidden=false;p("save").hidden=false;showRevision(x.assembly_parts||[]);show("Zweryfikowany kandydat; zapis wymaga osobnego kliknięcia.")});
 p("discard").onclick=()=>task(async()=>{const t=review?review.token:draft;if(t)await api("pilot070_geometry_discard",{token:t,confirmation:true});reset();show("Odrzucono. Niczego nie zapisano.")});
 p("save").onclick=()=>task(async()=>{if(!review||!confirm("Pobrać dokładnie ten zweryfikowany GLB?"))return;let t=review;review=null;p("save").hidden=true;let x=await api("pilot070_geometry_export",{...t,confirmation:true});let raw=Uint8Array.from(atob(x.glb64),v=>v.charCodeAt(0)),u=URL.createObjectURL(new Blob([raw],{type:"model/gltf-binary"})),a=document.createElement("a");a.href=u;a.download=x.filename;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);show("Przekazano zweryfikowane bajty do pobrania. Sprawdź zapis w przeglądarce.")});
})();

el("pilot070-read").addEventListener("toggle",async()=>{if(!el("pilot070-read").open||busy)return;try{const r=await api("pilot070_read_status");pilot070State(r.enabled);if(r.enabled&&!el("pilot070-goal").value)el("pilot070-goal").value=chatField059.value;if(r.enabled){const z=await api("pilot070_read_progress",{});if(z.status==="pending_partial")pilot074Draw(z);else if(z.status==="paused")pilot070Update(z.answer);else if(z.status==="review_available"){el("pilot077-review").hidden=false;pilot070Update("Plan zachowany przed zatwierdzeniem. Pokaż zakres ponownie.");}else if(z.status==="review_unavailable")pilot070Update("Poprzedni niezatwierdzony plan nie jest aktualny.")}}catch(e){pilot070Update(e.message)}});
el("pilot070-enable").onclick=async()=>{if(busy||!confirm("Włączyć lokalny test odczytu? Bez internetu, zapisów w projekcie ani automatycznego wykonania modelu."))return;busy=true;try{const r=await api("pilot070_read_enable",{confirmation:true});pilot070State(r.enabled)}catch(e){status(e.message)}finally{busy=false}};
el("pilot070-disable").onclick=async()=>{if(busy||!confirm("Wyłączyć test planu lokalnego?"))return;busy=true;try{const r=await api("pilot070_read_disable",{confirmation:true});pilot070Forget();pilot070State(r.enabled)}catch(e){pilot070Update(e.message)}finally{busy=false}};
el("pilot071-current").onchange=()=>{
 const enabled=el("pilot071-current").checked;
 el("pilot071-legacy-goal").hidden=enabled;el("pilot071-current-note").hidden=!enabled;el("pilot074-health").hidden=enabled;
 if(enabled&&!el("pilot070-rules").value)el("pilot070-rules").value=chatField059.value;
};
el("pilot070-prepare").onclick=async()=>{if(busy)return;busy=true;pilot070Forget();const mode=el("pilot071-current").checked,body=el("pilot070-rules").value;el("pilot071-current").disabled=true;try{const r=await api(mode?"pilot070_read_prepare_current":"pilot070_read_prepare",mode?{criteria_body:body}:{read_goal:el("pilot070-goal").value,criteria_goal:body});pilot071CurrentBody=mode?body:null;if(!chatSnapshot068(r))chatRender(r.history);pilot070Token=r.token;let hint="";try{const m=await api("experience070_suggest");if(m.state==="advisory_only")hint="\\nZapamiętana sprawdzona metoda. Nowe pliki sprawdzę od początku."}catch(_){}el("pilot070-preview").textContent=r.preview+hint;el("pilot070-select").hidden=false;el("pilot070-discard").hidden=false;pilot070Update("Sprawdź zakres. Jeszcze niczego nie odczytałem.")}catch(e){pilot070Update(e.message)}finally{busy=false;el("pilot071-current").disabled=!!pilot070Token}};
el("pilot074-health").onclick=async()=>{if(busy||el("pilot071-current").checked)return;busy=true;pilot070Forget();const body=el("pilot070-goal").value;try{const r=await api("pilot074_health_prepare",{goal:body});pilot074HealthBody=body;if(!chatSnapshot068(r))chatRender(r.history);pilot070Token=r.token;el("pilot070-preview").textContent=r.preview;el("pilot070-select").hidden=false;el("pilot070-discard").hidden=false;pilot070Update("Sprawdź zakres. Jeszcze niczego nie odczytałem.")}catch(e){pilot070Update(e.message)}finally{busy=false;el("pilot071-current").disabled=!!pilot070Token}};
function pilot074Draw(result){
 el("pilot074-pending").hidden=false;pilot074Receipt=result.receipt_sha;pilot074Operation=null;el("pilot074-confirm").hidden=true;el("pilot074-choice").textContent="";
 el("pilot074-partial").textContent=result.answer;el("pilot070-discard").hidden=true;
 const select=el("pilot074-failed");select.replaceChildren();
 for(const x of (result.retry_options||[])){const o=document.createElement("option");o.value=x.id;o.textContent=x.path;select.append(o)}
 el("pilot074-retry").disabled=!select.options.length;
 pilot070Update("Podgląd częściowy. Jeszcze nie zapisano końcowej odpowiedzi w rozmowie.");
}
async function pilot074Review(action){
 if(busy||!pilot074Receipt)return;busy=true;pilot074Operation=null;el("pilot074-confirm").hidden=true;
 try{const id=action==="retry"?el("pilot074-failed").value:null;const r=await api("pilot074_health_review",{action,step_id:id,receipt_sha:pilot074Receipt});
 if(r.receipt_sha!==pilot074Receipt)throw Error("Podgląd nieaktualny.");
 pilot074Operation={token:r.token,action,id};el("pilot074-choice").textContent=action==="retry"?"Ponowię tylko: "+r.path:action==="accept_partial"?"Zapiszę wyłącznie pokazany częściowy wynik, bez dodatkowych odczytów.":"Odrzucę pokazany plan, bez nowych odczytów.";
 el("pilot074-confirm").hidden=false;
 }catch(e){pilot070Update(e.message)}finally{busy=false}
}
el("pilot074-failed").onchange=()=>{pilot074Operation=null;el("pilot074-confirm").hidden=true;el("pilot074-choice").textContent=""};
el("pilot074-retry").onclick=()=>pilot074Review("retry");
el("pilot074-accept").onclick=()=>pilot074Review("accept_partial");
el("pilot074-discard").onclick=()=>pilot074Review("discard");
el("pilot074-confirm").onclick=()=>{const x=pilot074Operation;if(!x||x.action==="retry"&&el("pilot074-failed").value!==x.id)return;pilot074Operation=null;pilot070Run({op:"health_operation",token:x.token,confirmation:true})};
function pilot074Result(result){
 if(result.status==="pending_partial"){pilot074Draw(result);return}
 pilot070Forget();
 pilot070Update(result.status==="paused"?result.answer:result.status==="discarded"?"Plan odrzucony.":result.status==="verified"||result.status==="inconclusive"?"Wynik zapisany w rozmowie.":"Sprawdź aktualny zapis planu.");
}
el("pilot077-review").onclick=async()=>{if(busy)return;busy=true;pilot070Forget();try{const r=await api("pilot077_review_recover",{confirmation:true});el("pilot070-goal").value=r.read_goal;el("pilot070-rules").value=r.criteria_goal;el("pilot071-current").checked=r.mode==="fresh_criteria071";if(r.mode==="fresh_criteria071")pilot071CurrentBody=r.criteria_goal;if(r.mode==="exact_health074")pilot074HealthBody=r.read_goal;pilot077Recovered=[r.read_goal,r.criteria_goal,r.mode==="fresh_criteria071"];pilot070Token=r.token;el("pilot070-preview").textContent=r.preview;el("pilot070-select").hidden=false;el("pilot070-discard").hidden=false;el("pilot071-current").disabled=true;pilot070Update("Sprawdź odzyskany zakres. Niczego jeszcze nie odczytałem.")}catch(e){pilot070Update(e.message)}finally{busy=false}};
el("pilot070-discard").onclick=async()=>{if(busy)return;busy=true;try{await api("pilot070_read_discard",{confirmation:true});pilot070Forget();pilot070Update("Plan odrzucony.")}catch(e){pilot070Update(e.message)}finally{busy=false}};
async function pilot070Run(data){
 if(busy||!token||expired059)return;busy=true;const c=new AbortController();pilot070Abort=c;el("pilot070-stop").hidden=false;pilot070Forget();
 try{
  const perform=async lock=>{
   if(!lock)throw Error("Bob już pracuje w innym oknie.");
   const response=await fetch("/api/pilot070_read_stream",{method:"POST",signal:c.signal,headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify(data),credentials:"omit",cache:"no-store"});
   if(response.status===403)throw sessionLost059();if(!response.ok)throw Error("Nie potwierdziłem planu.");
   const reader=response.body.getReader(),decoder=new TextDecoder();let pending="",result=null;
   while(true){const {done,value}=await reader.read();pending+=decoder.decode(value||new Uint8Array(),{stream:!done});const lines=pending.split("\\n");pending=lines.pop();
    for(const line of lines){if(!line)continue;const e=JSON.parse(line);if(e.error)throw Error(e.error);if(e.progress)pilot070Update("Lokalny krok "+e.progress.id+" · "+e.progress.event);if(e.result)result=e.result;}if(done)break;}
   if(!result)throw Error("Brak potwierdzonego wyniku. Sprawdź zapis planu.");
   if(result.history&&!chatSnapshot068(result))chatRender(result.history);pilot074Result(result);
  };
  if(navigator.locks&&typeof navigator.locks.request==="function")await navigator.locks.request("bob-local-chat068",{ifAvailable:true},perform);else await perform(true);
 }catch(e){if(c.signal.aborted){try{let state=await api("pilot070_read_progress");state.status==="pending_partial"||state.status==="paused"?pilot074Result(state):pilot070Update("Odczyt zatrzymany. Sprawdź aktualny zapis.")}catch(_){pilot070Update("Sprawdź zapis planu przed wznowieniem.")}}else pilot070Update(e.message)}
 finally{pilot070Abort=null;el("pilot070-stop").hidden=true;busy=false}
}
el("pilot070-select").onclick=()=>{if(pilot077Recovered&&(el("pilot070-goal").value!==pilot077Recovered[0]||el("pilot070-rules").value!==pilot077Recovered[1]||el("pilot071-current").checked!==pilot077Recovered[2])){pilot070Update("Zakres zmienił się. Pokaż nowy plan.");return;}if(pilot074HealthBody!==null&&el("pilot070-goal").value!==pilot074HealthBody){pilot070Update("Cel zmienił się. Najpierw sprawdź nowy plan.");return;}if(pilot071CurrentBody!==null&&el("pilot070-rules").value!==pilot071CurrentBody){pilot070Update("Warunki zmieniły się. Najpierw sprawdź nowy plan.");return;}if(pilot070Token)pilot070Run({op:"select",token:pilot070Token,confirmation:true})};
el("pilot070-resume").onclick=()=>pilot070Run({op:"resume",confirmation:true});
el("pilot070-stop").onclick=()=>{if(pilot070Abort)pilot070Abort.abort()};
let public070Token=null,public070Op=null,public070Abort=null,public070Receipt=null;
function public070EnableState(enabled){el("public070-enable").hidden=enabled;el("public070-controls").hidden=!enabled;}
function public070Status(s){el("public070-status").textContent=s;status(s);}
function public070Forget(){public070Token=null;public070Op=null;el("public070-select").hidden=true;el("public070-preview").textContent="";}
function public070ClearView(){public070Forget();public070Receipt=null;el("public070-result").textContent="";el("public070-sources").replaceChildren();el("public070-publish").hidden=true;el("public070-retry").hidden=true;}
function public070Review(r,op){public070Token=r.token;public070Op=op;el("public070-preview").textContent=r.preview;el("public070-select").hidden=false;public070Status("Sprawdź dokładne adresy. Nie wysłałem zapytania do internetu.");}
function public070Draw(r){
 const a=r.anchor;public070Receipt=a&&{goal_sha:a.goal_sha,session:a.session,receipt_id:a.receipt_id};if(!public070Receipt)throw Error("Niepotwierdzony zakres odczytu.");
 el("public070-result").textContent=r.answer||"";const target=el("public070-sources");target.replaceChildren();
 for(const card of r.source_cards||[]){const c=document.createElement("div"),p=document.createElement("p"),btn=document.createElement("button");p.textContent=card.context+" — "+card.url;c.append(p);try{const u=new URL(card.url);if(u.protocol==="https:"&&!u.username&&!u.password&&!u.search&&!u.hash){btn.textContent="Otwórz odczytane źródło (nowy odczyt)";btn.type="button";btn.onclick=()=>{if(!busy){browser066ShowPanel();browser066Act("open",{address:card.url});}};c.append(btn)}}catch(_){}target.append(c);}
 el("public070-publish").hidden=false;el("public070-retry").hidden=!(r.retry_urls||[]).length;
 public070Status(r.status==="paused"?"Wstrzymano lub brak odczytu. Wznów tylko po nowej zgodzie.":"Zapisane odczyty, nie potwierdzone fakty.");
}
el("pilot070-public").addEventListener("toggle",async()=>{if(!el("pilot070-public").open||busy)return;try{const r=await api("pilot070_public_status");public070EnableState(r.enabled)}catch(e){public070Status(e.message)}});
el("public070-enable").onclick=async()=>{if(busy||!confirm("Włączyć test dwóch publicznych adresów? Każdy odczyt wymaga osobnego wyboru."))return;busy=true;try{public070EnableState((await api("pilot070_public_enable",{confirmation:true})).enabled)}catch(e){public070Status(e.message)}finally{busy=false}};
el("public070-disable").onclick=async()=>{if(busy||!confirm("Wyłączyć test publiczny?"))return;busy=true;try{public070EnableState((await api("pilot070_public_disable",{confirmation:true})).enabled);public070ClearView()}catch(e){public070Status(e.message)}finally{busy=false}};
el("public070-review").onclick=async()=>{if(busy)return;busy=true;public070Forget();try{const r=await api("pilot070_public_prepare",{url_a:el("public070-url-a").value,url_b:el("public070-url-b").value,topic:el("public070-topic").value,phrase:el("public070-phrase").value,measure_before:el("public070-before").value,measure_unit:el("public070-unit").value,measure_after:el("public070-after").value});public070Review(r,"start")}catch(e){public070Status(e.message)}finally{busy=false}};
el("public070-recover").onclick=async()=>{if(busy)return;busy=true;try{public070Draw(await api("pilot070_public_recover",{confirmation:true}))}catch(e){public070Status(e.message)}finally{busy=false}};
el("public070-retry").onclick=async()=>{if(busy)return;busy=true;try{public070Review(await api("pilot070_public_retry_prepare",{confirmation:true}),"retry")}catch(e){public070Status(e.message)}finally{busy=false}};
el("public070-discard").onclick=async()=>{if(busy||(!public070Token&&!public070Receipt))return;busy=true;try{const review=public070Token;await api("pilot070_public_discard",review?{token:review,confirmation:true}:{...public070Receipt,confirmation:true});if(review)public070Forget();else public070ClearView();public070Status(review?"Odrzucono przegląd zakresu.":"Odrzucono plan.")}catch(e){public070Status(e.message)}finally{busy=false}};
el("public070-publish").onclick=async()=>{if(busy||!public070Receipt)return;busy=true;try{await chatResult(await api("pilot070_public_publish",{...public070Receipt,confirmation:true}));public070ClearView();public070Status("Odczyt zapisany w rozmowie.")}catch(e){public070Status(e.message)}finally{busy=false}};
async function public070Run(){
 if(busy||!public070Token||!token||expired059)return;busy=true;const data={op:public070Op,token:public070Token,confirmation:true};public070Forget();const c=new AbortController();public070Abort=c;el("public070-stop").hidden=false;
 try{
  const perform=async lock=>{if(!lock)throw Error("Bob już pracuje w innym oknie.");const response=await fetch("/api/pilot070_public_stream",{method:"POST",signal:c.signal,headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify(data),credentials:"omit",cache:"no-store"});
   if(response.status===403)throw sessionLost059();if(!response.ok)throw Error("Nie potwierdziłem publicznego odczytu.");
   const reader=response.body.getReader(),decoder=new TextDecoder();let pending="",result=null;
   while(true){const {done,value}=await reader.read();pending+=decoder.decode(value||new Uint8Array(),{stream:!done});const lines=pending.split("\\n");pending=lines.pop();
    for(const line of lines){if(!line)continue;const e=JSON.parse(line);if(e.error)throw Error(e.error);if(e.progress)public070Status(e.progress.url+" · "+e.progress.state);if(e.result)result=e.result;}if(done)break;}
   if(!result)throw Error("Brak potwierdzonego odczytu. Sprawdź zapis.");if(result.history&&!chatSnapshot068(result))chatRender(result.history);public070Draw(result);
  };
  if(navigator.locks&&typeof navigator.locks.request==="function")await navigator.locks.request("bob-local-chat068",{ifAvailable:true},perform);else await perform(true);
 }catch(e){if(c.signal.aborted){try{public070Draw(await api("pilot070_public_recover",{confirmation:true}))}catch(_){public070Status("Odczyt zatrzymany. Sprawdź zapis.")}}else public070Status(e.message)}
 finally{public070Abort=null;el("public070-stop").hidden=true;busy=false}
}
el("public070-select").onclick=public070Run;
el("public070-stop").onclick=()=>{if(public070Abort)public070Abort.abort()};
el("chat-send").addEventListener("click",()=>{if(!busy)public070ClearView()});
el("chat-clear").addEventListener("click",()=>{if(!busy)public070ClearView()});

function experience070Status(text){el("experience070-status").textContent=text;}
function experience070State(state){
 el("experience070-enable").hidden=state!=="disabled";el("experience070-offer").hidden=state!=="enabled";el("experience070-list").hidden=state!=="enabled";el("experience070-erase").hidden=state==="disabled";
 if(state==="unavailable")experience070Status("Pamięć metod niedostępna. Nie usunięto żadnych wpisów.");
}
async function experience070Refresh(){const r=await api("experience070_status");experience070State(r.state);}
el("experience070-panel").addEventListener("toggle",async()=>{if(!el("experience070-panel").open||busy)return;try{await experience070Refresh()}catch(e){experience070Status(e.message)}});
el("experience070-enable").onclick=async()=>{if(busy||!confirm("Włączyć pamięć sprawdzonych metod? Nie zapisuje wyników ani nazw plików i nie uruchamia zadań samodzielnie."))return;busy=true;try{let r=await api("experience070_enable",{confirmation:true});experience070State(r.state);experience070Status(r.enabled?"Włączono pamięć metod.":"Nie włączono pamięci metod.")}catch(e){experience070Status(e.message)}finally{busy=false}};
el("experience070-offer").onclick=async()=>{if(busy)return;busy=true;try{const m=await api("experience070_offer");if(m.state!=="confirm"){experience070Status("Brak aktualnego potwierdzonego wyniku do zapamiętania.");return;}if(!confirm("Zapamiętać tę sprawdzoną metodę? Odczyty: "+m.reads+", sprawdzenia: "+m.checks+". W tym projekcie przez 30 dni."))return;const r=await api("experience070_learn",{challenge:m.challenge,confirmation:true});experience070Status(r.receipt_id?"Zapamiętano sprawdzoną metodę.":"Nie zapamiętano: wynik lub zakres nie jest aktualny.")}catch(e){experience070Status(e.message)}finally{busy=false}};
async function experience070List(){
 const m=await api("experience070_list");el("experience070-rows").replaceChildren();
 if(m.state!=="ready"){experience070Status("Pamięć metod niedostępna. Nie usunięto żadnych wpisów.");return;}
 if(!m.rows.length){experience070Status("Brak zapisanych metod w tym projekcie.");return;}
 for(const r of m.rows){
  const card=document.createElement("div"),title=document.createElement("p"),id=r.id;
  title.textContent="Metoda "+id.slice(0,12)+" · "+({active:"Aktywna",revoked:"Wyłączona",expired:"Wygasła",clock:"Zegar"}[r.status]||"Nieznana");card.appendChild(title);
  for(const [op,label] of [["revoke","Wyłącz metodę"],["delete","Usuń metodę"]]){
   if(op==="revoke"&&r.status==="revoked")continue;
   const button=document.createElement("button");button.type="button";button.textContent=label;button.onclick=async()=>{if(busy||!confirm(label+"? Tylko ta metoda. Pliki i rozmowy bez zmian."))return;busy=true;try{const x=await api("experience070_manage",{challenge:m.challenge,id,action:op,confirmation:true});experience070Status(x.changed?"Zmieniono pamięć metod.":"Nie zmieniono pamięci metod.");await experience070List()}catch(e){experience070Status(e.message)}finally{busy=false}};card.appendChild(button);
  }
  el("experience070-rows").appendChild(card);
 }
}
el("experience070-list").onclick=async()=>{if(busy)return;busy=true;try{await experience070List()}catch(e){experience070Status(e.message)}finally{busy=false}};
el("experience070-erase").onclick=async()=>{if(busy||!confirm("Usunąć wszystkie metody z tego urządzenia, także z innych projektów? Pliki, klucz planu i rozmowy pozostaną bez zmian."))return;busy=true;try{const r=await api("experience070_erase",{confirmation:true});el("experience070-rows").replaceChildren();experience070State(r.state);experience070Status(r.erased?"Usunięto pamięć metod urządzenia.":"Nie potwierdzono usunięcia pamięci.")}catch(e){experience070Status(e.message)}finally{busy=false}};

el("chat-clear").addEventListener("click",async()=>{if(!busy&&confirm("Wyczyścić lokalną historię rozmowy?")){const r=await api("chat_clear");pilot070Forget();resetPreview();++previewSession;previewCache.clear();docx076RetireView(r.chat_epoch068);if(Number.isSafeInteger(r.chat_epoch068))chatEpoch068=r.chat_epoch068;chatRender([])}});
window.setInterval(async()=>{if(busy||!ghConnected)return;busy=true;try{await chatResult(await api("chat_poll"))}catch(e){status(e.message)}finally{busy=false}},30000);
api("chat_history").then(r=>{if(!chatSnapshot068(r))chatRender(r.history);autoLabel(r.auto_workshop)}).catch(e=>status(e.message));
el("ghstartup").onclick=async()=>{if(busy)return;busy=true;try{const r=await api("gh_startup",{confirmation:true});if(r.info)connected(r.info);else{el("workshop-status").textContent=r.public_ok?"Warsztat GitHub gotowy (odczyt). Nadaj dostęp raz, aby zlecać zadania.":"Warsztat skonfigurowany. Nie potwierdzono połączenia; nadaj dostęp poniżej.";}}catch(e){status(e.message)}finally{busy=false}};
let suggestion=null;
el("route-task").addEventListener("click",async()=>{if(busy)return;busy=true;status("Dobieram narzędzie…");try{suggestion=await api("route_task",{task:el("task").value.trim()});el("route-result").textContent=suggestion.label+"\\n"+suggestion.reason;el("route-use").disabled=suggestion.destination==="none";status("Propozycja narzędzia.")}catch(e){suggestion=null;el("route-use").disabled=true;status(e.message)}finally{busy=false}});
el("route-use").addEventListener("click",()=>{if(busy||!suggestion)return;if(el("task").value.trim()!==suggestion.prompt){status("Opis zmienił się. Dobierz narzędzie ponownie.");return}const id={model3d:"creative-task",material:"material-task",image:"photo-task",chat:"chat-input"}[suggestion.destination];if(!id)return;const target=el(id);if(target.value.trim()&&target.value.trim()!==suggestion.prompt){status("Pole zawiera już własny tekst. Nie zastępuję go.");return}if(id==="chat-input")showTools(false);target.value=suggestion.prompt;target.dispatchEvent(new Event("input",{bubbles:true}));target.scrollIntoView({behavior:"smooth",block:"center"});target.focus();status("Wstawiłem opis. Sam zdecyduj, czy go wysłać.")});
el("send").addEventListener("click",run);
el("search-project").addEventListener("click",async()=>{if(busy)return;try{const r=await api("search",{query:el("search-query").value.trim(),directory:el("search-directory").value.trim()});answer(JSON.stringify(r,null,2));}catch(e){status(e.message)}});\nel("list").addEventListener("click",async()=>{if(busy)return;try{answer((await api("files")).files.join("\\n"));}catch(e){status(e.message)}});
el("remember").addEventListener("click",async()=>{if(busy)return;try{await api("remember",{task:el("lesson-task").value,lesson:el("lesson").value});status("Zapisano doświadczenie.");el("lesson").value="";}catch(e){status(e.message)}});
function options(id,rows,label,value){
 const select=el(id);select.replaceChildren();for(const row of rows){const o=document.createElement("option");o.value=value(row);o.textContent=label(row);select.append(o)}
}
function connected(info){
 ghConnected=Boolean(info);el("ghstatus").textContent=info?"Połączono: "+info.repo+(info.remembered===true?" • dostęp zapamiętany":info.remembered===false?" • tylko bieżąca sesja":""):"Niepołączono.";el("workshop-status").textContent=info?"GitHub połączony: "+info.repo:"Warsztat wybrany. Nadaj dostęp do zapisu.";el("workshop-auth").hidden=Boolean(info);
 options("ghbranch",info?info.branches:[],x=>x.branch,x=>x.branch);
 options("ghrun",info?info.runs:[],x=>x.run_id+" • "+(x.conclusion||x.status),x=>x.run_id);
 if(!info)options("ghworkflow",[],x=>x,x=>x);render(currentProposals);
}
function showPlan(plan){
 const box=el("ghplan");box.replaceChildren();
 const h=document.createElement("p");h.textContent=JSON.stringify({...plan,diff:undefined},null,2);box.append(h);
 if(plan.diff){const pre=document.createElement("pre");pre.textContent=plan.diff;box.append(pre)}
 const yes=document.createElement("button");yes.textContent="Zatwierdź dokładnie tę operację";yes.addEventListener("click",async()=>{if(busy)return;if(!confirm(plan.warning+"\\nRepozytorium: "+plan.repo+"\\nCzy na pewno wykonać?"))return;yes.disabled=true;busy=true;try{const result=await api("gh_execute",{id:plan.id,confirmation:"TAK"});el("ghresult").textContent=JSON.stringify(result.result,null,2);connected(result.info);box.replaceChildren();}catch(e){el("ghstatus").textContent=e.message;}finally{busy=false}});box.append(yes);
 const no=document.createElement("button");no.textContent="Odrzuć";no.className="secondary";no.addEventListener("click",async()=>{try{await api("gh_discard",{id:plan.id});box.replaceChildren();}catch(e){el("ghstatus").textContent=e.message;}});box.append(no);
}
el("ghconnect").addEventListener("click",async()=>{if(busy)return;const tokenValue=el("ghtoken").value;el("ghtoken").value="";busy=true;try{connected(await api("gh_connect",{owner:el("ghowner").value.trim(),repo:el("ghrepo").value.trim(),token:tokenValue,remember:el("ghrememberkey").checked}));}catch(e){connected(null);el("ghstatus").textContent=e.message;}finally{busy=false}});
el("ghdisconnect").addEventListener("click",async()=>{if(busy)return;try{await api("gh_disconnect");connected(null);el("ghplan").replaceChildren()}catch(e){el("ghstatus").textContent=e.message}});
el("ghworkflows").addEventListener("click",async()=>{if(busy)return;try{const r=await api("gh_workflows");options("ghworkflow",r.workflows,x=>x.name+" ("+x.path+")",x=>x.id)}catch(e){el("ghstatus").textContent=e.message}});
el("ghdispatch").addEventListener("click",async()=>{if(busy)return;try{showPlan(await api("gh_plan_dispatch",{workflow_id:el("ghworkflow").value,branch:el("ghbranch").value}))}catch(e){el("ghstatus").textContent=e.message}});
el("ghpr").addEventListener("click",async()=>{if(busy)return;try{showPlan(await api("gh_plan_pr",{branch:el("ghbranch").value}))}catch(e){el("ghstatus").textContent=e.message}});
el("ghcheck").addEventListener("click",async()=>{if(busy)return;try{const r=await api("gh_check",{run_id:el("ghrun").value});el("ghresult").textContent=JSON.stringify(r.result,null,2);connected(r.info)}catch(e){el("ghstatus").textContent=e.message}});
el("ghartifacts").addEventListener("click",async()=>{if(busy)return;try{const r=await api("gh_artifacts",{run_id:el("ghrun").value});el("ghresult").textContent=JSON.stringify(r.artifacts,null,2);const a=el("ghartifact-link");a.href=r.run_url;a.textContent="Otwórz wyniki w GitHub"}catch(e){el("ghstatus").textContent=e.message}});
el("ghremember").addEventListener("click",async()=>{if(busy||!el("lesson-task").value.trim()||!el("lesson").value.trim())return;try{await api("gh_remember",{run_id:el("ghrun").value,task:el("lesson-task").value,lesson:el("lesson").value,confirmation:"TAK"});el("ghstatus").textContent="Zapisano wniosek z potwierdzonym wynikiem CI."}catch(e){el("ghstatus").textContent=e.message}});
el("inspect-godot").addEventListener("click",async()=>{if(busy)return;try{el("inspect-result").textContent=JSON.stringify(await api("inspect",{kind:"godot"}),null,2)}catch(e){el("inspect-result").textContent=e.message}});
el("inspect-file").addEventListener("click",async()=>{if(busy)return;try{el("inspect-result").textContent=JSON.stringify(await api("inspect",{kind:"file",path:el("inspect-path").value.trim()}),null,2)}catch(e){el("inspect-result").textContent=e.message}});
el("sandbox-prepare").addEventListener("click",async()=>{if(busy||!confirm("Utworzyć odrębną kopię małego projektu do testów w Windows Sandbox? Żaden kod nie zostanie uruchomiony na hoście."))return;busy=true;try{const p=await api("sandbox_prepare");el("sandbox-id").value=p.job_id;el("sandbox-result").textContent=JSON.stringify(p,null,2)}catch(e){el("sandbox-result").textContent=e.message}finally{busy=false}});
el("sandbox-godot").addEventListener("click",async()=>{if(busy||!confirm("Skopiować wybrany Godot i mały projekt do odrębnego pakietu Windows Sandbox? Test sprawdzi tylko parsowanie GDScript, nie zachowanie gry."))return;busy=true;try{const p=await api("sandbox_godot",{engine:el("godot-engine").value.trim(),script:el("godot-script").value.trim()});el("sandbox-id").value=p.job_id;el("sandbox-result").textContent=JSON.stringify(p,null,2)}catch(e){el("sandbox-result").textContent=e.message}finally{busy=false}});
el("sandbox-read").addEventListener("click",async()=>{if(busy)return;try{el("sandbox-result").textContent=JSON.stringify(await api("sandbox_read",{job_id:el("sandbox-id").value.trim()}),null,2)}catch(e){el("sandbox-result").textContent=e.message}});
el("sandbox-remember").addEventListener("click",async()=>{if(busy||!el("lesson-task").value.trim()||!el("lesson").value.trim())return;if(!confirm("Zapisać wniosek z zakończonego raportu? Raport z gościa jest wynikiem testu, nie dowodem bezpieczeństwa kodu."))return;try{await api("sandbox_remember",{job_id:el("sandbox-id").value.trim(),task:el("lesson-task").value,lesson:el("lesson").value,confirmation:"TAK"});el("status").textContent="Zapisano doświadczenie z raportu."}catch(e){el("sandbox-result").textContent=e.message}});
el("creative-plan").addEventListener("click",async()=>{if(busy)return;busy=true;status("Model przygotowuje receptę…");try{const r=await api("creative_plan",{task:el("creative-task").value.trim()});el("creative-id").value=r.job_id;el("creative-result").textContent=JSON.stringify(r,null,2);el("creative-image").style.display="none";status("Recepta do przeglądu.")}catch(e){status(e.message)}finally{busy=false}});
el("creative-render").addEventListener("click",async()=>{if(busy||!el("creative-id").value||!confirm("Uruchomić wskazany Blender z dołączonym skryptem i receptą? Wyniki powstaną w osobnym katalogu, nie w projekcie."))return;busy=true;status("Blender generuje model i render…");try{const r=await api("creative_render",{job_id:el("creative-id").value,engine:el("creative-engine").value.trim()});el("creative-result").textContent=JSON.stringify(r,null,2);const image=await api("creative_preview",{job_id:el("creative-id").value});el("creative-image").src="data:image/png;base64,"+image.data;el("creative-image").style.display="block";status("Model i render gotowe.")}catch(e){status(e.message)}finally{busy=false}});
let photoId="",photoRequest=null,photoVersion=0;
function resetPhotoPlan(){
 photoVersion++;photoId="";photoRequest=null;
 el("photo-render").disabled=true;
 el("photo-image").removeAttribute("src");el("photo-image").style.display="none";
 el("photo-result").textContent="Sprawdź formularz i przygotuj zadanie obrazu.";
 el("photo-model-link").removeAttribute("href");el("photo-model-link").textContent="";
}
for(const id of ["photo-task","photo-seed","photo-steps"])el(id).addEventListener("input",resetPhotoPlan);
el("photo-render").disabled=true;
el("photo-plan").addEventListener("click",async()=>{
 if(busy)return;
 resetPhotoPlan();
 const version=photoVersion,seed=el("photo-seed").value.trim();
 if(!/^[0-9]{1,10}$/.test(seed)||Number(seed)>2147483647){
  el("photo-result").textContent="Podaj ziarno od 0 do 2147483647.";return;
 }
 busy=true;
 try{
  const result=await api("photo_plan",{prompt:el("photo-task").value.trim(),steps:Number(el("photo-steps").value),seed:Number(seed)});
  if(version!==photoVersion)return;
  photoId=result.job_id;photoRequest=result.request;
  el("photo-result").textContent=JSON.stringify(result,null,2);el("photo-render").disabled=false;
  const a=el("photo-model-link");a.href=result.model_url;a.textContent="Opcjonalne pobranie modelu (1,85 GB)";
  status("Zadanie do przeglądu.");
 }catch(e){if(version===photoVersion)el("photo-result").textContent=e.message}
 finally{busy=false}
});
el("photo-render").addEventListener("click",async()=>{
 if(busy||!photoId||!photoRequest||!confirm("Wygenerować obraz z wybranym modelem lokalnym? Może to potrwać kilka minut."))return;
 const version=photoVersion,id=photoId;
 busy=true;status("Generator obrazu pracuje…");
 try{
  const result=await api("photo_render",{job_id:id,expected_request:photoRequest,engine:el("photo-engine").value.trim(),model:el("photo-model").value.trim()});
  if(version!==photoVersion)return;
  el("photo-result").textContent=JSON.stringify(result,null,2);
  const image=await api("photo_preview",{job_id:id});
  if(version!==photoVersion)return;
  el("photo-image").src="data:image/png;base64,"+image.data;el("photo-image").style.display="block";
  el("photo-render").disabled=true;status("Obraz AI gotowy.");
 }catch(e){if(version===photoVersion){el("photo-result").textContent=e.message;status("Nie potwierdziłem wyniku generatora.")}}
 finally{busy=false;if(version!==photoVersion)status("Opis zmieniono. Sprawdź formularz.")}
});
let materialId="";
async function materialPreview(){if(!materialId)return;const r=await api("material_preview",{job_id:materialId,name:el("material-map").value});el("material-image").src="data:image/png;base64,"+r.data;el("material-image").style.display="block"}
el("material-preset").addEventListener("click",async()=>{if(busy)return;try{const r=await api("material_preset",{kind:el("material-kind").value,resolution:Number(el("material-size").value),seed:Number(el("material-seed").value)});materialId=r.job_id;el("material-result").textContent=JSON.stringify(r,null,2);el("material-image").style.display="none";status("Recepta materiału do przeglądu.")}catch(e){status(e.message)}});
el("material-plan").addEventListener("click",async()=>{if(busy)return;busy=true;status("AI dobiera materiał…");try{const r=await api("material_plan",{task:el("material-task").value.trim(),resolution:Number(el("material-size").value),seed:Number(el("material-seed").value)});materialId=r.job_id;el("material-result").textContent=JSON.stringify(r,null,2);el("material-image").style.display="none";status("Recepta materiału do przeglądu.")}catch(e){status(e.message)}finally{busy=false}});
el("material-render").addEventListener("click",async()=>{if(busy||!materialId||!confirm("Wygenerować cztery mapy w osobnym katalogu?"))return;busy=true;status("Generuję tekstury…");try{const r=await api("material_render",{job_id:materialId});el("material-result").textContent=JSON.stringify(r,null,2);await materialPreview();status("Materiał gotowy.")}catch(e){status(e.message)}finally{busy=false}});
el("material-from-photo").addEventListener("click",async()=>{if(busy||!confirm("Odczytać wskazany PNG i zapisać osobne kwadratowe mapy? Prostokątny obszar zostanie przycięty do centralnego kwadratu bez rozciągania; część kadru może zostać pominięta. Oryginał pozostanie bez zmian."))return;busy=true;status("Przetwarzam teksturę…");try{const r=await api("material_from_photo",{source:el("material-source").value.trim(),resolution:Number(el("material-size").value),roughness:Number(el("material-rough").value),strength:Number(el("material-strength").value)});materialId=r.job_id;el("material-result").textContent=JSON.stringify(r,null,2);await materialPreview();status("Materiał gotowy.")}catch(e){status(e.message)}finally{busy=false}});
el("material-map").addEventListener("change",async()=>{if(busy)return;try{await materialPreview()}catch(e){status(e.message)}});
el("close").addEventListener("click",async()=>{if(busy||!confirm("Zakończyć lokalną sesję?"))return;try{await api("close");document.body.textContent="Agent zakończony. Możesz zamknąć kartę.";}catch(e){status(e.message)}});
api("info").then(r=>{el("project").textContent=r.project;el("network").textContent=r.network?"GitHub: publiczny odczyt włączony.":"GitHub: wyłączony. Tryb lokalny.";render(r.proposals)}).catch(e=>{status(e.message);answer("Uruchom aplikację ponownie, aby otrzymać nową sesję.")});
</script></body></html>"""

from creative_recipe import CreativeJobs, model_recipe
from photo_jobs import PhotoJobs, verify_png
from material_jobs import MaterialJobs, preset as material_preset, plan_model as material_plan
from task_router import route as route_task

class State:
    def __init__(self, workspace, memory, model, network=False):
        self.w=workspace;self.m=memory;self.agent=Agent(workspace,memory,model,network)
        self.repo=None;self.journal=Journal(memory.db);self.credential=WindowsCredential()
        from heavy_local068 import release_owned
        self.creative=CreativeJobs(Path.home()/"LocalAgent"/"creative-jobs",before_compute=lambda:release_owned(self.agent.model))
        self.photos=PhotoJobs(Path.home()/"LocalAgent"/"photo-jobs")
        self.materials=MaterialJobs(Path.home()/"LocalAgent"/"material-jobs",before_compute=lambda:release_owned(self.agent.model))
        self.sandbox=SandboxJobs(Path.home()/"LocalAgent"/"sandbox-jobs",Path(__file__).resolve().parent/"python")
        from undo050 import UndoJournal
        self.undo=UndoJournal(memory.db)
        from edit_history051 import EditHistory
        self.edit_history=EditHistory(memory.db)
        self.chat=ChatAgent(self)
        from browser_session066 import Browser066
        self.browser066=Browser066()
        self.token=secrets.token_urlsafe(32)
        self.nonce=secrets.token_urlsafe(16)
        self.local_app_ticket=None
    def proposals(self):
        items=[]
        for key,row in self.w.pending.items():
            try:old=self.w.proposal_read(row)
            except FileNotFoundError:old=""
            diff="".join(difflib.unified_diff(old.splitlines(True),row["text"].splitlines(True),fromfile="przed",tofile="po"))
            items.append({"id":key,"path":row["path"],"undo":bool(row.get("undo")),"diff":diff or "(brak różnic)"})
        for key,rows in self.w.groups.items():
            diff="".join("".join(difflib.unified_diff(r["text"].splitlines(True),r["new_text"].splitlines(True),fromfile=r["path"]+" przed",tofile=r["path"]+" po")) for r in rows)
            items.append({"id":key,"group":True,"path":"GRUPA: "+", ".join(r["path"] for r in rows),"diff":diff})
        return items
    def action(self,name,data):
        import docx_review076,local_restore079
        if name in local_restore079.ACTIONS:return local_restore079.action(self,name,data)
        if name in docx_review076.ACTIONS:return docx_review076.action(self,name,data)
        try:return self._action076(name,data)
        finally:
            # Passive invalidation only: no reads or peer cancellation.
            x=getattr(self,'_docx076_review',None)
            if x is not None:x.retire_if_changed()
            restore=getattr(self,"_restore079",None)
            if restore is not None:restore.retire_if_changed()
    def _action076(self,name,data):
        import revision_gui076
        if name in revision_gui076.ACTIONS:return revision_gui076.action(self,name,data)
        if name=="chat_unmet_choice075":
            import unmet_choice075
            return unmet_choice075.choose(self.chat,data)
        import unmet_choice075
        unmet_choice075.before_owner_event(self.chat,name)
        if name in ("turn070_status","turn070_enable","turn070_disable","turn070_choose"):
            import turn_frame_gui070
            return turn_frame_gui070.action(self,name,data)
        import program_pilot_gui070
        if name in program_pilot_gui070.ACTIONS:return program_pilot_gui070.action(self,name,data)
        import saved_spatial_gui076
        if name in saved_spatial_gui076.ACTIONS:
            import geometry_gui070
            result=geometry_gui070.action(self,name,data)
            revision_gui076.geometry_owner_accepted(self,name)
            return result
        if name in ("pilot070_geometry_status","pilot070_geometry_enable","pilot070_geometry_disable","pilot070_geometry_prepare","pilot070_geometry_select","pilot070_geometry_discard","pilot070_geometry_export","pilot070_geometry_revise","pilot070_geometry_spatial_context","pilot070_geometry_spatial_prepare"):
            import geometry_gui070
            result=geometry_gui070.action(self,name,data)
            revision_gui076.geometry_owner_accepted(self,name)
            return result
        if name in ("experience070_status","experience070_enable","experience070_erase","experience070_list","experience070_offer","experience070_learn","experience070_manage","experience070_suggest","experience070_select"):
            import experience_gui070
            return experience_gui070.action(self,name,data)
        if name in ("pilot070_read_status","pilot070_read_enable","pilot070_read_disable","pilot070_read_prepare","pilot070_read_prepare_current","pilot074_health_prepare","pilot074_health_review","pilot070_read_discard","pilot070_read_progress","pilot077_review_recover"):
            import read_pilot_gui070
            return read_pilot_gui070.action(self,name,data)
        if name in ("pilot070_public_status","pilot070_public_enable","pilot070_public_disable","pilot070_public_prepare","pilot070_public_recover","pilot070_public_retry_prepare","pilot070_public_publish","pilot070_public_discard"):
            import public_pilot_gui070
            return public_pilot_gui070.action(self,name,data)
        if name=="info":return {"project":str(self.w.root),"network":self.agent.network,"proposals":self.proposals()}
        if name=="chat_starters":
            import chat_starters053, recall_draft059
            return {"starters":chat_starters053.starters(self.w.root.is_dir(),self.chat.last_anchor()),
                    "previous":recall_draft059.last(self.chat.db)}
        if name=="local_app_preview064":
            import local_app_preview064
            a=self.chat.last_anchor();raw=local_app_preview064.verified(self.chat,a)
            ticket=secrets.token_urlsafe(32);self.local_app_ticket=(ticket,time.monotonic()+30,raw)
            return {"ticket":ticket}
        if name=="browser066":
            import browser_review_gui071
            return browser_review_gui071.action(self,data)
        if name=="chat_history":return {"history":self.chat.history(),"auto_workshop":self.chat.auto_enabled()}
        if name=="chat_media":
            return self.chat.preview_media066(data.get("id")) if data.get("preview_only") is True else self.chat.media(data.get("id"))
        if name=="chat_auto":return {"auto_workshop":self.chat.set_auto(data.get("enabled") is True)}
        if name=="chat_clear":
            self.chat.clear()
            import geometry_gui070
            geometry_gui070.cancel(self)
            return {"cleared":True}
        if name=="chat_docx_import069":
            import docx_transfer069
            return docx_transfer069.import_choice(self.chat,data)
        if name=="chat_send":
            import turn_ceiling071
            return turn_ceiling071.run(self.chat,data)
        if name=="chat_poll":return self.chat.poll(explicit=data.get("explicit") is True)
        if name=="chat_recovery_choose":return self.chat.recovery_choose(data.get("id"),data.get("confirmation"))
        if name=="chat_recovery_stop":return self.chat.recovery_stop(data.get("confirmation"))
        if name=="files":return {"files":self.w.list_files()}
        if name=="task":
            text=data.get("text","")
            if not isinstance(text,str) or not text.strip() or len(text)>8000:raise ValueError("Nieprawidłowa długość zadania.")
            return {"answer":self.agent.run(text).replace("Sprawdź /zmiany.","Sprawdź sekcję Propozycje zmian."),"proposals":self.proposals()}
        if name=="apply":
            key=data["id"]
            import project_example_repair065,approval_regression065
            if key in self.w.groups:
                project_example_repair065.verify(self.chat,self.w.groups[key])
                blocked,check=approval_regression065.guard(self.chat,self.w.groups[key],True)
                if blocked:return self.chat.result(check,blocked=True)
                rows=self.w.groups[key]
                if any(r.get("java_import_group069") for r in rows):
                    import java_import_group069
                    java_import_group069.verify(self.chat,rows)
                    result=[]
                    self.w.apply_group(key,final_check=lambda:java_import_group069.verify(self.chat,rows),post_check=lambda:result.append(java_import_group069.verify_applied(self.chat,rows)))
                    self.undo.invalidate()
                    check=result[0]
                elif any(r.get("coding_group068") for r in rows):
                    import coding_group_goal068
                    coding_group_goal068.verify(self.chat,rows)
                    result=[]
                    self.w.apply_group(key,final_check=lambda:coding_group_goal068.verify(self.chat,rows),post_check=lambda:result.append(coding_group_goal068.verify_applied(self.chat,rows)))
                    self.undo.invalidate()
                    check=" Po odczycie zapisanych plików wspólny wynik: "+str(result[0])+"/"+str(result[0])+" zaliczonych lokalnych prób."
                else:
                    self.undo.invalidate()
                    self.w.apply_group(key)
                with self.m.db:self.chat.drafts.forget(key)
                return self.chat.result("Zapisano zatwierdzoną grupę zmian. Nie uruchamiałem projektu."+check)
            anchor=self.chat.last_anchor()
            import trace_keyword_repair067,trace_attribute_repair067
            import schema_defaults_repair067,trace_file_repair067
            schema_defaults_repair067.verify(self.chat,self.w.pending[key])
            trace_file_repair067.verify(self.chat,self.w.pending[key])
            trace_keyword_repair067.verify(self.chat,self.w.pending[key])
            trace_attribute_repair067.verify(self.chat,self.w.pending[key])
            import godot_node_repair067
            godot_node_repair067.verify(self.chat,self.w.pending[key])
            import coding_workflow068
            coding_workflow068.verify(self.chat,self.w.pending[key])
            import review_checks068
            review_checks068.verify(self.chat,self.w.pending[key])
            import goal_repair_follow068
            goal_repair_follow068.verify(self.chat,self.w.pending[key])
            import android_theme_goal069,android_id_goal069,esm_link_goal069,js_numeric_goal069,mutable_default_goal069,cwd_path_goal069,type_cycle_goal069,godot_start_goal069,android_activity_goal069
            android_activity_goal069.verify(self.chat,self.w.pending[key])
            godot_start_goal069.verify(self.chat,self.w.pending[key])
            type_cycle_goal069.verify(self.chat,self.w.pending[key])
            cwd_path_goal069.verify(self.chat,self.w.pending[key])
            mutable_default_goal069.verify(self.chat,self.w.pending[key])
            js_numeric_goal069.verify(self.chat,self.w.pending[key])
            esm_link_goal069.verify(self.chat,self.w.pending[key])
            android_id_goal069.verify(self.chat,self.w.pending[key])
            android_theme_goal069.verify(self.chat,self.w.pending[key])
            import godot_input_repair067,typed_condition_repair067
            godot_input_repair067.verify(self.chat,self.w.pending[key])
            typed_condition_repair067.verify(self.chat,self.w.pending[key])
            import godot_mask_repair067
            godot_mask_repair067.verify(self.chat,self.w.pending[key])
            import godot_signal_repair066,trace_name_repair066
            godot_signal_repair066.verify(self.chat,self.w.pending[key])
            trace_name_repair066.verify(self.chat,self.w.pending[key])
            import example_repair059,symptom_repair066,package_import_repair066,helper_composition066
            helper_composition066.verify(self.chat,self.w.pending[key])
            package_import_repair066.verify(self.chat,self.w.pending[key])
            symptom_repair066.verify(self.chat,self.w.pending[key])
            project_example_repair065.verify(self.chat,[self.w.pending[key]])
            example_repair059.verify(self.chat,self.w.pending[key])
            blocked,check=approval_regression065.guard(self.chat,[self.w.pending[key]])
            if blocked:return self.chat.result(check,blocked=True)
            receipt=self.w.apply(key,self.undo,final_check=lambda:(android_activity_goal069.verify(self.chat,self.w.pending[key]),godot_start_goal069.verify(self.chat,self.w.pending[key]),type_cycle_goal069.verify(self.chat,self.w.pending[key]),cwd_path_goal069.verify(self.chat,self.w.pending[key]),mutable_default_goal069.verify(self.chat,self.w.pending[key]),js_numeric_goal069.verify(self.chat,self.w.pending[key]),esm_link_goal069.verify(self.chat,self.w.pending[key]),android_id_goal069.verify(self.chat,self.w.pending[key]),android_theme_goal069.verify(self.chat,self.w.pending[key]),goal_repair_follow068.verify(self.chat,self.w.pending[key]),coding_workflow068.verify(self.chat,self.w.pending[key]),review_checks068.verify(self.chat,self.w.pending[key]),package_import_repair066.verify(self.chat,self.w.pending[key]),godot_input_repair067.verify(self.chat,self.w.pending[key]),typed_condition_repair067.verify(self.chat,self.w.pending[key]),godot_mask_repair067.verify(self.chat,self.w.pending[key]),schema_defaults_repair067.verify(self.chat,self.w.pending[key]),trace_file_repair067.verify(self.chat,self.w.pending[key]),trace_keyword_repair067.verify(self.chat,self.w.pending[key]),trace_attribute_repair067.verify(self.chat,self.w.pending[key]),godot_node_repair067.verify(self.chat,self.w.pending[key]),godot_signal_repair066.verify(self.chat,self.w.pending[key]),trace_name_repair066.verify(self.chat,self.w.pending[key]),example_repair059.verify(self.chat,self.w.pending[key]) if self.w.pending[key].get("repair_transfer067") else None))
            history_warning=""
            try:self.edit_history.record(self.undo.scope(self.w),receipt["path"],"undo" if receipt.get("undo") else "save")
            except (ValueError,OSError,sqlite3.Error):history_warning=" Nie potwierdzono zapisu historii zmian."
            if receipt.get("undo"):return self.chat.result("Cofnięto poprawkę w "+receipt["path"]+". Ponownie odczytałem plik i potwierdziłem oryginalną treść. Nie uruchamiałem projektu."+history_warning)
            with self.m.db:self.chat.drafts.forget(key)
            return self.chat.result("Zapisano "+receipt["path"]+". Ponownie odczytałem plik i potwierdziłem treść. Nie uruchamiałem projektu."+history_warning+check,anchor=anchor if isinstance(anchor,dict) and anchor.get("kind")=="patch" and anchor.get("proposal")==key else None)
        if name=="discard":
            key=data["id"]
            if key not in self.w.groups and key not in self.w.pending:raise ValueError("Brak bieżącej propozycji.")
            with self.m.db:self.chat.drafts.forget(key)
            if key in self.w.groups:self.w.groups.pop(key)
            else:self.w.pending.pop(key)
            return {"proposals":self.proposals()}
        if name=="search":return self.w.search(data["query"],data.get("directory",""))
        if name=="remember":
            self.m.add(data["task"],data["lesson"]);return {"saved":True}
        if name=="gh_startup":
            # Online status/reconnect is a distinct, explicit tools action.
            if data!={"confirmation":True}:raise ValueError("Najpierw wybierz sprawdzenie warsztatu online.")
            from turn_ceiling071 import require,Effect
            require(Effect.REMOTE)
            if self.repo:return {"info":self.repo.info()}
            token=self.credential.load()
            if token:
                try:
                    self.repo=RepoSession(OWNER,REPO,Transport(token),self.journal);self.agent.repo_session=self.repo
                    return {"info":{**self.repo.info(),"remembered":True}}
                except (ValueError,GitHubError,OSError):pass
            return {"public_ok":public_status()}
        if name=="gh_connect":
            self.repo=None;self.agent.repo_session=None
            self.repo=RepoSession(data["owner"],data["repo"],Transport(data["token"]),self.journal);self.agent.repo_session=self.repo
            if is_workshop(data["owner"],data["repo"]):
                if data.get("remember") is True:
                    try:remembered=self.credential.save(data["token"])
                    except OSError:remembered=False
                else:self.credential.clear();remembered=False
            else:remembered=False
            return {**self.repo.info(),"remembered":remembered}
        if name=="gh_disconnect":
            self.repo=None;self.agent.repo_session=None;self.chat.flow=None;self.credential.clear();return {"disconnected":True}
        if name.startswith("gh_"):
            if self.repo is None:raise ValueError("Połącz wybrane repozytorium.")
            if name=="gh_plan_file":
                if data["id"] in self.w.groups:
                    from project_group import verify
                    rows=self.w.groups[data["id"]]
                    if any(r.get("project_examples065") or r.get("coding_group068") or r.get("java_import_group069") for r in rows):raise ValueError("Ta grupa z lokalnych testów wymaga lokalnej weryfikacji.")
                    if any(r.get("asset_group063") for r in rows):raise ValueError("Ta grupa lokalnych ścieżek wymaga lokalnej weryfikacji.")
                    for r in rows:verify(self.w,r)
                    return self.repo.describe(self.repo.plan_group([{"path":r["path"],"old":r["text"],"content":r["new_text"]} for r in rows]))
                row=self.w.pending[data["id"]]
                if row.get("project_examples065") or row.get("symptom_repair066") or row.get("package_import066") or row.get("composition066") or (row.get("signal_repair066") or row.get("mask_repair067") or row.get("input_repair067")) or row.get("trace_name066") or row.get("node_repair067") or row.get("trace_keyword067") or row.get("trace_attribute067") or row.get("schema_defaults067") or row.get("trace_file067") or row.get("typed_condition067") or row.get("coding_workflow068") or row.get("review_checks068") or "goal_repair_follow068" in row or "android_theme069" in row or "android_id069" in row or "esm_link069" in row or "js_numeric069" in row or "mutable_default069" in row or "cwd_path069" in row or "type_cycle069" in row or "godot_start069" in row or "android_activity069" in row:raise ValueError("Ta poprawka z lokalnych testów wymaga lokalnej weryfikacji.")
                import example_repair059
                example_repair059.verify(self.chat,row)
                if row.get("undo"):raise ValueError("Cofnięcie dotyczy tylko lokalnego pliku.")
                old=self.w.read(row["path"])
                if digest(old)!=row["old"]:raise ValueError("Plik zmienił się po przeglądzie.")
                return self.repo.describe(self.repo.plan_file(row["path"],row["text"],old))
            if name=="gh_workflows":return {"workflows":self.repo.workflows()}
            if name=="gh_artifacts":return self.repo.artifacts(data["run_id"])
            if name=="gh_plan_dispatch":return self.repo.describe(self.repo.plan_dispatch(data["workflow_id"],data["branch"]))
            if name=="gh_plan_pr":return self.repo.describe(self.repo.plan_pr(data["branch"]))
            if name=="gh_discard":self.chat.discard(data["id"]);self.repo.plans.pop(data["id"],None);return {"discarded":True}
            if name=="gh_execute":
                result=self.repo.execute(data["id"],data.get("confirmation"),recover_chat=bool(self.chat.flow and self.chat.flow.get("plan_id")==data["id"]));return {"result":result,"info":self.repo.info(),"chat":self.chat.after_execute(data["id"],result)}
            if name=="gh_check":
                result=self.repo.run_status(data["run_id"]);result["jobs"]=self.repo.jobs(data["run_id"])
                return {"result":result,"info":self.repo.info()}
            if name=="gh_remember":
                if data.get("confirmation")!="TAK":raise ValueError("Wymagane potwierdzenie.")
                result=self.repo.run_status(data["run_id"])
                if result["status"]!="completed" or result["conclusion"]!="success":raise ValueError("Brak udanego zakończonego CI.")
                self.m.add_verified(data["task"],data["lesson"],{"result":"success","source":"GitHub Actions","repo":self.repo.key,"run_id":str(result["id"]),"head_sha":result.get("head_sha")})
                return {"saved":True}
        if name=="inspect":
            if data.get("kind")=="godot":return self.agent.call("inspect_godot",{})
            path=data["path"];ext=Path(path).suffix.lower()
            tool={".tscn":"inspect_scene",".tres":"inspect_scene",".glb":"inspect_glb",".blend":"inspect_blend",".py":"check_syntax",".json":"check_syntax"}.get(ext)
            if not tool:raise ValueError("Nieobsługiwany format do analizy.")
            return self.agent.call(tool,{"path":path})
        if name=="route_task":
            from workshop_route066 import recommend
            return recommend(self.agent.model,data["task"])
        if name=="material_preset":return self.materials.prepare(material_preset(data["kind"],data["resolution"],data["seed"]))
        if name=="material_plan":
            if isinstance(self.agent.model,PhotoOnlyModel):raise ValueError("Parametry AI wymagają modelu tekstowego. Presety działają bez niego.")
            return self.materials.prepare(material_plan(self.agent.model,data["task"],data["resolution"],data["seed"]))
        if name=="material_render":return self.materials.render(data["job_id"])
        if name=="material_from_photo":return self.materials.from_photo(data["source"],data["resolution"],data["roughness"],data["strength"])
        if name=="material_preview":
            import base64
            return {"data":base64.b64encode(self.materials.preview(data["job_id"],data["name"])).decode()}
        if name=="photo_plan":return self.photos.prepare(data["prompt"],data["steps"],data["seed"])
        if name=="photo_render":
            engine=data.get("engine") or str(Path(__file__).resolve().parent/"sd"/"sd-cli.exe")
            return self.photos.render(data["job_id"],engine,data["model"],
                                      expected_request=data.get("expected_request"))
        if name=="photo_preview":
            import base64
            job=self.photos._job(data["job_id"]);p=verify_png(job/"image.png")
            return {"data":base64.b64encode(p.read_bytes()).decode()}
        if name=="creative_plan":
            if isinstance(self.agent.model,PhotoOnlyModel):raise ValueError("Recepta 3D wymaga uruchomienia modelu tekstowego. Tryb tylko obrazów.")
            error=""
            for _ in range(2):
                try:return self.creative.prepare(model_recipe(self.agent.model,data["task"],error))
                except (ValueError,TypeError) as exc:error=str(exc)
            raise ValueError("Nie przygotowano poprawnej recepty: "+error)
        if name=="chat_silhouette_glb":
            import silhouette_glb060
            return silhouette_glb060.export(self,data)
        if name=="chat_sketch_glb":
            import sketch_glb060
            return sketch_glb060.export(self,data)
        if name=="chat_lod067":
            import lod_job067
            return lod_job067.execute(self,data)
        if name=="chat_scene_render066":
            import scene_render066
            return scene_render066.render(self,data)
        if name=="chat_blender_render":
            import local_blender059
            return local_blender059.render(self, data)
        if name=="creative_render":return self.creative.render(data["job_id"],data["engine"])
        if name=="creative_preview":
            import base64
            job=self.creative._job(data["job_id"]);p=job/"output"/"preview.png"
            if not p.is_file() or p.is_symlink() or p.stat().st_size>3*1024*1024:raise ValueError("Render niedostępny.")
            value=p.read_bytes()
            if value[:8]!=b"\x89PNG\r\n\x1a\n":raise ValueError("Nieprawidłowy render.")
            return {"data":base64.b64encode(value).decode()}
        if name=="sandbox_prepare":
            return self.sandbox.prepare_python(self.w.root)
        if name=="sandbox_godot":
            return self.sandbox.prepare_godot(self.w.root,data["script"],data["engine"])
        if name=="sandbox_read":
            return self.sandbox.read_result(data["job_id"])
        if name=="sandbox_remember":
            if data.get("confirmation")!="TAK":raise ValueError("Wymagane potwierdzenie.")
            report=self.sandbox.read_result(data["job_id"])
            if report["status"]!="success":raise ValueError("Brak udanego wyniku.")
            self.m.add_verified(data["task"],data["lesson"],{"result":"success","source":"Windows Sandbox guest report (user confirmed)","snapshot_sha":report["snapshot_sha"],"job_id":report["job_id"],"kind":report["kind"],"tests_reported":report["tests_reported"]})
            return {"saved":True}
        if name=="close":return {"closed":True}
        raise ValueError("Nieznane działanie.")

def browser_media_result066(result,epoch=None):
    if not isinstance(result,dict):return result
    result=dict(result)
    if "history" in result:
        result.pop("model_archive",None);result.pop("photo_image",None)
        if epoch is not None:result["chat_epoch068"]=epoch
    if isinstance(result.get("chat"),dict):result["chat"]=browser_media_result066(result["chat"],epoch)
    return result

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def safe_host(self):return self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}"
    def output(self,status,body,mime="application/json; charset=utf-8",nonce=None,headers=()):
        data=body if isinstance(body,bytes) else json.dumps(body,ensure_ascii=False).encode("utf-8")
        self.send_response(status);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer");self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy",f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; connect-src 'self'; frame-src 'self'; img-src data: blob:; base-uri 'none'; frame-ancestors 'none'" if nonce else "default-src 'none'")
        for key,value in headers:self.send_header(key,value)
        self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.safe_host() and re.fullmatch(r"/preview/[A-Za-z0-9_-]{32,64}",self.path):
            s=self.server.state;entry=s.local_app_ticket
            if entry and time.monotonic()<=entry[1] and hmac.compare_digest(self.path[9:],entry[0]):
                s.local_app_ticket=None;raw=entry[2]
                self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(raw)))
                self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer")
                self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; sandbox allow-scripts; frame-ancestors 'self'")
                self.end_headers();self.wfile.write(raw);return
        if not self.safe_host() or self.path!="/":return self.output(404,{"error":"Nie znaleziono."})
        s=self.server.state
        self.output(200,PAGE.replace("ZIP_RESTORE_PANEL079",__import__("restore_panel079").HTML).replace("ZIP_RESTORE_JS079",__import__("restore_panel079").JS).replace("PROGRAM_PILOT_PANEL070",__import__("program_pilot_panel070").HTML).replace("PROGRAM_PILOT_JS070",__import__("program_pilot_panel070").JS).replace("NONCE",s.nonce).replace("BOB_CHAT_EPOCH068",str(s.chat.browser_epoch068)).encode(),"text/html; charset=utf-8",s.nonce)
    def do_POST(self):
        s=self.server.state
        if not self.safe_host() or not hmac.compare_digest(self.headers.get("X-Agent-Token",""),s.token):return self.output(403,{"error":"Brak dostępu."})
        origin=self.headers.get("Origin")
        if origin and origin!=f"http://127.0.0.1:{self.server.server_port}": return self.output(403,{"error":"Niedozwolone źródło."})
        if not self.path.startswith("/api/"):return self.output(404,{"error":"Nie znaleziono."})
        if self.path=="/api/docx076_attach_bytes":
            return self.docx076_attachment(s)
        if self.path.startswith("/api/restore079_") and (self.headers.get_all("Origin",[])!=[f"http://127.0.0.1:{self.server.server_port}"] or len(self.headers.get_all("Host",[]))!=1 or len(self.headers.get_all("X-Agent-Token",[]))!=1):
            return self.output(403,{"error":"Niedozwolone źródło."})
        if self.path=="/api/restore079_attach_bytes":
            return self.restore079_attachment(s)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=100_000:raise ValueError("Nieprawidłowa długość danych.")
            body=json.loads(self.rfile.read(n))
            if not isinstance(body,dict):raise ValueError("Nieprawidłowe dane.")
            name=self.path[5:]
            if name=="pilot071_program_handoff_select":
                import program_handoff071
                result=program_handoff071.select(s,body)
                return self.output(200,result["archive"],"application/zip") if "archive" in result else self.output(200,result)
            if name in ("pilot070_program_download","pilot070_program_build"):
                import program_pilot_gui070 as pg
                if name.endswith("_download"):return self.output(200,pg.download(s,body),"application/zip")
                built=pg.build(s,body)
                return self.output(200,built["archive"],"application/zip") if built.get("apk_ready") else self.output(200,built)
            if name=="pilot070_read_stream":
                return self.stream_read_pilot070(s,body)
            if name=="pilot070_public_stream":
                return self.stream_public_pilot070(s,body)
            if name=="chat_stream":
                # Single-threaded server cannot accept a second task during
                # computation. A browser queued from an old turn is rejected
                # before calling any model, parser, or file-writing adapter.
                if "turn_epoch068" in body and (type(body["turn_epoch068"]) is not int or body["turn_epoch068"]!=s.chat.browser_epoch068):
                    return self.output(409,{"error":"Rozmowa zmieniła się w innym oknie. Nie wykonałem wiadomości. Sprawdź historię i wyślij ponownie."})
                s.chat.browser_epoch068+=1
                return self.stream_chat(s,body)
            if name=="chat_send":s.chat.browser_epoch068+=1
            if name=="chat_media" and body.get("preview_only") is True and body.get("binary_large068") is True:
                raw,has_archive,width,height=s.chat.preview_binary068(body.get("id"))
                if max(width,height)>768:
                    try:return self.output(200,raw,"image/png",headers=(("X-Bob-Preview-Width",str(width)),("X-Bob-Preview-Height",str(height)),("X-Bob-Has-Archive","1" if has_archive else "0")))
                    except (BrokenPipeError,ConnectionResetError):return
                import base64
                return self.output(200,{"data":base64.b64encode(raw).decode(),"has_archive":has_archive})
            if name=="chat_app_archive069":
                apk=body.get("apk")
                archive=s.chat.download_app069(body.get("id"),apk)
                try:return self.output(200,archive,"application/vnd.android.package-archive" if apk else "application/zip")
                except (BrokenPipeError,ConnectionResetError):return
            if name=="chat_archive":
                archive=s.chat.download_archive066(body.get("id"))
                try:return self.output(200,archive,"application/zip")
                except (BrokenPipeError,ConnectionResetError):return
            import media_result069
            with media_result069.browser():result=s.action(name,body)
            # Browser obtains persisted media via chat_media, never inline
            # result ZIP/PNG copies. Keep direct State.action callers intact.
            if name=="chat_clear":result={**result,"chat_epoch068":s.chat.browser_epoch068}
            self.output(200,browser_media_result066(result,s.chat.browser_epoch068))
            if name=="close":threading.Thread(target=self.server.shutdown,daemon=True).start()
        except (ValueError,KeyError,OSError,GitHubError) as exc:self.output(400,{"error":str(exc)[:500]})
        except Exception as exc:self.output(500,{"error":"Błąd modelu lub programu: "+str(exc)[:400]})

    def restore079_attachment(self,s):
        """One reviewed same-origin bounded snapshot, no generic upload."""
        import local_restore079 as restore
        self.close_connection=True
        try:
            def single(name):
                values=self.headers.get_all(name,[])
                if len(values)!=1:raise ValueError(restore.HOLD)
                return values[0]
            if self.headers.get_all("Origin",[])!=[f"http://127.0.0.1:{self.server.server_port}"] or len(self.headers.get_all("Host",[]))!=1 or len(self.headers.get_all("X-Agent-Token",[]))!=1:return self.output(403,{"error":"Niedozwolone źródło."})
            if single("Content-Type")!="application/octet-stream" or any(self.headers.get_all(k) for k in ("Transfer-Encoding","Content-Encoding","Expect")):raise ValueError(restore.HOLD)
            length=single("Content-Length")
            if re.fullmatch(r"[1-9][0-9]{0,6}",length) is None or not 22<=int(length)<=restore.CAP:raise ValueError(restore.HOLD)
            n=int(length);grant=single("X-Bob-Restore-Token");sha=single("X-Bob-Restore-SHA256")
            x=restore.session(s);x.attachment_check(grant,n,sha)
            self.connection.settimeout(10)
            raw=self.rfile.read(n)
            return self.output(200,x.attachment_bytes(grant,n,sha,raw))
        except (ValueError,OSError):return self.output(400,{"error":restore.HOLD})
    def docx076_attachment(self,s):
        """One authenticated same-origin binary endpoint; no general cap change."""
        import docx_review076,local_docx076
        self.close_connection=True
        try:
            def single(name):
                values=self.headers.get_all(name,[])
                if len(values)!=1:raise ValueError("Nieprawidłowy nagłówek dokumentu.")
                return values[0]
            if self.headers.get_all("Origin",[])!=[f"http://127.0.0.1:{self.server.server_port}"] or len(self.headers.get_all("Host",[]))!=1 or len(self.headers.get_all("X-Agent-Token",[]))!=1:return self.output(403,{"error":"Niedozwolone źródło."})
            if single("Content-Type")!="application/octet-stream" or any(self.headers.get_all(k) for k in ("Transfer-Encoding","Content-Encoding","Expect")):raise ValueError("Nieprawidłowy format danych.")
            length=single("Content-Length")
            if re.fullmatch(r"[1-9][0-9]{0,6}",length) is None or not 1<=int(length)<=local_docx076.MAX:raise ValueError("Nieprawidłowa długość danych.")
            n=int(length);grant=single("X-Bob-DOCX-Token");sha=single("X-Bob-DOCX-SHA256")
            x=docx_review076.session(s);x.attachment_check(grant,n,sha)
            self.connection.settimeout(10)
            raw=self.rfile.read(n)
            result=x.attachment_bytes(grant,n,sha,raw)
            return self.output(200,result)
        except (ValueError,OSError) as exc:
            return self.output(400,{"error":str(exc)[:300]})
    def stream_read_pilot070(self,s,body):
        self.send_response(200);self.send_header("Content-Type","application/x-ndjson; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Connection","close");self.end_headers()
        disconnected=False
        def emit(event):
            nonlocal disconnected
            if disconnected:return
            try:self.wfile.write((json.dumps(event,ensure_ascii=False)+"\n").encode("utf-8"));self.wfile.flush()
            except (BrokenPipeError,ConnectionResetError):disconnected=True
        try:
            import read_pilot_gui070,research_stop059
            result=read_pilot_gui070.execute(s,body,lambda e:emit({"progress":e}),lambda:disconnected or research_stop059.closed(self.connection))
            emit({"result":browser_media_result066(result,s.chat.browser_epoch068)})
        except Exception as exc:emit({"error":str(exc)[:400]})
        finally:self.close_connection=True

    def stream_public_pilot070(self,s,body):
        self.send_response(200);self.send_header("Content-Type","application/x-ndjson; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Connection","close");self.end_headers()
        disconnected=False
        def emit(event):
            nonlocal disconnected
            if disconnected:return
            try:self.wfile.write((json.dumps(event,ensure_ascii=False)+"\n").encode("utf-8"));self.wfile.flush()
            except (BrokenPipeError,ConnectionResetError):disconnected=True
        try:
            import public_pilot_gui070,research_stop059
            cancelled=lambda:disconnected or research_stop059.closed(self.connection)
            with research_stop059.observe(emit,cancelled):
                result=public_pilot_gui070.execute(s,body,lambda e:emit({"progress":e}),cancelled)
                emit({"result":browser_media_result066(result,s.chat.browser_epoch068)})
        except Exception as exc:emit({"error":str(exc)[:400] or "Nie potwierdziłem publicznego odczytu."})
        finally:self.close_connection=True

    def stream_chat(self,s,body):
        self.send_response(200);self.send_header("Content-Type","application/x-ndjson; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Connection","close");self.end_headers()
        disconnected=False
        def emit(event):
            nonlocal disconnected
            if disconnected:return
            try:self.wfile.write((json.dumps(event,ensure_ascii=False)+"\n").encode("utf-8"));self.wfile.flush()
            except (BrokenPipeError,ConnectionResetError):disconnected=True
        import research_stop059, model_stop059, startup_pressure066, startup_deadline067, media_result069
        def update(event):
            research_stop059.check()
            emit(event)
        try:
            def closed():
                return disconnected or research_stop059.closed(self.connection)
            with research_stop059.observe(emit,closed), model_stop059.observe(emit,closed), media_result069.browser():
                import turn_ceiling071
                result=turn_ceiling071.run(s.chat,body,progress=lambda msg:update({"progress":msg}),preview=lambda page:update({"preview":page}))
            emit({"result":browser_media_result066(result,s.chat.browser_epoch068)})
        except model_stop059.Cancelled as cancelled:
            s.chat.result(str(cancelled),anchor={"kind":"interrupted_generation"})
        except (startup_pressure066.Pressure,startup_deadline067.StartupTimeout) as interrupted_start:
            result=s.chat.result(str(interrupted_start),anchor={"kind":"interrupted_generation"})
            emit({"result":browser_media_result066(result,s.chat.browser_epoch068)})
        except research_stop059.Cancelled as cancelled:
            import research_checkpoint068
            text,anchor=research_checkpoint068.result(getattr(cancelled,"checkpoint",None))
            s.chat.result(text or research_stop059.MESSAGE,anchor=anchor)
        except Exception as exc:emit({"error":str(exc)[:400]})
        finally:self.close_connection=True

class PhotoOnlyModel:
    text_available=False
    def complete(self,*args,**kwargs):raise ValueError("Tryb tylko obrazów. Uruchom aplikację z modelem tekstowym, aby programować i tworzyć recepty 3D.")
def serve(state,no_browser=False):
    from idle_release065 import IdleHTTPServer
    with IdleHTTPServer(("127.0.0.1",0),Handler) as server:
        server.state=state;url=f"http://127.0.0.1:{server.server_port}/#{state.token}"
        print("Otwórz ten prywatny lokalny adres:",url,flush=True)
        if not no_browser:webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
        finally:state.m.db.close()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--project",required=True);parser.add_argument("--port",type=int,required=True)
    parser.add_argument("--memory",default=str(Path.home()/".local-agent-memory.sqlite"));parser.add_argument("--github",action="store_true")
    parser.add_argument("--no-browser",action="store_true");parser.add_argument("--photo-only",action="store_true")
    args=parser.parse_args()
    state=State(Workspace(args.project),Memory(args.memory),PhotoOnlyModel() if args.photo_only else LocalModel(args.port),args.github)
    if args.photo_only:
        from geometry_gui070 import configure_packaged_windows_geometry
        configure_packaged_windows_geometry(state,photo_only=True)
    return serve(state,args.no_browser)
if __name__=="__main__":main()
