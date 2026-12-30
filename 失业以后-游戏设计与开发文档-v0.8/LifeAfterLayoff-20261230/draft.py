from PIL import Image,ImageDraw,ImageFont
import numpy as np,math,random,itertools
from math import *
from random import uniform as U,choice as pick
from pathlib import Path
random.seed(74)
toy=True;pix=real=ink=False
out=Path('renders');out.mkdir(exist_ok=True)
im=Image.new('RGB',(960,540),'#666675')
d=ImageDraw.Draw(im);L=[]
T=np.array([[.866,.5,0],[.28,-.484,-.829],[.414,-.718,.559]])
def proj(p):
 x,y,z=T@np.array(p)
 return (480+x*52.75,336.5+y*52.75,z)
def Vector(p):return np.array(p).view(Vec)
class Vec(np.ndarray):
 x=property(lambda s:s[0]);y=property(lambda s:s[1])
 def to_track_quat(self,*a):return self
 def to_euler(self):return self
class O:
 rotation_euler=type('rot',(),{})()
def col(c,m=1):return tuple(min(255,int(int(c[-6:][i:i+2],16)*m)) for i in [0,2,4])
def ball(x,y,z,w,h,b,c,*a):
 X,Y,Z=proj((x,y,z));l=52*max(w,h);u=52*(.7*b+.3*h)
 L.append((Z+l/110,d.ellipse,[(X-l,Y-u,X+l,Y+u),col(c)]));return O()
def box(x,y,z,w,h,b,c,a=0,be=0,rx=0):
 v=[proj((x+i*w*cos(a)-j*h*sin(a),y+i*w*sin(a)+j*h*cos(a),z+k*b+j*h*sin(rx))) for i,j,k in itertools.product([-.5,.5],repeat=3)]
 for I,m in [([4,6,7,5],.72),([0,4,5,1],.91),([1,5,7,3],1.09)]:
  depth=sum(v[t][2] for t in I)/4
  if z<.04:depth-=10 if y==0 else 6
  if b>9:depth-=5
  L.append((depth,d.polygon,[[v[t][:2] for t in I],col(c,m)]))
def rod(p,q,r,c,*a):
 X,Y,Z=proj(p);u,v,w=proj(q);L.append(((Z+w)/2+r,d.line,[(X,Y,u,v),col(c),max(1,int(104*r))]))
def cyl(x,y,z,r,h,c,*a):rod((x,y,z-h/2),(x,y,z+h/2),r,c)
pot=cone=None
def line(p,r,c):
 for a,b in zip(p,p[1:]):rod(a,b,r,c)
def wire(p,q,*a):rod(p,q,.02,'23232d')
def sign(x,y,z,w,h,txt,bg,fg='fff1cc',font='msyhbd.ttc',side=False,border=0):
 X,Y,Z=proj((x,y,z))
 for i,t in enumerate(txt):
  X,Y,Z=proj((x+w*((i+.5)/len(txt)-.5),y,z))
  L.append((Z+.34,d.text,[(X-13,Y-12),t,col(fg),ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',max(7,int(35*h)))]))
src=open('street.py',encoding='utf8').read()
exec(src[src.index("black='"):src.index('def sign')]+src[src.index('# 铺路'):src.index('# 摄像机')])
for _,f,args in sorted(L,key=lambda t:t[0]):f(*args)
im.save(out/'draft.png')

