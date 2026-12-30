"""Wholly fictional public document used in test-only network adapters."""
URL="https://example.org/stara-oferta"
FINAL="https://example.org/nowa-oferta"
FAIL="https://example.org/niedostepna"
Q="Ile kosztuje doba wynajmu szlifierki FG-250, jaka jest kaucja i ile kosztuje zuzycie tarczy do betonu"
REQUEST="Sprawdz na stronie example.org, "+Q
OFFLINE="Sprawdz na stronie example.org: cennik niedostepny"
ROWS=["Doba wynajmu szlifierki FG-250 kosztuje 150 zł.","Kaucja za szlifierkę FG-250 wynosi 800 zł.","Zużycie tarczy do betonu: 50 zł za każde rozpoczęte 0,5 mm.","Odkurzacz przemysłowy kosztuje dodatkowo 40 zł za dobę."]
OLD="Kaucja 500 zł, zużycie tarczy 40 zł za 0,5 mm."
HTML="<html><main>"+"".join("<p>"+x+"</p>" for x in ROWS)+"</main></html>"

COMPOST_URL="https://example.org/poradnik-kompost"
COMPOST_TEXT="Kompostowanie liści wymaga wilgotności, powietrza i czasu."
COMPOST_HTML="<p>"+COMPOST_TEXT+"</p>"
COMPOST_REQ="Czy mozesz przeszukac internet na temat kompostowania lisci?"
