scaleCam=15.6;az=22;el=56;target=(0,0,.86);power=7.2;solar=(1,.607,.28);fill=.85;direction=(1,.33,-.933)
# 青溪河水面
water=mat('248789')
n=water.node_tree.nodes;L=water.node_tree.links.new;bs=n.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.199
bs.inputs['Metallic'].default_value=.19
bs.inputs['IOR'].default_value=1.38
tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(.79,3.65,1)
L(tc.outputs['Object'],mapping.inputs[0]);L(mapping.outputs[0],noise.inputs['Vector'])
noise.inputs['Scale'].default_value=2.13;noise.inputs['Detail'].default_value=3.5
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.034
L(noise.outputs[0],bump.inputs['Height']);L(bump.outputs[0],bs.inputs['Normal'])
slow=n.new('ShaderNodeTexNoise');slow.inputs['Scale'].default_value=.262;slow.inputs['Detail'].default_value=3.2;L(tc.outputs['Object'],slow.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp
for i,col in enumerate(['12435b','3cb69d']):
 r.elements[i].position=[.24,.743][i];r.elements[i].color=rgb(col)
L(slow.outputs['Fac'],ramp.inputs[0]);L(ramp.outputs[0],bs.inputs['Base Color'])
obj(mesh('stream',[(-50,-50,0),(50,-50,0),(50,50,0),(-50,50,0)],[(0,1,2,3)]),(0,0,0),water)
# 老石桥
def arch(x,y,z,w,h):
 N=31
 for j in range(N):
  a=pi*j/N+.003;b1=pi*(j+1)/N-.003
  pts=[(x+(w/2+r)*cos(t),y+d,z+(h+r)*sin(t)) for d in [-.85,.86] for r,t in [(0,a),(.44,a),(.44,b1),(0,b1)]]
  obj(mesh('stone',pts,[tuple(reversed(range(4))),tuple(range(4,8))]+[(k,(k+1)%4,4+(k+1)%4,4+k)for k in range(4)]),(0,0,0),'~'+pick(['989187','b1a796','9b9c89','c0b5a1','8e897a']))
 for j in range(39):
  u=(j-19)*.164;H=z+.46+h*(1-(u/(w*.5+.58))**2)**.52
  box(x+u,y,H-.024,.167,1.87,.21,'~bcaf94',be=.023)
  f=(u/(w*.5+.42))**2
  H2=z+.434+h*math.sqrt(max(0,1-f))
  if H>H2:box(x+u,y,(H+H2)/2-.069,.17,1.59,H-H2+.137,'~928578')
  for k in [-1,1]:
   if (j-1)%4==0:
    box(x+u,y+.817*k,H+.355,.147,.148,.64,'~aea99c',be=.024)
    box(x+u,y+.817*k,H+.692,.185,.19,.113,'~c1bca8',be=.031)
   if j>0:
    for t in [.319,.601]:
     rod((x+u-.164,y+.817*k,last+t),(x+u,y+.817*k,H+t),.047,'~aca593')
  last=H
 for k in [-1,1]:
  for j in range(5):
   box(x+3.24*k,y,.122+j*.207,1.05,1.71,.195,'~8c8271',be=.032)
arch(2.42,4.88,.065,5.24,1.37)
for i in range(55):
 X=U(.16,6.26);stone(X,U(8.05,9.91),.154,U(.343,.836));tuft(X,U(7.62,8.51),.083,2.476)
# 石堤与水边民居
for x0,x1 in [(-18,-.58),(5.4,16)]:
 X=(x0+x1)/2;w=x1-x0
 box(X,8.8,.1,w,9,.812,'~839146')
 for i in range(3):
  for j in range(int(w/.673)):
   box(x0+.35+j*.673+.127*(i%2),4.238,.085+.18*i,.659,.385,.169,'~'+pick(['827967','aa9c87','6c706c','757878']),be=.039)
 for j in range(int(w/.59)):box(x0+.31+j*.59,4.472,.555,.584,1.22,.117,'~bfaa94',be=.027)
for x in [-3.68,9.47,-10.83]:
 house(x,6.261,6.85,2.65)
for x,y,h in [(-9.94,5.541,3.41),(-.98,6.14,4.85),(7.85,7.89,3.86),(7.47,5.181,3.85),(1.41,10.1,4.2),(3.747,10.29,3.47),(-9.34,-5.63,3.1),(10.27,-6.84,2.61)]:tree(x,y,h)
for x in [-5.61,-1.43,5.81,6.26,6.86]:
 flowers(x,4.526,.51,.34,10)
for i in range(39):
 x=pick([U(-10,-.5),U(5.18,11)])
 stone(x,3.977,.089,U(.151,.51));tuft(x,3.91,.138,U(.71,2.2))
# 溪岸
def bank(y):return -4.58+.56*cos(.87*y)+.39*sin(y*.4)-.31*sin(y*1.843)
for i in range(110):
 y=-12+i*.176;x=bank(y)
 box(x-6,y,.139,12,.21,.495,'~829344')
 for j in range(2):
  stone(x+U(-.18,.27),y,.117,U(.285,.612))
  for k in range(4):tuft(x+U(-1.8,.29),y+U(-.2,.17),.348,U(.79,2.36))
for i in range(49):
 y=U(-8.3,3.91);x=bank(y)-U(.11,2.08)
 flowers(x,y,.384,U(.14,.4),6,pick(['ffffdc','ffba27','ff9971','fffbd0']))
for i in range(18):
 y=-6.5+i*.59;box(-6.38+.18*cos(y),y,.385,1.404,.572,.05,'~ae9872',.021,be=.028)
bike(-5.94,1.52,.4)
box(-11.003,.25,.223,11.03,24,.332,'~8e9a45')
for i in range(135):tuft(U(-9.63,-7.24),U(-4.3,5.3),.396,U(.65,1.85))
for i in range(18):flowers(U(-9.57,-7.41),U(1.3,4.25),.369,.31,7)
# 木平台
def pier():
 for j in range(18):
  X=-5.412+j*.33
  box(X,-1.114,.431,.319,3.694+U(-.092,.091),.17,'~'+pick(['b9814f','a77544','be8e57','b88851','cca170']),.002,be=.024)
  for k in [-1,1]:
   for off in [-.09,.09]:cyl(X+off,-1.114+1.419*k,.522,.015,.016,'453325')
  for i in range(15):
   Y=U(-2.76,.394);xx=X+U(-.14,.14)
   patch([(xx,Y,.517),(xx+.007,Y,.517),(xx+.008,Y+U(.096,.37),.517)],pick(['755032','835134','f4bc76']))
 for k in [-1,1]:
  Y=-1.114+1.714*k
  box(-2.644,Y,.277,6,.147,.2,pine)
  for x in [.114,-2.267,-4.568]:
   cyl(x,Y,.337,.139,1.087,pine)
   cyl(x,Y,.88,.115,.012,'ce9057')
   for i in range(4):circ(x,Y,.629+i*.038,.142,.021,'dbb377')
pier()
# 取既有主角的头身，重建坐姿和持竿动作
def fisher(x,y,a,shirt,bag,cap,swatch):
 z=.521
 def p(u,v,h):return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+h)
 seat(x,y,z,a,swatch)
 src=ast.get_source_segment(base,next(f for f in ast.parse(base).body if getattr(f,'name',None)=='human'))
 src=src.replace('def human','def body').replace('else .81\n leg','else .974\n leg').replace('leg=.54 if toy else .625 if pix else .68 if ink else .81','leg=.565').replace('s*Z-(.129 if y<-2.4 else 0)','s*Z+.521')
 src=src[:src.index(' for k in [-1,1]:')]+src[src.index(' el(0,0,leg,.224'):]
 src=src[:src.index('  v=(k*.316')]+src[src.index(' el(0,0,leg+.576'):]
 src=src[:src.index('   limb((k*.314')]+src[src.index(' if cap:\n  el'):]
 ctx=globals().copy();exec(src,ctx)
 ctx['body'](x,y,a,shirt,'39485c',bag,cap,scale=.995 if bag else 1.014,walk=0)
 for k in [-1,1]:
  K=p(.154*k,-.449,.533); F=p(.158*k,-.563,.149)
  rod(p(.114*k,-.03,.591),K,.109,'39485c');ball(*K,.111,.11,.107,'39485c')
  rod(K,F,.093,'39485c')
  box(*p(k*.158,-.63,.059),.206,.341,.079,milk,a,.041)
  shoe=ball(*p(k*.158,-.63,.11),.101,.169,.085,'b74f2c' if bag else navy);shoe.rotation_euler.z=a
  E=p(k*.29,-.136,.785); H=p(.063*k,-.475+k*.086,.897+.013*k)
  rod(p(.214*k,-.011,1.039),E,.102,shirt);ball(*E,.104,.106,.108,shirt)
  rod(E,H,.088,shirt);ball(*H,.082,.089,.083,'f3ab77')
 # 钓线和鱼漂
 def R(t):return p(.06,-.121-t*3.24,.812+1.37*t-.575*t*t)
 for j in range(16):
  rod(R(j/16),R((j+1)/16),.035-j*.0018,('572b20' if j<3 else 'dd6237' if j in [4,7,11] else '26323a'))
 ball(*p(.06,-.358,.824),.082,.069,.077,steel)
 A=R(1);B=p(.058,-4.212,-.505)
 curve([(A[0]+(B[0]-A[0])*i/24,A[1]+(B[1]-A[1])*i/24,A[2]+(B[2]-A[2])*(i/24)**1.52)for i in range(25)],.0055,'e6dcbc')
 X,Y=B[0:2]
 cyl(X,Y,.12,.013,.252,'fffbdb')
 ball(X,Y,.052,.038,.037,.074,'ff4318');cyl(X,Y,.25,.02,.085,'+ff5617')
 for i in [1,2,4]:circ(X,Y,.016,i*.134,.008 if i<3 else .005,'b9eee0')
fisher(-.764,-1.991,1.446,'fca928',True,False,'cc7644')
fisher(-.936,-.219,1.754,'4b9b90',False,'ed9944','348186')
# 柳枝
for i in range(35):
 x=-7.27+U(-1.05,1.95);y=U(.5,2.94);Z=U(1.36,3.26)
 pts=[]
 for j in range(21):
  h=Z+(5.61-Z)*j/20;X=x+sin(j*.21)*.083+.25*(1-j/20);Y=y+cos(j*.33)*.065
  pts.append((X,Y,h))
  for k in [-1,1]:
   leaf(X,Y,h,U(-.33,.33)+(pi if k<0 else 0),.029,U(.04,.144),U(-.31,-.134),pick(['529333','9aae33','bcd643','9fba43','38794b','649b3a']))
 curve(pts,.007,'517536')

light(-2.15,5.26,1.68,37)
# 近岸水生植物
def lily(x,y,r):
 z=U(.016,.036)
 c=pick(['5c883d','629c4c','98b447','3d8356','72a63f','93b353'])
 a=U(0,T)
 for j in range(17):
  u=a+j*T/18;v=u+T/18
  patch([(x,y,z),(x+r*cos(u),y+r*sin(u),z+.015),(x+r*cos(v),y+r*sin(v),z+.015)],c)
 if U(0,1)<.159:
  for j in range(14):
   leaf(x,y,z+.028,j*2.4,.059,.157-j*.007,.067+.01*j,pick(['ffc9cd','f38b94','fff3e3','ff9ba5']))
  ball(x,y,.15,.036,.036,.046,gold)
for X,Y in [(-2.65,-4.64),(-3.475,-3.47),(-1,-5.93),(5.563,2.15),(7.32,-2.67),(6.11,-3.37),(-2.744,3.298)]:
 for k in range(27):
  d=U(0,1.52);a=k*2.4
  lily(X+cos(a)*d,Y+sin(a)*d*.77,U(.086,.311))
for X,Y in [(-3.715,-4.6),(-3.63,-3.59),(-3.91,1.86),(5.94,3.64),(-2.26,3.666)]:
 for i in range(11):
  x=X+U(-.3,.3);y=Y+U(-.34,.34);h=U(.47,1.13)
  rod((x,y,0),(x+.035,y,h),.009,'719453')
  rod((x+.028,y,h-.215),(x+.035,y,h),.031,'973e15')
  tuft(x,y,0,2)
# 白鸭与波纹
def duck(x,y,s):
 def p(u,v,w):return (x+s*u,y+s*v,w*s)
 ball(*p(0,0,.112),.304*s,.176*s,.139*s,'fff5da')
 ell(p(.164,0,.092),p(.229,0,.359),.089*s,'fff6e1')
 ball(*p(.224,0,.372),.119*s,.112*s,.125*s,'fffdf3')
 ball(*p(.366,-.024,.355),.115*s,.068*s,.034*s,'ff9220')
 ball(*p(.267,-.099,.397),.016*s,.016*s,.018*s,'271e1b')
 ell(p(-.109,0,.11),p(-.354,.048,.268),.081*s,'fff3e0')
 ball(*p(-.042,-.118,.137),.195*s,.066*s,.101*s,'ffe5bc')
 for i in range(2):
  for k in [-1,1]:curve([p(.2-u*.079-i*.093,k*(.138+.043*u+.071*i),.009) for u in range(14)],.008,'99dfce')
duck(4.251,2.908,1.07);duck(3.234,2.836,.74);duck(2.839,3.41,.653)
# 逆光碎金
for i in range(670):
 x=U(-4,9);y=U(-8,6)
 if x<.7 and y>-3 and y<.9:continue
 if x<bank(y)+.3 or y>4.11:continue
 t=U(.025,.142);c=pick(['6ab0a3','82beb2','91c9b0','4c9f99','47a098','479392'])
 if U(0,1)<.092 or (abs(x+.32*y-.038)<.89 and U(0,1)<.54):
  c=pick(['+ffd178','+ffebae','+fff1c5','e9edbf']);t*=1.17
 patch([(x-t,y-t*.38,.011),(x+.022,y+.019,.012),(x+t,y+t*.42,.011),(x-.014,y-.014,.011)],c)
for i in range(45):
 tuft(5.6+U(-1.65,1.54),-5.43+U(-1.55,1.05),0,U(1.83,3.96))
# 茶杯、鱼桶、背包和点心盒
cyl(-1.626,-1.133,.761,.217,.461,'377884',pot);circ(-1.626,-1.133,.991,.219,.022,milk);cyl(-1.626,-1.133,.994,.194,.012,'203f51')
box(-2.773,-1.521,.76,.841,.486,.482,'3f8a91',be=.07)
box(-2.773,-1.521,1.024,.879,.501,.116,milk,be=.057)
box(-2.773,-1.79,.963,.139,.063,.171,'344956',be=.021)
for i in range(2):
 cyl(-3+i*.304,-1.521,1.166,.075,.178,'f45432' if i else 'fdaf38')
 cyl(-3+i*.304,-1.521,1.256,.077,.014,steel)
cyl(-1.993,.177,.69,.286,.338,rail,pot);circ(-1.993,.177,.856,.288,.017,cream)
ball(-1.993,.177,.922,.296,.283,.088,'fba42a')
