from pathlib import Path
import ast, sys
base=Path('renders/c23scene.py').read_text(encoding='utf8')
exec(base[:base.index('# 铺路')])
out=root/'renders/qingxi'
random.seed(119)
for f in ast.parse(base).body:
 if isinstance(f,ast.FunctionDef) and f.name in ['plant','cat','tree','human','scooter']:
  code=ast.get_source_segment(base,f).replace('s*Z-(.129 if y<-2.4 else 0)','s*Z').replace('range(113)','range(68)').replace('else .81\n leg','else .955\n leg')
  if f.name=='tree': code=code[:code.index(' box(x,y,.031')]+code[code.index(' cyl(x,y,h*.41'):]
  exec(code)
V=Vector
T=2*pi
def circ(x,y,z,r,s,c,orient=0):
 pts=[(x+r*cos(i*T/32),y+(0 if orient else r*sin(i*T/32)),z+(r*sin(i*T/32) if orient else 0)) for i in range(33)]
 curve(pts,s,c)
def curve(points,r,c):
 d=b.data.curves.new('thread','CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=1;d.resolution_u=2
 sp=d.splines.new('POLY');sp.points.add(len(points)-1);sp.points.foreach_set('co',[j for p in points for j in (*p,1)])
 o=b.data.objects.new('silk',d);sc.collection.objects.link(o);o.data.materials.append(mat(c))
def light(x,y,z,e):
 l=b.data.lights.new('lamp','POINT');l.energy=e;l.color=(1,.44,.118);l.shadow_soft_size=.42
 o=b.data.objects.new('glow',l);sc.collection.objects.link(o);o.location=(x,y,z)
def ell(p,q,w,c):
 vec=V(q)-V(p);o=ball(*((V(q)+V(p))/2),w,w,vec.length*.56,c);o.rotation_euler=vec.to_track_quat('Z','Y').to_euler();return o
pine='~794f35';rail='~bc8953';tile='414956';plaster='~f8efd6';brick='~9a5842'
def redlamp(x,y,z,a=1):
 cyl(x,y,z+.36*a,.012,.31*a,dark)
 ball(x,y,z,.19*a,.19*a,.264*a,'e22f18')
 for k in [-1,1]:
  cyl(x,y,z+.241*k*a,.082*a,.053*a,'612c20')
  cyl(x,y,z+.209*k*a,.128*a,.016*a,gold)
 for i in range(10):
  q=i*T/10
  curve([(x+.191*a*sin(j*pi/12)*cos(q),y+.191*a*sin(j*pi/12)*sin(q),z+.265*a*cos(j*pi/12))for j in range(2,11)],.005*a,'fe7231')
 cyl(x,y,z-.36*a,.025*a,.21*a,'bf2218');cyl(x,y,z-.29*a,.034*a,.036*a,gold)
def roof(x,y,z,w,d):
 for k in [-1,1]:
  a=-k*.43
  box(x,y+k*d/2,z+.23*d,w,1.11*d,.13,'~424957',rx=a)
  for i in range(int(w/.165)+1):
   X=x-w/2+i*.165
   rod((X,y+k*d,z+.067),(X,y,z+.46*d+.078),.058,pick(['56616b','444d5c','545965','67727c']))
   if i%2==0:rod((X,y+k*d,z-.092),(X,y+k*(d-.52),z+.145),.058,pine)
  for i in range(int(d/.235)+1):
   r=i*.235;box(x,y+k*(d-r),z+r*.46+.069,w,.026,.027,'77787b')
  box(x,y+k*(d-.14),z-.09,w,.15,.18,pine)
 cylr=.115
 rod((x-w/2,y,z+.46*d+.16),(x+w/2,y,z+.46*d+.16),cylr,tile)
def window(x,y,z,w,h):
 box(x,y,z,w+.2,.113,h+.2,pine)
 box(x,y-.07,z,w,.053,h,'305061')
 for i in [-1,1]:
  box(x+i*w*.245,y-.101,z+h*.12,w*.44,.018,h*.67,'53686d')
  box(x+i*w*.246,y-.105,z-h*.36,w*.42,.016,h*.18,'845338')
 for j in range(7):box(x+w*(j/6-.5),y-.136,z,.071 if j%3==0 else .026,.061,h+.09,pine)
 for j in [-.5,-.235,.31,.48]:box(x,y-.14,z+j*h,w+.11,.05,.048,pine)
 box(x,y-.099,z-h/2-.089,w+.34,.29,.095,'~a49984',be=.035)
def house(x,y,w,h=3.15):
 box(x,y+2,h*.5,w,4,h,plaster)
 box(x,y+2,.21,w+.04,4.04,.41,'~777b7b')
 for j in range(3):
  for i in range(int(w/.43)): box(x-w/2+.22+i*.43+.09*(j%2),y-.036,j*.127+.09,.419,.076,.12,'~'+pick(['727476','89877f','615f58']))
 box(x,y-.066,h-.12,w+.1,.21,.24,pine)
 for k in [-1,1]:
  box(x+k*(w/2-.045),y-.03,h/2,.136,.18,h,pine)
  window(x+k*w*.313,y-.04,1.62,w*.193,1.32)
 box(x,y-.057,1.32,1.72,.16,2.47,'3b2724')
 for k in [-1,1]:
  for j in range(5):box(x+k*(.083+j*.157),y-.144,1.29,.151,.08,2.28,'~'+pick(['694233','784831','855332']))
  for z in [.48,1.23,2.23]:box(x+k*.402,y-.202,z,.78,.066,.083,'634434')
  ball(x+k*.152,y-.254,1.19,.053,.04,.056,gold)
  box(x+k*.944,y-.096,1.42,.165,.03,2.04,'bd3020')
  for j,ch in enumerate('春到人间万物新' if k<0 else '福临小院四时安'):
   sign(x+k*.944,y-.12,2.24-j*.273,.156,.191,ch,'bd3020','ffd777')
  redlamp(x+1.15*k,y-.55,h-.57)
 box(x,y-.23,.105,2.15,.8,.21,'~aaa599',be=.04)
 box(x,y-.57,.044,2.4,.69,.096,'~c9c1a5',be=.035)
 sign(x,y-.16,2.652,1.04,.237,'四季平安','bc291d','ffe293')
 roof(x,y+2,h,w+.8,2.84)
# 成批创建叶片与草丛
verts=[];faces=[];cl=[]
def patch(v,c):
 i=len(verts);verts.extend(v);faces.append(tuple(range(i,len(verts))));cl.append(c)
def flush():
 if not verts:return
 d=mesh('garden',verts,faces);cols=list(dict.fromkeys(cl))
 for c in cols:d.materials.append(mat(c))
 idx={c:k for k,c in enumerate(cols)};d.polygons.foreach_set('material_index',[idx[c] for c in cl])
 sc.collection.objects.link(b.data.objects.new('herbs',d));verts.clear();faces.clear();cl.clear()
greenery=['325e39','7da339','448744','86b547','b1c947','598b36']
def leaf(x,y,z,a,w,r,h,c):
 dx,dy=r*cos(a),r*sin(a);u,v=w*sin(a),-w*cos(a)
 A=(x,y,z);B=(x+dx*.52+u,y+dy*.52+v,z+h*.55+w*.52);C=(x+dx,y+dy,z+h);D=(x+dx*.52-u,y+dy*.52-v,z+h*.55+w*.52);E=(x+dx*.58,y+dy*.58,z+h*.64+w*.98)
 patch([A,B,C,E],c);patch([A,E,C,D],c)
def tuft(x,y,z,s=1):
 for j in range(14):
  a=U(0,T);r=U(.025,.23)*s
  leaf(x+U(-.056,.056),y+U(-.056,.056),z,a,U(.012,.034)*s,r,U(.07,.36)*s,pick(greenery))
def flowers(x,y,z,r=.6,n=17,col=None):
 c=col or pick(['fff9ce','ef7252','ffae14','ff7985','f05b32'])
 for i in range(n):
  X=x+r*U(-.93,.96);Y=y+U(-r,r);H=U(.21,.49)+r*.17
  tuft(X,Y,z,1.43)
  patch([(X-.012,Y,z),(X+.012,Y,z),(X+.034,Y,z+H),(X+.02,Y,z+H)],'518448')
  for j in range(6):
   leaf(X+.026,Y,z+H,j*T/6,.036,.081,U(-.013,.066),c)
  ball(X+.026,Y,z+H+.024,.031,.031,.025,'ffab0c',True)
def bike(x,y,z):
 def p(a,h):return (x+a,y,z+h)
 bc='319589'
 for X in [-.62,.62]:
  circ(*p(X,.337),.324,.032,black,1);circ(*p(X,.337),.288,.014,steel,1)
  for i in range(12):
   a=i*T/12;rod(p(X,.337),p(X+.29*cos(a),.337+.29*sin(a)),.004,steel)
  cyl(*p(X,.337),.036,.07,navy)
 for K in [[(-.62,.337),(-.19,.78),(.0,.307),(-.62,.337)],[(0,.307),(.475,.789),(.62,.337)],[(-.19,.744),(.48,.741)]]:
  line([p(*a) for a in K],.032,bc)
 line([p(-.19,.73),p(-.244,.942)],.026,black);ball(*p(-.243,.925),.158,.092,.044,dark)
 rod(p(.499,.681),p(.38,1.07),.023,steel);rod((x+.38,y-.263,z+1.07),(x+.38,y+.263,z+1.07),.026,dark)
 box(x-.657,y,z+.749,.431,.201,.043,rail);cyl(*p(.711,.905),.184,.268,rail,pot)
 for j in range(6):circ(*p(.711,.803+j*.04),.145+j*.008,.009,cream)
def stone(x,y,z,s):
 o=ball(x,y,z,s*U(.76,1.61),s*U(.67,1.05),s*U(.46,.85),'~'+pick(['888476','635e55','a69c89','6d7978','afa184']),True);o.rotation_euler.z=U(0,T)
def seat(x,y,z,a,c):
 def p(u,v,h):return(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+h)
 for k in [-1,1]:
  for j in [-1,1]:rod(p(.24*k,.236*j,.02),p(.24*k,-.218*j,.48),.025,pine)
  rod(p(.24*k,.178,.4),p(.24*k,.258,1),.024,rail)
  rod(p(.24*k,.196,.65),p(.24*k,-.27,.65),.026,rail)
 box(*p(0,0,.461),.54,.478,.068,c,a,.045)
 box(*p(0,.237,.842),.532,.064,.264,c,a,.027,-.115)
 for h in [.748,.91]:box(*p(0,.198,h),.518,.014,.013,milk,a)
exec((out/(style+'.py')).read_text(encoding='utf8'))
flush()
code=base[base.index("cam=b.data.cameras.new"):]
code=code.replace("18.2;camera","scaleCam;camera").replace('rad(56)','rad(el)').replace('rad(30)','rad(az)').replace('Vector((0,0,1.52))','Vector(target)').replace('5.45 if real','power if real').replace('(1,.787,.509)','solar').replace('(.96,.6,-1.085)','direction').replace('1.04\nsc.view','fill\nsc.view').replace('3 if test','2 if test').replace('13 if toy','15 if toy')
exec(code)
