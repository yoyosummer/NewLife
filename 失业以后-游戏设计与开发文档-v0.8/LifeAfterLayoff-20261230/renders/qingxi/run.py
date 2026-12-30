from pathlib import Path
import sys
qx=Path('renders/qingxi')
src=(qx/'scene.py').read_text(encoding='utf8')
exec(src[:src.index('exec((out/')].replace('range(68)','range(49)'))
for path,fs in [('renders/nc.py','floor hero npc carton bench lamps table books monitor'),('renders/c23scene.py','awning'),('renders/qingxi/yard.py','bed cabbage tomato harvest chick'),('renders/qingxi/river.py','duck lily')]:
 text=Path(path).read_text(encoding='utf8')
 for f in ast.parse(text).body:
  if isinstance(f,ast.FunctionDef) and f.name in fs.split():exec(ast.get_source_segment(text,f))
scaleCam=14.8;az=24;el=54;target=(0,0,1.02);power=5.73;solar=(1,.8,.535);fill=.93;direction=(.88,.5,-1.19)
def here(x=0,y=-.55,a=2.84):hero(x,y,a)
def ground(c='82944a'):
 box(0,0,-.169,60,60,.32,'~'+c)
def strip(x,y,w,h,c='ba9a6e'):box(x,y,-.054,w,h,.111,'~'+c)
def edge(X,Y,w,h,n=75,s=1):
 for i in range(n):
  x=X+U(-w,w)*.5;y=Y+U(-h,h)*.5
  tuft(x,y,-.018,U(.39,1.35)*s)
  if i%10==0:flowers(x,y,0,.186,4)
def pebbles(X,Y,w,h,n):
 for j in range(n):
  x=X+U(-w,w)*.5;y=Y+U(-h,h)*.5;s=U(.016,.077)
  ball(x,y,.011,s,s*.56,.009,pick(['c9b98e','90825c','ae863c','c7aa68','978e72']),True).rotation_euler.z=U(0,T)
def fence(x,y,n,step=.92,a=0):
 def P(i,h):return (x+i*step*cos(a),y+i*step*sin(a),h)
 for i in range(n+1):
  box(*P(i,.424),.113,.111,U(.78,.99),rail,a,.034)
  if i:
   for h in [.315,.683]:box(*P(i-.5,h),step,.069,.108,pine,a,.017)
  for k in range(4):tuft(*P(i+U(-.26,.26),0),U(.67,1.6))
def crate(x,y,z=0,c=None,s=1):
 for k in [-1,1]:
  for i in range(3):
   box(x,y+k*.321*s,z+(.069+i*.134)*s,1*s,.051*s,.108*s,rail,be=.015)
   box(x+k*.479*s,y,z+(.069+i*.134)*s,.055*s,.65*s,.108*s,'~c98f51',be=.017)
  for t in [-1,1]:box(x+k*.429*s,y+t*.261*s,z+.224*s,.067*s,.062*s,.446*s,pine)
 box(x,y,z+.03*s,.96*s,.61*s,.054*s,rail)
 if c:
  for j in range(4):
   for i in range(6):
    X=x+(i-2.5)*.142*s;Y=y+(j-1.5)*.139*s;H=z+U(.347,.439)*s
    ball(X,Y,H,.082*s,.078*s,.078*s,pick(c.split()))
    if (i+j)%3==1:leaf(X,Y,H+.073*s,U(0,T),.026,.092,.02,'609332')
def basket(x,y,z=0,s=1):
 cyl(x,y,z+.181*s,.33*s,.35*s,'ae6d36',pot)
 for j in range(9):circ(x,y,z+(.043+j*.04)*s,(.239+j*.011)*s,.017*s,'ebbe73' if j%2 else 'ce8943')
 cyl(x,y,z+.363*s,.304*s,.01,'775235')
 curve([(x+.326*s*cos(i*pi/16),y,z+.34*s+.348*s*sin(i*pi/16)) for i in range(17)],.018*s,rail)
def board(x,y,t,w=1.32):
 for k in [-1,1]:box(x+k*w*.317,y,.62,.079,.092,1.21,pine)
 box(x,y,1.03,w,.098,.416,pine,be=.031)
 sign(x,y-.056,1.032,w-.04,.391,t,'794831','fff0b9',border=1)
def clouds(x,y,n):
 for i in range(n):tree(x+i*3.42,y+U(-.9,.7),U(2.7,4.31))
def pond():
 t=(qx/'river.py').read_text(encoding='utf8')
 exec(t[t.index('water=mat'):t.index('# 老石桥')],globals())
def sparkle(x,y,w,h,n):
 for i in range(n):
  X=x+U(-w/2,w/2);Y=y+U(-h/2,h/2);s=U(.025,.137)
  patch([(X-s,Y-s*.38,.013),(X,Y+.018,.013),(X+s,Y+s*.38,.013),(X,Y-.009,.013)],pick(['88c6ba','55958e','78b7a7','+ffda87','8bd6c4']))
def crops(x,y,w,h,count):
 for i in range(count):
  X=x+U(-w/2,w/2);Y=y+U(-h/2,h/2);H=U(.57,.96)
  for j in range(8):
   a=j*2.4+H
   leaf(X,Y,0,a,.025,U(.09,.32),H*U(.49,1.14),pick(['dfb33b','b9b63e','f4c43d','979236','c8ac33','de9829']))
  for j in range(2):
   u=U(-.15,.14);v=U(-.11,.1)
   patch([(X,Y,.03),(X+u-.012,Y+v,H),(X+u+.015,Y+v,H)],'999037')
   for k in range(6):
    leaf(X+u+.035*k,Y+v,H+.029*k-.0062*k*k,j*.91+1.21*k,.023,.062,-.05,pick(['f5ab2d','ffce40','ffdd6a','f4b133']))
def banner(x,y,z,txt):
 box(x,y,z,1.02,.086,.35,rail)
 sign(x,y-.052,z,.987,.328,txt,'973529',milk,border=1)
exec((qx/(style+'.py')).read_text(encoding='utf8'))
flush()
exec(src[src.index('code=base['):].replace("exec(code)",""))
code=code.replace('15 if toy','9 if toy').replace('2560','2240').replace('960 if test','800 if test')
exec(code)
