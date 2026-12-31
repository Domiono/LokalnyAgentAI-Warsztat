def make(root,pkg,name,old_sub,new_sub,callers):
 old=pkg+"."+old_sub+"."+name;new=pkg+"."+new_sub+"."+name
 paths={root+new.replace(".","/")+".java":("package "+new.rsplit(".",1)[0]+";\npublic class "+name+" { public int value(){ return 7; } }\n").encode()}
 edits={}
 for caller in callers:
  fq=pkg+".view."+caller;path=root+fq.replace(".","/")+".java"
  body=("package "+pkg+".view;\nimport "+old+";\npublic class "+caller+" { public int read(){ return new "+name+"().value(); } }\n").encode()
  paths[path]=body;edits[path]=body.replace(old.encode(),new.encode())
 return paths,edits,root+new.replace(".","/")+".java"
FILES,EXPECTED,TARGET=make("src/","pl.checkout","Rate","old","pricing",["Bill","Basket"])
ALT,ALT_EXPECTED,ALT_TARGET=make("src/main/java/","org.rent","Duration","legacy","core",["Booking","Receipt","Schedule"])
GOAL="Po przeniesieniu klas Java nie kompiluje się, popraw to"
READ="Po zmianie pakietu Java nie widzi klas, tylko sprawdź"
