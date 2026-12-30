from pathlib import Path
s=Path('street.py').read_text(encoding='utf8')
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
rep("real=style=='real'","real=True")
rep(".26 if toy or real else .06",".125")
rep("3.0;noise.inputs", "2.2;noise.inputs")
rep("[.38,1.14]","[.63,1.11]")
rep("=.55;bump","=.32;bump")
rep("sun.angle=.17 if toy else .07","sun.angle=.103")
rep("(.95,.62,-.91)","(.96,.6,-1.085)")
rep("=(1,.833,.599)","=(1,.787,.509)")
rep("(.54,.71,1.,1)","(.49,.714,1.,1)")
rep("=.77 if real else 1.15","=1.04")
rep("5.6 if real","5.45 if real")
rep("else 2304","else 2560")
rep("else 12 if toy","else 13 if toy")
rep("else .885","else .81")
rep("else .79","else .81")
rep("1.09 if bag","1.105 if bag")
rep("2.77,'ffb217','33455a'","3.04,'f9a726','36475b'")
rep("walk=.202","walk=.153")
rep("skin='f3b585',hair='272434'","skin='e9a97c',hair='342831'")
rep("  if cap:".lstrip(),"if cap:") if False else None
rep(" if cap:", """ if bag or not cap:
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
 if cap:""")
rep("cyl(x,y,.27*s","cyl(x,y,.27*s")
rep("for x in [-4.3,.52]:","for x in [-4.3,.52]:")
rep("  ball(x,y","  ball(x,y") if False else None
rep("box(X,y-.55,2.77,w/n+.002,1.27,.065,c,rx=.34)","""box(X,y-.55,2.77,w/n+.002,1.27,.065,'~'+c,rx=.34)
  rod((X-w/n/2,y,3.012),(X-w/n/2,y-1.14,2.608),.009,'f7bc7d' if x>-5 else 'c9e2bd')
  box(X,y-1.177,2.39,w/n+.001,.014,.022,'f7c388' if x>-5 else 'bfe2c2')""")
rep("red='dc4124'","red='ca4025'")
rep("'e34825','ffd18a'","'dd4d29','ffda9b'")
rep("'ffb628'","'f5b441'")
rep("box(x,y-.18,3.4","box(x,y-.18,3.4")
# 一次生成每棵树的叶片网格
s=s[:s.index(' for i in range(9):',s.index('def tree('))]+"""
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
"""+s[s.index('tree(-7.74'):]
rep("tree(-2.87,-9.12,3.27)","tree(-3.22,-9.26,3.37)")
rep("tree(9.66,-1.18,4.25)","tree(10.08,-1.18,4.35)")
rep("tree(11.98,-6.8,3.1)","tree(11.98,-6.8,3.04)")
rep("cam=b.data", """# 住宅晾衣杆，布料和墙角植物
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
cam=b.data""")
Path('renders/c23scene.py').write_text(s,encoding='utf8')
