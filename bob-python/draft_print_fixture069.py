from draft_print069 import render,digest
BODY='Dzien dobry & <script>test</script>.'
TITLE='Ogłoszenie  & test'
TITLE_ASCII='Ogloszenie  & test'
TAIL='Koniec: tak.'
FULL=BODY+'\n\n'+TAIL;REVISED=FULL.replace('Dzien dobry','Witaj')
PRE=[('Tekst do redakcji: '+BODY,BODY),('Dodaj na końcu tekstu "'+TAIL+'"',FULL)]
PRINT='Przygotuj ten tekst do druku z tytułem "'+TITLE+'"'
PRINT2='Zrób z tego dokument do wydruku'
CHANGE='W tym tekście zamień "Dzien dobry" na "Witaj"'
MIXED='Przygotuj ten tekst do druku i wyślij'
def check(raw,body,title):
 expected=render(body,title).encode("utf-8")
 assert raw==expected
 assert b"<script>" not in raw and b"&lt;script&gt;test&lt;/script&gt;" in raw and b"default-src 'none'" in raw
 assert b"@page{size:A4;margin:18mm}" in raw
 return digest(raw.decode("utf-8"))
