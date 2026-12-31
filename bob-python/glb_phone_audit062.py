"""One local, read-only multi-tool inspection; no runtime FPS or GPU allocation claims."""
import os,re,struct
from program_adapters import safe_path
from project_audit052 import safe_label
import glb_scene060 as scene,glb_texture058 as tex,glb_indices059 as ind,glb_uv061 as uv
BAD="Nie potwierdziłem modelu GLB do audytu. Wybierz folder z tym plikiem."
PAT=re.compile(r"(?iu)(?:przeanalizuj|sprawdź|sprawdz|oceń|ocen)\s+(?:model\s+)?([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:pod\s+kątem\s+wydajności\s+na\s+telefonie|pod\s+katem\s+wydajnosci\s+na\s+telefonie|na\s+telefon|na\s+telefonie)(?:\s+z\s+budżetem\s+([1-9][0-9]{0,3})\s+MiB\s+i\s+([1-9][0-9]{0,6})\s+trójkątów|\s+z\s+budzetem\s+([1-9][0-9]{0,3})\s+MiB\s+i\s+([1-9][0-9]{0,6})\s+trojkatow)?[?!]?")
def request(text):
 m=PAT.fullmatch(text.strip())
 if not m:return None
 return m[1],int(m[2] or m[4] or 0),int(m[3] or m[5] or 0)
def report(path,size,s,t,i,u,mem,tri):
 if not any((s,t,i,u)):raise ValueError(BAD)
 out=[f"Audyt modelu na telefon: {safe_label(path)} ({size} B)."]
 if s:
  out.append(f"Geometria sceny: {s['triangles'] if s['triangles'] is not None else 'niepotwierdzone'} trójkątów w instancjach, {s['instances']} instancji, {s['positions']} używanych pozycji.")
 else:out.append("Geometria sceny: niepotwierdzona (np. skinning, morph, rozszerzenie lub limit).")
 if t:
  out.append(f"Tekstury: {t['checked']} unikalnych osadzonych nagłówków, {t['skipped']} pominiętych; RGBA8 {t['total']} B, z mipmapami {t['mips']} B (szacunek sprawdzonej części).")
 else:out.append("Tekstury: niepotwierdzony budżet nagłówków PNG/JPEG.")
 if i:out.append(f"Indeksy: {i['checked']} prymitywów poprawnych zakresowo, {i['invalid']} błędnych, {i['held']} niepotwierdzonych (m.in. nieindeksowane).")
 else:out.append("Indeksy: niepotwierdzone.")
 if u:out.append(f"UV0: {u['vertices']} par, {u['bad']} NaN/Inf, {u['flat']}/{u['triangles']} trójkątów z zerowym polem UV, {u['unknown']} nieocenionych trójkątów, {u['held']} niepotwierdzonych prymitywów.")
 else:out.append("UV0: niepotwierdzone.")
 if mem:
  lim=mem*1048576
  mtext="niepotwierdzony" if not t or t['skipped'] else ("przekroczony" if t['mips']>lim else "w zakresie")
  qtext="niepotwierdzony" if not s or s["triangles"] is None else ("przekroczony" if s["triangles"]>tri else "w zakresie")
  out.append(f"Budżet użytkownika: tekstury {mem} MiB z mipmapami — {mtext}; trójkąty w instancjach {tri} — {qtext}.")
 else:out.append("Nie podano docelowego budżetu; nie orzekam, czy model jest wystarczająco lekki.")
 out.append("Zalecenia:")
 if i and i["invalid"]:out.append("• Najpierw popraw błędne indeksy siatki, zanim będziesz ją upraszczać.")
 if u and u["bad"]:out.append("• Popraw nieliczbowe współrzędne UV0; mogą zaburzać mapowanie.")
 if u and u["flat"]:out.append("• Skontroluj trójkąty z zerowym polem UV; nie zawsze oznaczają widoczny błąd.")
 if mem and t and not t["skipped"] and t["mips"]>mem*1048576:out.append("• Zmniejsz rozdzielczość największych tekstur lub rozważ odpowiednią kompresję GPU, potem porównaj jakość.")
 if tri and s and s["triangles"] is not None and s["triangles"]>tri:out.append("• Przygotuj LOD lub uprość siatkę z kontrolą sylwetki i materiałów.")
 if not s or s["triangles"] is None or not t or t["skipped"] or not i or i["held"] or not u or u["held"]:out.append("• Niepełny zakres: sprawdź pominięte dane w edytorze; nie traktuj wyniku jako pełnego potwierdzenia.")
 out.append("• Ostatecznie zmierz FPS i pamięć GPU w docelowej scenie na telefonie.")
 out.append("To statyczny audyt lokalnych bajtów, nie test telefonu, renderowania ani pamięci GPU. Nie zmieniam pliku.")
 return "\n".join(out)
def run(w,path,mem,tri):
 p=safe_path(w.root,path,{".glb"})
 with p.open("rb") as f:
  before=os.fstat(f.fileno());size=before.st_size
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError(BAD)
   return data
  out=[]
  for tool in (scene,tex,ind,uv):
   d={}
   try:tool.inspect(read,size,metrics=d)
   except (ValueError,TypeError,KeyError,IndexError,UnicodeError,OverflowError,struct.error,OSError,AttributeError):d={}
   out.append(d)
  after=os.fstat(f.fileno());end=p.stat()
  def identity(st):return st.st_size,st.st_mtime_ns,st.st_ino,st.st_dev
  if identity(before)!=identity(after) or identity(after)!=identity(end):raise ValueError(BAD)
  return report(path,size,*out,mem,tri)
