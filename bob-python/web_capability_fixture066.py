import public_web
READ="Przeczytaj stronę https://example.com/bobqa"
FAILED="Przeczytaj stronę https://example.com/fail"
URL="https://example.com/bobqa"
FAIL_URL="https://example.com/fail"
QUESTIONS=[
 "możesz przeszukiwać internet",
 "jesteś w błędzie",
 "Czy samodzielnie możesz szukać w internecie?",
 "Masz własną przeglądarkę?",
 "Czy nie możesz otwierać publicznych stron?",
 "Nie masz racji",
 "Przeszukaj internet",
]
def read(url):
 if url==FAIL_URL:raise ValueError("synthetic blocked")
 assert url==URL,url
 return public_web.extract(b"<title>QA</title><p>To jest fikcyjny test odczytu strony. Tylko dane syntetyczne.</p>",url)
