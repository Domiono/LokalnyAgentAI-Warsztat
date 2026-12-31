"""Generate an original hollow rotational vessel with an open mouth and connected rim."""
import base64,re,struct
from natural_chat import fold
import glb_lathe063 as lathe
BAD="Nie utworzyłem naczynia. Podaj profil wysokość/promień w cm od zera i grubość ścianki 0,5–20 cm, mniejszą od promieni oraz wysokości."
LEAD="utworz naczynie obrotowe:"
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 m=re.fullmatch(r"(.{5,300} cm) scianka ([0-9]{1,2}(?:[.,][0-9]{1,2})?) cm",t[len(LEAD):].strip())
 if not m:return ()
 return lathe.request(lathe.LEAD+" "+m[1]),float(m[2].replace(",","."))/100
def build(cmd):
 if not cmd:raise ValueError(BAD)
 return lathe.build(*cmd)
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);x,h,z=r["dimensions_m"]
  answer=f"Utworzyłem otwarte naczynie z profilu: {r['triangles']} trójkątów, średnica {x*100:.1f} cm, wysokość {h*100:.1f} cm. Ścianka promieniowa i dno {r['radial_wall_m']*100:.1f} cm. Rzeczywisty GLB z wnętrzem, normalnymi i UV. Pobierz ZIP z modelem i pomiarami."
  return chat.result(answer,anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
