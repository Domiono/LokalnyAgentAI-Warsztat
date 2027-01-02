"""Synthetic owner/modal policy checks; actual prior captured trees replay separately."""
import xml.etree.ElementTree as ET
from scoped_scroll076 import select,selection,gesture,Hold,PKG,TITLE
def node(p,cl,b,**k):
 d={'package':PKG,'class':cl,'bounds':b,'enabled':'true',**k};return ET.SubElement(p,'node',d)
def root(hidden=False):
 r=ET.Element('hierarchy');p=node(r,'android.widget.LinearLayout','[20,0][1050,1820]',**{'resource-id':'android:id/parentPanel'});t=node(p,'android.widget.LinearLayout','[0,0][0,0]' if hidden else '[40,50][900,150]',**{'resource-id':'android:id/topPanel'})
 title=node(t,'android.widget.TextView','[0,0][0,0]' if hidden else '[40,50][900,150]',text=TITLE,**{'resource-id':'android:id/alertTitle'})
 c=node(p,'android.widget.FrameLayout','[20,160][1050,1600]',**{'resource-id':'android:id/customPanel'})
 a=node(p,'android.widget.ScrollView','[20,1600][1050,1820]',scrollable='false',**{'resource-id':'android:id/buttonPanel'})
 node(a,'android.widget.Button','[490,1610][690,1810]',text='ANULUJ',**{'resource-id':'android:id/button2'})
 node(a,'android.widget.Button','[690,1610][980,1810]',text='POKAŻ PLAN',**{'resource-id':'android:id/button1'})
 return r,c,title
def sc(r,b='[20,170][1050,1600]',**k):return node(r,'android.widget.ScrollView',b,scrollable='true',**k)
def fld(r,b='[45,300][900,390]'):return node(r,'android.widget.EditText',b,**{'content-desc':'Nazwa pola wpisu 1'})
def held(f):
 try:f();raise AssertionError('unsafe viewport accepted')
 except Hold:pass
for hide in (False,True):
 r,c,_=root(hide);outer=sc(c);inner=sc(outer,'[40,200][1000,1500]');fld(inner);assert selection(r,PKG,PKG)==('form',(40,200,1000,1500));assert gesture(select(r,PKG,PKG),1)==(520,1175,520,525);assert gesture(select(r,PKG,PKG),-1)==(520,525,520,1175)
r,c,_=root();a=sc(c);fld(a);b=sc(c,'[20,180][1000,1590]');fld(b);held(lambda:select(r,PKG,PKG))
r,c,_=root();a=sc(c);fld(a);held(lambda:select(r,PKG,'com.android.launcher'))
r,c,_=root();a=sc(c);fld(a,'[0,0][0,0]');held(lambda:select(r,PKG,PKG))
r,c,_=root();a=sc(c);fld(a,'[0,0][100,100]');held(lambda:select(r,PKG,PKG))
r,c,_=root();a=sc(c);node(a,'android.widget.EditText','[45,300][900,390]',package='foreign',**{'content-desc':'Nazwa pola wpisu 1'});held(lambda:select(r,PKG,PKG))
r,c,_=root();a=sc(c);fld(a);node(r,'android.widget.TextView','[40,50][900,150]',text=TITLE,**{'resource-id':'android:id/alertTitle'});held(lambda:select(r,PKG,PKG))
r=ET.Element('hierarchy');a=sc(r);assert selection(r,PKG,PKG)==('nonform',(20,170,1050,1600));sc(r);held(lambda:select(r,PKG,PKG))
r,c,_=root();a=sc(c,'[20,170][60,200]');fld(a,'[25,175][55,195]');held(lambda:select(r,PKG,PKG))
# New actual failure geometry: hidden title must remain in exact same dialog.
r,c,title=root(True);a=sc(c);fld(a);title.set('package','foreign');held(lambda:select(r,PKG,PKG))
r,c,title=root(True);a=sc(c);fld(a);top=next(n for n in r.iter('node') if n.get('resource-id')=='android:id/topPanel');top.remove(title);r.append(title);held(lambda:select(r,PKG,PKG))
r,c,title=root(True);a=sc(c);fld(a);next(n for n in r.iter('node') if n.get('resource-id')=='android:id/button1').set('text','Inna akcja');held(lambda:select(r,PKG,PKG))
r,c,title=root(True);a=sc(c);fld(a);next(n for n in r.iter('node') if n.get('resource-id')=='android:id/topPanel').remove(title);held(lambda:select(r,PKG,PKG))
r,c,title=root(True);a=sc(c);fld(a);a.set('scrollable','false');held(lambda:select(r,PKG,PKG))
print('PASS visible and hidden title in exact own modal, nested/bidirectional/nonform; 13 prior/new ambiguity, wrong owner, controls, bounds, alien title/action/missing identity holds')
