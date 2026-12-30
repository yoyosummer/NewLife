import bpy as b, math, sys, os, random, time
from mathutils import Vector
from math import sin,cos,pi,radians as rad
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
from random import uniform as U, choice as pick
random.seed(74)
style=sys.argv[1]
toy=style=='toy'
ink=style=='ink'
pix=style=='pixel'
real=True
test='test' in sys.argv
root=Path.cwd()
out=root/'renders'
out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
def rgb(c):
 return [((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4]]+[1.]
M={}
def mat(c):
 if c in M:return M[c]
 m=M[c]=b.data.materials.new(c)
 m.use_nodes=True
 n=m.node_tree.nodes; l=m.node_tree.links.new
 bs=n.get('Principled BSDF');base=c.lstrip('+~')
 bs.inputs['Base Color'].default_value=rgb(base)
 bs.inputs['Roughness'].default_value=.38 if toy else .78
 bs.inputs['Specular IOR Level'].default_value=.125
 if '+' in c:
  bs.inputs['Emission Color'].default_value=rgb(base)
  bs.inputs['Emission Strength'].default_value=2.2
 if real and '~' in c:
  tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise')
  noise.inputs['Scale'].default_value=2.2;noise.inputs['Detail'].default_value=7
  l(tc.outputs['Object'],noise.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp
  for i,t in enumerate([.63,1.11]):
   r.elements[i].position=[.29,.63][i];r.elements[i].color=[min(v*t,1) for v in rgb(base)[:3]]+[1.]
  l(noise.outputs['Fac'],ramp.inputs[0]);l(ramp.outputs[0],bs.inputs['Base Color'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.035
  l(noise.outputs[0],bump.inputs['Height']);l(bump.outputs[0],bs.inputs['Normal'])
 return m
def mesh(name,verts,faces):
 d=b.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();return d
cube=mesh('block',[(i/2,j/2,k/2) for i in [-1,1] for j in [-1,1] for k in [-1,1]],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)])
def obj(d,p,c,s=(1,1,1),rot=None):
 o=b.data.objects.new('part',d);sc.collection.objects.link(o);o.location=p;o.scale=s
 if rot:o.rotation_euler=rot
 if not d.materials:d.materials.append(None)
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=mat(c) if isinstance(c,str) else c
 return o
def box(x,y,z,w,h,d,c,a=0,be=0,rx=0):
 if be>0 and not pix:
  dd=cube.copy();dd.transform(__import__('mathutils').Matrix.Diagonal((w,h,d,1)))
  o=obj(dd,(x,y,z),c,rot=(rx,0,a))
  mod=o.modifiers.new('Soft','BEVEL');mod.width=be*(1.3 if toy else .55);mod.segments=3 if toy else 2
  return o
 return obj(cube,(x,y,z),c,(w,h,d),(rx,0,a))
b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
ico=b.context.object.data;b.data.objects.remove(b.context.object,do_unlink=True)
b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10)
orb=b.context.object.data;b.data.objects.remove(b.context.object,do_unlink=True)
for poly in orb.polygons:poly.use_smooth=True
def ball(x,y,z,w,h,d,c,rough=False):
 return obj(ico if rough and not toy else orb,(x,y,z),c,(w,h,d))
def tube(r1,r2,N=16):
 v=[(cos(i*2*pi/N)*r,sin(i*2*pi/N)*r,z) for z,r in [(-.5,r1),(.5,r2)] for i in range(N)]
 return mesh('tube',v,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))])
cy=tube(1,1);pot=tube(.7,1);cone=tube(1,.16)
def rod(p,q,r,c,typ=cy):
 v=Vector(q)-Vector(p);o=obj(typ,(Vector(q)+Vector(p))/2,c,(r,r,v.length));o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def cyl(x,y,z,r,h,c,typ=cy):return obj(typ,(x,y,z),c,(r,r,h))
def line(points,r,c):
 for p,q in zip(points,points[1:]):rod(p,q,r,c)
black='263440';navy='21414c';milk='fff1cc';cream='f6dca5';wood='ae6339';dark='603934';red='ca4025';gold='f5b441';green='388272';steel='a4b7b4'
def sign(x,y,z,w,h,txt,bg,fg=milk,font='msyhbd.ttc',side=False,border=0):
 W=round(w*240);H=round(h*240)
 im=Image.new('RGB',(W,H),'#'+bg);dr=ImageDraw.Draw(im)
 if border:dr.rectangle((6,6,W-7,H-7),outline='#'+fg,width=3)
 f=ImageFont.truetype('C:/Windows/Fonts/'+font,round(min(H*.81,W*.91/len(txt))))
 x0,y0,x1,y1=f.getbbox(txt)
 dr.text(((W-x1-x0)/2,(H-y1-y0)/2),txt,font=f,fill='#'+fg)
 pa=out/(style+str(len(b.data.images))+'.png');im.save(pa)
 m=b.data.materials.new('print');m.use_nodes=True
 t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=b.data.images.load(str(pa))
 bs=m.node_tree.nodes.get('Principled BSDF');m.node_tree.links.new(t.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.85
 d=mesh('print',[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)])
 uv=d.uv_layers.new()
 for k,a in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[k].uv=a
 obj(d,(x,y,z),m,rot=(0,0,pi/2 if side else 0))
def wire(p,q,sag,r=.013):
 a=Vector(p);v=Vector(q)-a
 line([a+v*(i/16)-Vector((0,0,4*sag*(i/16)*(1-i/16))) for i in range(17)],r,black)
# 铺路、斑马线和盲道
box(0,0,-.28,55,55,.3,'~626977')
box(0,4.0,-.11,49,12,.18,'~aa9b90')
for i in range(-19,18):
 for j in range(6):
  box(i*.82+(j%2)*.41,-1.62+j*.72,-.03,.809,.706,.06,'~'+pick(['cfc2b0','c8bda9','cdc2af','c9bfaf','d6cbb7']))
 box(i*.94,-2.14,-.066,.925,.27,.15,'~b0a79d')
 box(i*.6,-.90,.006,.59,.312,.014,'~cfa557')
 for j in range(3):box(i*.6,-1+j*.1,.018,.54,.037,.014,'e5bb6b')
for i in range(-6,7):box(i*2.7,-5.45,-.123,1.55,.105,.018,'~f5c953')
for x in [-7.3,3.8,11]:
 box(x,-2.54,-.125,.82,.39,.02,black)
 for i in range(10):box(x-.36+i*.08,-2.54,-.11,.03,.35,.02,'788080')
for i in range(10):box(5.35,-3.04-i*.75,-.126,2.4,.4,.01,'~eee4ce')
for i in range(-6,6):box(i*3,-2.74,-.125,2.95,.072,.013,'~f2d89a')
for i in range(170):
 x=U(-12,10);y=U(-8,2)
 if y<-2.35 or y>-1.9:box(x,y,-.115 if y<-2.35 else .012,U(.03,.13),.04,.008,pick(['c79038','ede3b9','c47c34','979344','92826e']),U(0,3))
# 楼房外立面和阳台
def apt(x,y,w,bg):
 box(x,y+3.1,5.5,w,6.2,11,'~'+bg)
 for z in [3.8,6.7,9.6]:
  box(x,y-.07,z,w+.14,.26,.16,'~e1d4b8')
  box(x+w/2+.03,y+3,z,.18,6.4,.16,'~d6c9b8')
  for i in range(int(w/2)):
   X=x-w/2+1.1+i*2.13
   box(X,y-.04,z+1.31,1.63,.12,1.87,'~616569')
   for k in [-1,1]:
    box(X+k*.373,y-.12,z+1.33,.69,.06,1.69,pick(['496377','658487','3b5261','749396']))
    box(X+k*.373,y-.16,z+1.82,.7,.04,.045,steel)
   box(X,y-.16,z+.38,1.78,.37,.11,milk)
   if i%2==0:
    box(X,y-.37,z+.49,1.82,.67,.085,'82746b')
    for j in range(9):rod((X-.85+j*.21,y-.68,z+.49),(X-.85+j*.21,y-.68,z+1.13),.019,navy)
    box(X,y-.68,z+1.13,1.86,.05,.05,navy)
    for k in [-.5,.4]:
     cyl(X+k,y-.4,z+.64,.14,.24,wood,pot);ball(X+k,y-.4,z+.86,.21,.23,.24,'648638',True)
   else:
    box(X+.37,y-.38,z+.56,.91,.46,.59,'e1dec7',be=.04)
    rod((X+.24,y-.62,z+.56),(X+.24,y-.65,z+.56),.21,'697678')
    for j in range(6):box(X+.24,y-.66,z+.38+j*.065,.43,.01,.015,steel)
 for i in range(3):
  for z in [1.95,5.2,8.0]:
   box(x+w/2+.02,y+1.1+2*i,z,.08,1.2,1.44,'425766')
   for k in range(4):box(x+w/2+.08,y+.54+2*i+k*.37,z,.06,.04,1.45,steel)
 for X in [x-w/2+.15,x+w/2-.14]:
  cyl(X,y-.153,4.5,.062,9,'b7b6a7')
  for i in range(8):cyl(X,y-.153,.89+i*1.1,.078,.06,navy)
apt(-8.65,2.66,7.1,'d6c191')
apt(-1.78,2.68,6.5,'f5ddaa')
apt(9.14,2.9,8,'d09567')
apt(1.0,10,14,'a6b0a6')
for x in [2,4.6]:
 for i in range(6):box(x,3+i*1.2,.025,.17,1.18,.08,'e0d3bd')
for i in range(13):box(3.43,3+i*.55,.008,2.55,.022,.024,'8c8280')
# 沿街店面
def awning(x,y,w,bg,fg):
 n=round(w/.31)
 for i in range(n):
  X=x-w/2+(i+.5)*w/n; c=bg if i%4!=3 else fg
  box(X,y-.55,2.77,w/n+.002,1.27,.065,'~'+c,rx=.34)
  rod((X-w/n/2,y,3.012),(X-w/n/2,y-1.14,2.608),.009,'f7bc7d' if x>-5 else 'c9e2bd')
  box(X,y-1.177,2.39,w/n+.001,.014,.022,'f7c388' if x>-5 else 'bfe2c2')
  box(X,y-1.144,2.47,w/n+.003,.055,.22,c,be=.024)
  if i%4==0:rod((X,y,2.12),(X,y-1.1,2.55),.019,black)
def shop(x,y,w,bg,txt,fg,shade,alt):
 box(x,y-.02,1.44,w,.16,2.88,navy)
 for i in range(12):
  X=x-w/2+w/12*(i+.5)
  box(X,y-.13,1.43,w/12-.025,.06,2.58,pick(['2c4951','365359','243640','354747']))
  box(X,y-.18,1.68,w/12,.05,.059,'848579')
 box(x,y-.135,.082,w,.54,.15,'~96867c')
 box(x,y-.18,3.4,w+.02,.38,.9,bg,be=.05)
 sign(x,y-.385,3.4,w-.1,.84,txt,bg,fg,'simhei.ttf' if x>4 else 'msyhbd.ttc',border=1)
 awning(x,y-.33,w,shade,alt)
shop(-8.65,2.66,6.99,'006d67','平 安 便 利 店',milk,'1e9587','f3e5b3')
shop(-1.78,2.68,6.35,'a32c1c','阿 婆 早 点','fff2bf','dd4d29','ffda9b')
shop(9.14,2.9,7.92,'164882','修 车  ·  补 胎','ffffff','376591','7298ae')
for x in [-4.72,.97,5.43]:
 box(x,2.33,1.3,.46,.49,2.6,'~ae5536')
 for i in range(4):sign(x,2.07,2.03-i*.45,.45,.45,('豆浆油条' if x<0 else '手工包子' if x<3 else '快速补胎')[i],'aa281a' if x<3 else '215198',milk)
for x in [-3.88,-1.84,.01,-7.2,-6.14,6.1]:
 box(x,2.29,2.16,1.16,.09,.078,'+ffdf8b')
for x in [-6,-7.2,-8.4,-3.85,-2.76]:
 for j in range(3):
  box(x,2.18,.59+.45*j,1.09,.49,.05,wood)
  for i in range(6):
   X=x-.45+i*.181;z=.74+.45*j;c=pick([green,red,'d9a057',cream,'798935'])
   cyl(X,2.07,z,.067,.25,c);cyl(X,2.07,z+.14,.046,.048,cream);cyl(X,2.07,z,.071,.089,milk)

# 早餐窗口、蒸笼、灯笼和小摊
for x in [-4.3,.52]:
 cyl(x,1.31,2.29,.019,.49,dark)
 ball(x,1.31,2.035,.225,.225,.283,red)
 for z in [1.81,2.26]:cyl(x,1.31,z,.14,.05,gold)
 cyl(x,1.31,1.69,.035,.23,red)
box(-2.51,1.32,.52,3.54,.8,1.01,'~b84628',be=.045)
box(-2.51,1.32,1.04,3.66,.92,.107,'d7cfb6',be=.049)
sign(-2.51,.91,.56,3.39,.69,'鲜 肉 包   2 元','a42316','fff7bd',border=1)
for x,n in [(-3.85,3),(-3.1,2),(-2.37,1),(-1.62,3)]:
 for j in range(n):
  z=1.19+j*.153
  cyl(x,1.22,z,.356,.16,'e4a957')
  cyl(x,1.22,z-.054,.361,.026,'90532c')
  cyl(x,1.22,z+.081,.322,.009,'975735')
 for i in range(7):
  a=i*1.047;r=.202 if i<6 else 0
  X=x+r*cos(a);Y=1.22+r*sin(a)
  ball(X,Y,z+.132,.099,.098,.084,'fff0cd')
  cyl(X,Y,z+.203,.044,.036,cream,pot)
for x,y in [(-5.32,.63),(-5.01,.07),(-6.07,.59),(5.85,1.86)]:
 for j in range(2 if y>.2 else 1):
  z=.18+j*.36;c=pick(['bd5834','4d9173','db9231'])
  box(x,y,z,.71,.55,.31,c,be=.026)
  for t in [-.12,.12]:box(x,y-.283,z+t,.73,.02,.032,cream)
  for k in range(5):box(x-.27+k*.13,y-.287,z,.076,.022,.079,dark)
 for i in range(12):ball(x-.25+(i%4)*.16,y-.15+(i//4)*.15,z+.18,.091,.092,.096,pick([gold,'f97f1d','ffc838']))
for x,y in [(-6.45,-.58),(-3.42,-.35)]:
 cyl(x,y,.76,.58,.087,'d89651')
 for k in [-1,1]:
  for j in [-1,1]:rod((x+.38*k,y+.31*j,0),(x+.27*k,y+.23*j,.74),.036,dark)
 for dx,dy in [(-.83,0),(.74,-.54),(-.28,-.85)]:
  cyl(x+dx,y+dy,.425,.232,.078,red)
  for j in [-1,1]:
   for k in [-1,1]:rod((x+dx+.17*k,y+dy+.17*j,0),(x+dx+.117*k,y+dy+.117*j,.42),.037,red)
 for j in [-1,1]:
  cyl(x+j*.282,y,.883,.162,.178,milk,pot);cyl(x+j*.282,y,.974,.14,.01,'914027')
  for k in range(3):ball(x+j*.282+U(-.08,.08),y+U(-.08,.08),.983,.04,.034,.027,'719035')
  for k in [-1,1]:rod((x+j*.282-.23,y+.04*k,1.0),(x+j*.282+.21,y+.04*k,1.031),.011,dark)
 cyl(x,y+.24,.94,.062,.27,red)
# 手写招工牌
def board(x,y,txt):
 for k in [-1,1]:
  for j in [-1,1]:rod((x+.38*k,y+.26*j,.018),(x+.38*k,y,1.26),.044,wood)
 box(x,y-.13,.798,.91,.1,1.013,wood,be=.05)
 box(x,y-.2,.798,.809,.048,.908,'fff1c8')
 sign(x,y-.234,.94,.79,.48,txt,'fff1c8','b42a17','simhei.ttf')
 sign(x,y-.234,.55,.77,.24,'日结 120元' if txt=='招工' else '特价 2 元','fff1c8','472e27')
board(.96,.54,'招工')
board(-7.59,.48,'冰饮')
# 墙侧灯箱
box(1.59,3.4,2.25,.25,1.27,1.36,'ce3922',be=.07)
for k,ch in enumerate('早餐'):sign(1.726,3.4,2.56-k*.61,1.04,.61,ch,'ce3922','fff0be',side=True)
for y in [4.6,6.65,7.85]:
 box(1.58,y,1.17,.09,.75,1.03,'~fff1cd')
 sign(1.64,y,1.32,.67,.29,pick(['出租','搬家','招聘']),'f9ecdf','c33728',side=True)
 for i in range(5):box(1.65,y,1.09-i*.064,.019,U(.35,.68),.018,navy)
def plant(x,y,s):
 cyl(x,y,.27*s,.29*s,.53*s,pick(['bd5736','b8724a','9a6143','579288']),pot)
 cyl(x,y,.49*s,.31*s,.066*s,'d88252')
 for i in range(12):
  a=i*2.4;h=U(.12,.43)*s
  p=Vector((.29*s*cos(a),.29*s*sin(a),h));o=ball(x+p.x*.6,y+p.y*.6,.5*s+h*.65,.1*s,.089*s,.29*s,pick(['40834c','5a8b34','95af35','2a6450']),True);o.rotation_euler=p.to_track_quat('Z','Y').to_euler()
for x,y,s in [(-4.56,1.42,.84),(1.54,1.6,1.22),(1.89,2.32,.78),(1.9,5,1.4),(4.92,4.14,.91),(7.52,.62,1.27),(-8.57,.96,1.28)]:plant(x,y,s)
def scooter(x,y,c,delivery=True):
 for k in [-1,1]:
  for r,t,col in [(.294,.091,black),(.192,.097,'bcc9c3'),(.128,.104,navy),(.059,.113,steel)]:
   rod((x+k*.65,y-t,.315),(x+k*.65,y+t,.315),r,col)
  rod((x+k*.65,y-.122,.31),(x+k*.417,y-.122,.71),.038,steel)
 box(x,y,.433,1.18,.38,.16,black,be=.07)
 box(x+.378,y,.619,.836,.49,.376,c,be=.131)
 box(x+.369,y,.864,.815,.508,.165,'3c3438',be=.078)
 rod((x-.564,y,.51),(x-.414,y,1.15),.104,c)
 box(x-.51,y,.762,.19,.433,.53,c,be=.089)
 rod((x-.424,y-.42,1.138),(x-.424,y+.421,1.138),.045,black)
 ball(x-.509,y,1.121,.146,.204,.123,c)
 ball(x-.622,y,1.127,.059,.131,.091,'+ffdf96')
 for k in [-1,1]:
  rod((x-.45,y+k*.21,1.17),(x-.541,y+k*.36,1.39),.015,black)
  ball(x-.551,y+k*.36,1.39,.038,.086,.07,black)
 if delivery:
  box(x+.78,y,1.19,.743,.7,.647,gold,be=.085)
  box(x+.78,y,1.485,.779,.739,.088,'403b31',be=.035)
  sign(x+.78,y-.357,1.207,.66,.28,'速 达','f5b441','262929')
scooter(3.57,.03,'f5ae25')
scooter(7.7,1.36,'6a9997',False)
scooter(-8.86,-1.23,'c53c29',False)
for y in [3.13,4.27,5.51,6.71,7.85]:
 cyl(4.41,y,.35,.095,.69,black);cyl(4.41,y,.57,.099,.084,gold)
for x in [6.57,7.31,9.17]:
 for i in range(4):cyl(x,2,.14+i*.205,.38,.189,black)

# 行人
def human(x,y,a,shirt,pants=black,bag=False,cap=False,scale=1,walk=.15,skin='e9a97c',hair='342831'):
 s=scale*(1.105 if bag else 1);size=1.48 if toy else 1.33 if pix else 1.18 if ink else .81
 leg=.54 if toy else .625 if pix else .68 if ink else .81
 def p(X,Y,Z):return (x+s*(cos(a)*X-sin(a)*Y),y+s*(sin(a)*X+cos(a)*Y),s*Z-(.129 if y<-2.4 else 0))
 def el(X,Y,Z,w,h,d,c):
  o=ball(*p(X,Y,Z),w*s,h*s,d*s,c);o.rotation_euler.z=a;return o
 def bx(X,Y,Z,w,h,d,c,be=.02):return box(*p(X,Y,Z),w*s,h*s,d*s,c,a,be*s)
 def limb(u,v,r,c):rod(p(*u),p(*v),r*s,c)
 for k in [-1,1]:
  f=k*walk;t=(k*.118,f,.119);knee=(k*.107,f*.5-.056,leg*.51)
  limb(t,knee,.089,pants);limb(knee,(k*.104,0,leg),.102,pants)
  el(*knee,.099,.098,.1,pants)
  bx(k*.118,f-.038,.067,.187,.326,.081,milk)
  el(k*.118,f-.038,.107,.095,.154,.073,navy if not bag else 'be492a')
 el(0,0,leg,.224,.153,.161,pants)
 el(0,0,leg+.315,.265,.182,.34,shirt)
 bx(0,0,leg+.202,.452,.325,.267,shirt,.062)
 bx(0,-.17,leg+.279,.018,.024,.4,cream)
 if bag:
  el(0,.01,leg+.531,.283,.226,.103,'e38b1c')
  bx(0,.208,leg+.292,.454,.249,.515,'22384d',.085)
  bx(0,.339,leg+.199,.36,.069,.209,'355067',.047)
  bx(0,.38,leg+.236,.111,.011,.048,'eaa159')
 for k in [-1,1]:
  if bag:
   limb((k*.157,-.13,leg+.12),(k*.163,-.137,leg+.526),.034,navy)
   limb((k*.163,-.137,leg+.526),(k*.163,.22,leg+.504),.039,navy)
  v=(k*.316,-k*walk*.4,leg+.232);t=(k*.308,-.063-k*walk,leg+.027)
  limb((k*.194,0,leg+.467),v,.102,shirt)
  el(*v,.105,.106,.107,shirt)
  limb(v,t,.084,shirt);el(*t,.075,.075,.089,skin)
 el(0,0,leg+.576,.101,.112,.166,skin)
 z=leg+.58+.226*size
 el(0,0,z,.215*size,.194*size,.246*size,skin)
 for k in [-1,1]:
  el(k*.21*size,0,z-.025,.046*size,.043*size,.063*size,skin)
  el(k*.086*size,-.176*size,z-.02,.018*size,.014*size,.035*size,hair)
 el(0,.029*size,z+.091*size,.235*size,.216*size,.207*size,hair)
 el(0,.115*size,z+.008,.212*size,.134*size,.19*size,hair)
 for i in range(5):el((i-2)*.078*size,-.141*size,z+(.134-.023*(i%3))*size,.08*size,.067*size,.096*size,hair)
 if bag or not cap:
  # 头发按发旋分组
  for i in range(13):
   angle=2.4*i
   X,Y=cos(angle)*.12*size,sin(angle)*.131*size
   o=el(X,Y,z+.217*size,.118*size,.081*size,.071*size,['302630','3f3031','352a2d','462e2b'][i%4])
   o.rotation_euler=(.29*cos(angle),.2*sin(angle),angle-.85)
  for k in [-1,1]:
   el(k*.19*size,-.065*size,z+.047,.048*size,.057*size,.105*size,hair)
 if bag:
  # 帽衫和帆布双肩包
  el(0,.16,leg+.53,.216,.135,.088,'b76519')
  el(0,.154,leg+.563,.185,.123,.077,'f49c23')
  bx(0,.35,leg+.408,.368,.047,.121,'3e5766',.029)
  bx(0,.38,leg+.189,.328,.015,.013,'c88e50')
  for k in [-1,1]:
   bx(k*.126,.388,leg+.345,.036,.009,.137,'ac6935')
   bx(k*.126,.397,leg+.32,.043,.012,.031,'f8ca6f')
   limb((k*.314,-k*walk*.64-.035,leg+.127),(k*.312,-k*walk*.71-.046,leg+.077),.086,'d87916')
   bx(k*.116,k*walk,.184,.178,.193,.059,'54637a')
 if cap:
  el(0,0,z+.19*size,.244*size,.227*size,.125*size,cap)
  el(0,-.164*size,z+.152*size,.224*size,.165*size,.031*size,cap)
for i in range(32):
 a=2*pi*i/32
 rod((-.025+.514*cos(a),-.67+.514*sin(a),.04),(-.025+.514*cos(a+pi/16),-.67+.514*sin(a+pi/16),.04),.019,'+ffdf8a')
human(-.025,-.67,3.04,'f9a726','36475b',True,walk=.153)
human(-2.87,1.798,.38,'ffe6c5',cap=milk,scale=.994,walk=0)
human(-6.55,1.26,-2.61,'64a89c',walk=.18)
human(3.21,4.14,.28,'dd5139',cap='ffdb9d',scale=.91)
human(3.83,6.69,3.54,'88b9c9',walk=.2)
human(6.32,.68,-.46,'3b6988',cap='28384f',walk=.04)
human(-1.48,-4.37,-1.23,'fab652',cap=red,walk=.26)
human(-9.26,-.64,1.02,'df8062')
# 橘猫
def cat(x,y):
 ball(x,y,.23,.157,.148,.223,'ed8337')
 ball(x+.058,y-.041,.398,.16,.152,.135,'ff9832')
 for k in [-1,1]:
  cyl(x+.058+k*.109,y-.047,.517,.059,.132,'c56325',cone)
  ball(x+.081+k*.062,y-.172,.4,.016,.02,.018,black)
  ball(x+.07+k*.067,y-.11,.072,.054,.072,.053,milk)
 line([(x,y,.11),(x-.19,y,.095),(x-.313,y-.079,.078),(x-.389,y-.129,.126)],.041,'cb6129')
cat(-1.73,-1.379)
# 树池、枝干和树冠
def tree(x,y,h):
 random.seed(int(abs(x)*100))
 box(x,y,.031,1.26,1.19,.084,'7a674c')
 for k in [-1,1]:
  box(x+k*.603,y,.089,.133,1.25,.148,'b6aa95');box(x,y+k*.562,.089,1.21,.117,.148,'b6aa95')
 cyl(x,y,h*.41,.163,h*.82,'~644332')

 leaves=[]; faces=[]; indices=[]
 palette=['214f4b','336e52','498251','689748','9eaf42','c3c954','e7d762','688942','659f69']
 for i in range(15):
  a=i*2.4;r=U(.37,1.76);X=x+r*cos(a);Y=y+r*sin(a);Z=h+U(-.52,.72)+.25*(1.2-r)
  mid=(x+.4*r*cos(a),y+.4*r*sin(a),h*.73)
  rod((x,y,h*.45),mid,.063,'5f4430')
  rod(mid,(X,Y,Z),.034,'63432f')
  for j in range(7):
   dx=U(-.72,.72);dy=U(-.6,.6);dz=U(-.39,.57)
   C=Vector((X+dx,Y+dy,Z+dz))
   sz=U(.54,.89)
   idx=max(0,min(4,int(2.35+1.83*(Z+dz-h)-.48*(X+dx-x))))
   ball(*C,sz*.79,sz*.73,sz*.48,palette[max(0,idx-1)],True)
   for k in range(113):
    q=U(-pi,pi); t=U(-.78,1)
    direction=Vector((cos(q)*math.sqrt(1-t*t),sin(q)*math.sqrt(1-t*t),t*.64))
    point=C+direction*sz*U(.77,1.13)
    shade=int(idx+U(-.95,1.69)+t*1.4-.65*cos(q))
    shade=max(0,min(6,shade))
    w=U(.04,.106);L=U(.083,.19);rot=q+U(-.67,.67)
    dr=Vector((cos(rot),sin(rot),U(-.46,.89)))*L
    ort=Vector((-sin(rot),cos(rot),U(-.63,.63)))*w
    base=len(leaves)
    leaves.extend([tuple(point-dr),tuple(point-ort),tuple(point+dr),tuple(point+ort)])
    faces.append((base,base+1,base+2,base+3));indices.append(shade)
 d=mesh('leaves',leaves,faces)
 for c in palette:d.materials.append(mat(c))
 d.polygons.foreach_set('material_index',indices)
 o=b.data.objects.new('crown',d);sc.collection.objects.link(o)
tree(-7.74,-1.52,3.99)
tree(10.08,-1.18,4.35)
tree(1.95,8.36,3.8)
tree(-3.22,-9.26,3.37)
tree(11.98,-6.8,3.04)
# 电线杆
for x,y in [(-5.15,-1.78),(6.843,-1.69)]:
 cyl(x,y,3.97,.105,7.94,'~938e7d')
 for i in range(6):cyl(x,y,.138+i*.19,.112,.19,black if i%2==0 else gold)
 for z in [4.57,7.44]:
  box(x,y,z,.114,1.1,.102,navy)
  for k in [-1,0,1]:cyl(x,y+k*.45,z+.137,.063,.17,black)
 box(x,y-.139,1.693,.36,.14,.56,'587473',be=.024)
 for j in range(2):cyl(x,y,2.23+j*.122,.12,.038,black)
for i in [-1,0,1]:
 wire((-5.15,-1.78+i*.45,7.6),(6.843,-1.69+i*.45,7.6),.44+.055*i)
 wire((-5.15,-1.78+i*.45,4.71),(-13,-1.78+i*.45,4.71),.58)
 wire((6.843,-1.69+i*.45,4.71),(13,-1.78+i*.45,4.71),.48)
wire((6.843,-1.69,4.71),(6.05,2.7,3.95),.38)
wire((-5.15,-1.78,4.71),(-4.84,2.7,3.94),.44)

# 摄像机与日照
# 旧墙和卷闸门
for i in range(22):
 box(-.49,2.127,.18+.093*i,.63,.084,.085,'~49706d')
for j in range(8):
 for k in range(12):
  if 2<k<6 or (j>3 and 7<k<11):continue
  box(1.495,2.94+.49*k+(j%2)*.12,.112+j*.217,.038,.477,.201,'~'+pick(['a9a08c','bfb399','bcb6a6','c8c0ab']))
for j in range(3):
 y=2.84+j*.18
 cyl(1.64,y,3.98,.058,7.97,'~938576')
 for k in range(4):cyl(1.64,y,.55+k*1.5,.071,.061,navy)
for x,y in [(2.41,7.3),(2.6,8.2),(3.36,8.7)]:
 for j in range(2):
  box(x,y,.27+j*.56,.78,.62,.54,'~b5834b',be=.03)
  box(x,y-.314,.27+j*.56,.122,.018,.55,'cfaa76')
  box(x,y,.545+j*.56,.12,.621,.012,'cfaa76')
for x in [-4.25,-2.62,-.93,.74]:
 rod((x,2.31,3.88),(x,1.93,4.14),.025,black)
 box(x,1.93,4.14,.36,.15,.127,black,rx=.4)
 box(x,1.99,4.08,.29,.12,.058,cream,rx=.4)
# 住宅晾衣杆，布料和墙角植物
for X,Y,Z in [(-2.2,1.68,5.01),(6.52,2.01,5.09),(3.65,6.19,3.76)]:
 wire((X-1.53,Y,Z),(X+1.53,Y,Z),.131)
 for k in [-1,1]:rod((X+1.53*k,Y,Z),(X+1.53*k,Y+1,Z),.027,navy)
 for i,col in enumerate(['53849b','fff6d3','dd9863','7d9897']):
  xx=X-1.09+i*.704;zz=Z-.13+.062*(i-1.5)**2
  box(xx,Y,zz-.39,.47,.058,.705,'~'+col,be=.042)
  for k in [-1,1]:
   box(xx+.13*k,Y,zz-.04,.033,.068,.114,wood)
   if i%2:box(xx+.278*k,Y,zz-.168,.167,.072,.206,col)
  if i%2==0:box(xx,Y-.032,zz-.64,.46,.018,.034,cream)
for X,Y in [(-5.15,-1.78),(6.843,-1.69)]:
 for j,col in enumerate(['ede1b2','a3d3ba','f1c3a3']):
  cyl(X,Y,1.246+j*.106,.116,.091,col)
  sign(X,Y-.122,1.244+j*.106,.163,.082,['出租','搬家','开锁'][j],col,dark)
for i in range(130):
 X=U(-10,9)
 if abs(X)<1.6:continue
 Y=pick([-2.28,-2.31,-2.28,2.08])+U(-.035,.03)
 Z=-.089 if Y<0 else .02
 for k in range(4):
  o=ball(X+U(-.03,.03),Y,Z,.019,.011,U(.039,.12),pick(['62894a','78853a','b29b40']))
  o.rotation_euler=(U(-.56,.56),U(-.87,.87),0)
# 右侧巷口的旧告示墙
box(1.68,4.87,1.7,.047,1.64,1.91,'~2a6765')
sign(1.716,4.87,2.428,1.56,.32,'小区公告栏','23665c',cream,side=True)
for j in range(3):
 for i in range(3):
  Y=4.386+i*.48;Z=1.04+j*.469
  box(1.73,Y,Z,.046,.393,.41,pick([milk,'efe5c8','cbd6c9']))
  for k in range(4):box(1.757,Y,Z-.132+.06*k,.014,.29-.044*(k%2),.015,navy)
  box(1.757,Y,Z+.117,.014,.218,.033,red)
# 道路井盖
cyl(1.59,-4.11,-.118,.482,.021,'3f5053')
cyl(1.59,-4.11,-.104,.44,.012,'~6a7272')
for i in range(-4,5):
 for j in range(-4,5):
  if i*i+j*j<20:box(1.59+i*.09,-4.11+j*.09,-.09,.061,.027,.014,'39454a',.6)
# 小店暖灯
for X,Y,Z in [(-3.17,1.09,2.08),(-1.33,1.14,2.13),(-5.87,1.24,2.01),(1.06,.13,2.7)]:
 lamp=b.data.lights.new('warm','POINT');lamp.energy=24 if X<0 else 13;lamp.color=(1,.62,.27);lamp.shadow_soft_size=.44
 o=b.data.objects.new('lamp',lamp);sc.collection.objects.link(o);o.location=(X,Y,Z)
cam=b.data.cameras.new('Street');camera=b.data.objects.new('Street',cam);sc.collection.objects.link(camera);sc.camera=camera
cam.type='ORTHO';cam.ortho_scale=18.2;camera.rotation_euler=(rad(56),0,rad(30));camera.location=Vector((0,0,1.52))+camera.rotation_euler.to_matrix()@Vector((0,0,32))
sun=b.data.lights.new('morning','SUN');sun.energy=4.5 if toy else 5.45 if real else 4.0;sun.color=(1,.787,.509);sun.angle=.103
o=b.data.objects.new('Sun',sun);sc.collection.objects.link(o);o.rotation_euler=Vector((.96,.6,-1.085) if real else (.78,.41,-1.23)).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Sky');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.49,.714,1.,1);sky.inputs[1].default_value=1.04
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.engine='CYCLES';sc.cycles.samples=3 if test else 13 if toy or real else 6
sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.use_denoising=True
sc.render.resolution_x=960 if test else 1280 if pix else 2560;sc.render.resolution_y=sc.render.resolution_x*9//16
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.render.filepath=str(out/(style+('test' if test else '')+'.png'))
try:
 prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='CUDA';prefs.get_devices()
 for dev in prefs.devices:dev.use=(dev.type=='CUDA')
 if any(d.use for d in prefs.devices) and 'cpu' not in sys.argv:sc.cycles.device='GPU'
except Exception as e:print(e)
print('start',style,len(sc.objects),sc.cycles.device,flush=True)
b.ops.render.render(write_still=True)
print('done',flush=True)

