import public_web,public_feed058
FEED="https://example.com/feed.xml"
Q="Przeczytaj RSS "+FEED
FOLLOW="Sprawdź wiadomości o nowej wystawie z tego kanału"
FOLLOW_ASCII="Sprawdz wiadomosci o nowej wystawie z tego kanalu"
EXPECTED="Nagłówki służyły tylko do wyboru stron."
URLS=["https://example.com/other","https://example.com/exhibit","https://example.com/empty","https://example.com/later"]
SELECTED=[URLS[1],URLS[3]]
READS=[URLS[1],URLS[2],URLS[3]]
BODY=["Ogólna wiadomość testowa o niepowiązanym temacie, bez potrzebnej treści.","O nowej wystawie napisano w fikcyjnym przykładzie testowym pierwszego artykułu.","Nagłówek nie ma potwierdzenia w tej przykładowej niepowiązanej treści.","O nowej wystawie podano inne informacje w drugim fikcyjnym przykładzie testowym."]
# Feed titles rank three topical candidates; cross-origin and enclosure excluded.
ITEMS=[("Inne wiadomości",URLS[0]),("Informacje o nowej wystawie",URLS[1]),("Nowej wystawie poświęcony nagłówek",URLS[2]),("Więcej o nowej wystawie",URLS[3]),("O nowej wystawie poza kanałem","https://example.org/cross")]
XML=("<rss version='2.0'><channel><title>Synthetic QA Feed</title>"+"".join("<item><title>"+title+"</title><link>"+url+"</link></item>" for title,url in ITEMS)+"</channel></rss>").encode()
def fetch(u):
 assert u==FEED
 return public_feed058.parse(XML,u)
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
