"""Bounded project-wide GDScript global-name conflict audit, never executes code."""
import os,re
from program_adapters import safe_path,clean_part
from natural_chat import fold
NAME=r"[A-Za-z_][A-Za-z0-9_]*"
DECL=re.compile(r"^class_name\s+("+NAME+r")\s*(?:#.*)?$")
AUTO=re.compile(r'^('+NAME+r')\s*=\s*"\*res://[^"\\\r\n]+"\s*(?:;.*)?$')
AUTO_OFF=re.compile(r'^('+NAME+r')\s*=\s*"res://[^"\\\r\n]+"\s*(?:;.*)?$')
def requested(text):
 t=" ".join(fold(text).split()).rstrip(" .?!")
 return t in ("sprawdz konflikty globalnych klas godot","znajdz konflikty globalnych klas godot","sprawdz powtorzone class_name w projekcie","sprawdz duplikaty klas godot","znajdz duplikaty klas godot","sprawdz konflikty klas w projekcie godot")
def config_names(config):
 if len(config.splitlines())>5000:raise ValueError("config")
 active=False;names=set();held=0
 for line in config.splitlines():
    l=line.strip()
    if l.startswith("["):active=l=="[autoload]";continue
    if not active or not l or l.startswith(";"):continue
    m=AUTO.fullmatch(l)
    if m:
     if m[1] in names:held+=1
     names.add(m[1])
    elif not AUTO_OFF.fullmatch(l):held+=1
 return names,held
def declaration(code):
 if len(code.splitlines())>5000 or '"""' in code or "'''" in code:raise ValueError("multiline/limit")
 rows=[]
 for l in code.splitlines():
    if l.startswith("class_name "):
        m=DECL.fullmatch(l)
        if not m:raise ValueError("unsupported")
        rows.append(m[1])
 if len(rows)>1:raise ValueError("ambiguous")
 return rows[0] if rows else None
def report(config,paths,read,limited):
 names,held=config_names(config);registry={};scanned=skipped=total=0
 for p in sorted(set(paths))[:100]:
  try:
   raw=read(p)
   if len(raw)>80000:raise ValueError("limit")
   if total+len(raw)>4*1024*1024:limited=True;break
   total+=len(raw);n=declaration(raw.decode("utf-8-sig"));scanned+=1
   if n:registry.setdefault(n,[]).append(p)
  except (OSError,ValueError,UnicodeError):skipped+=1
 dups=[(n,ps) for n,ps in sorted(registry.items()) if len(ps)>1]
 overlaps=[(n,registry[n]) for n in sorted(names&registry.keys())]
 out=f"Globalne nazwy Godot: sprawdzone skrypty {scanned}; deklaracje class_name {sum(map(len,registry.values()))}; włączone autoload {len(names)}. Powtórzone nazwy klas: {len(dups)}; zbieżne z autoload: {len(overlaps)}; pominięte skrypty: {skipped}, niepotwierdzone wpisy autoload: {held}."
 for n,ps in dups[:10]:out+="\n• klasa "+n+": "+", ".join(p[:160] for p in ps[:6])+(" (+ kolejne)" if len(ps)>6 else "")
 for n,ps in overlaps[:10]:out+="\n• klasa "+n+" i autoload o tej samej nazwie: "+", ".join(p[:160] for p in ps[:6])
 if limited or skipped or held or len(dups)>10 or len(overlaps)>10:out+="\nZakres niepełny."
 return out+"\nTo kandydaci na konflikty jawnych globalnych nazw, nie wynik kompilacji Godot. Bez uruchamiania i zmian plików."
def run(w):
 with safe_path(w.root,"project.godot",{".godot"}).open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError("config")
 config=raw.decode("utf-8-sig");stack=[(w.root,0)];paths=[];entries=dirs=0;limited=False
 while stack:
  folder,depth=stack.pop();dirs+=1
  if dirs>250 or depth>4 or len(paths)>=100 or entries>=2000:limited=True;continue
  try:
   with os.scandir(folder) as it:
    for e in it:
     entries+=1
     if entries>2000 or len(paths)>=100:limited=True;break
     if not clean_part(e.name) or e.is_symlink():continue
     if e.is_dir(follow_symlinks=False):stack.append((e.path,depth+1))
     elif e.is_file(follow_symlinks=False) and e.name.lower().endswith(".gd"):
      paths.append(os.path.relpath(e.path,w.root).replace(os.sep,"/"))
  except OSError:limited=True
 def read(p):
  with safe_path(w.root,p,{".gd"}).open("rb") as f:return f.read(80001)
 return report(config,paths,read,limited)
