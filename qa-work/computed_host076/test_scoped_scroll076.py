"""Fresh synthetic viewport policy tests only; actual previous failed form XML absent."""
import xml.etree.ElementTree as ET
from scoped_scroll076 import select,gesture,Hold,PKG,TITLE
def node(p,cl,b,**k):
 d={'package':PKG,'class':cl,'bounds':b,'enabled':'true',**k};return ET.SubElement(p,'node',d)
def root():
 r=ET.Element('hierarchy');node(r,'android.widget.TextView','[40,50][900,150]',text=TITLE,**{'resource-id':'android:id/alertTitle'});return r
def sc(r,b='[20,170][1050,1600]',**k):return node(r,'android.widget.ScrollView',b,scrollable='true',**k)
def fld(r,b='[45,300][900,390]'):return node(r,'android.widget.EditText',b,**{'content-desc':'Nazwa pola wpisu 1'})
def held(f):
 try:f();raise AssertionError('unsafe viewport accepted')
 except Hold:pass
r=root();outer=sc(r);inner=sc(outer,'[40,200][1000,1500]');fld(inner);assert select(r,PKG,PKG)==(40,200,1000,1500);assert gesture(select(r,PKG,PKG),1)==(520,1175,520,525);assert gesture(select(r,PKG,PKG),-1)==(520,525,520,1175)
r=root();a=sc(r);fld(a);b=sc(r,'[20,180][1000,1610]');fld(b);held(lambda:select(r,PKG,PKG))
r=root();a=sc(r);fld(a);held(lambda:select(r,PKG,'com.android.launcher'))
r=root();a=sc(r);fld(a,'[0,0][0,0]');held(lambda:select(r,PKG,PKG))
r=root();a=sc(r);fld(a,'[0,0][100,100]');held(lambda:select(r,PKG,PKG))
r=root();a=sc(r);node(a,'android.widget.EditText','[45,300][900,390]',package='foreign',**{'content-desc':'Nazwa pola wpisu 1'});held(lambda:select(r,PKG,PKG))
r=root();a=sc(r);fld(a);node(r,'android.widget.TextView','[40,50][900,150]',text=TITLE,**{'resource-id':'android:id/alertTitle'});held(lambda:select(r,PKG,PKG))
r=ET.Element('hierarchy');a=sc(r);assert select(r,PKG,PKG)==(20,170,1050,1600);sc(r);held(lambda:select(r,PKG,PKG))
r=root();a=sc(r,'[20,170][60,200]');fld(a,'[25,175][55,195]');held(lambda:select(r,PKG,PKG))
print('PASS nested actual-form-shaped viewport, bidirectional gestures, unique non-form; eight ambiguity/owner/hidden/location/foreign/title/small holds. Synthetic not native.')
