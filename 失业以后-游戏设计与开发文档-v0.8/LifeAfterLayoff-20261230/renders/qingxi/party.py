exec((qx/'townkit.py').read_text(encoding='utf8'))
yard=(qx/'yard.py').read_text(encoding='utf8')
exec(yard[:yard.index('cat(1.105')].replace("(-4.92,-5.66,2.9)","(-6.4,-5.8,2.8)"))
exec(yard[yard.index('for i in range(17):',yard.index('chick(1.93')):])
scaleCam=12.564;target=(.921,-.72,1.233);el=56;az=23;power=.699;solar=(.32,.544,1);fill=.186;direction=(-.674,.538,-1.762)
for x in [-3.27-1.15,-3.27+1.15]:
 light(x,1.14,2.19,112)
 ball(x,1.609,2.584,.196,.199,.245,'+ff5214')
for j in [-1,1]:
 X=-3.27+j*8.94*.313
 for i in range(6):
  for k in range(2):
   box(X+(i-2.5)*.2875,1.986,1.69+.347*k,.212 if i in (0,2,3,5) else .248,.016,.285,'+ff9f30' if (i+k)%3 else '+ffd95f')
 light(X,1.587,1.738,58)
# 灯串
lamp_src=(qx/'camp.py').read_text(encoding='utf8')
exec(lamp_src[lamp_src.index('def string'):lamp_src.index('for x,y in [(-5.41')].replace('k/16','k/24').replace('k/16','k/24').replace('range(17)','range(25)').replace('Z-.3,39','Z-.3,19'))
for x,y in [(-4.236,-1.011),(5.564,1.567),(4.81,-3.21)]:
 cyl(x,y,1.682,.039,3.369,pine)
string(-4.236,-1.011,5.564,1.567,3.366)
string(5.564,1.567,4.81,-3.21,3.366)
# 烧烤
X=.038;Y=-1.792
for i in [-1,1]:
 for j in [-1,1]:box(X+i*.611,Y+j*.26,.408,.043,.044,.788,navy)
box(X,Y,.814,1.477,.699,.271,black,be=.057)
for j in range(4):
 for i in range(16):ball(X-.64+i*.086,Y-.192+j*.12,.952,.061,.067,.049,pick(['+ff5c12','+ff7418','+ff4409','54221a']))
for i in range(22):box(X-.68+i*.064,Y,1.004,.014,.698,.016,steel)
for i in range(8):
 x=X-.561+i*.146
 rod((x,Y-.473,1.059),(x,Y+.29,1.062),.012,cream)
 for j in range(5):box(x,Y+.241-j*.096,1.064,.092,.087,.092,pick(['ca5217','ff9220','81af45','ffdf52']),.1,.046)
light(X,Y,1.232,61)
here(.237,-.782,-.046)
fish=(qx/'river.py').read_text(encoding='utf8')
exec(fish[fish.index('def fisher'):fish.index(' # 钓线')].replace('z=.521','z=.006').replace('s*Z+.521','s*Z+.006').replace(' seat(x,y,z,a,swatch)',''))
fisher(3.54,.298,-.72,'459284',False,'ffd490',None)
fisher(3.4,-1.47,2.98,'da5329',False,None,None)
npc(1.543,-2.334,-2.556,'8ca2ac',False,0)
light(2.72,-.639,2.266,103)
light(1.222,-3.133,1.964,62)
for k in range(6):
 x=1.183+k*.812;y=-3.523
 cyl(x,y,.96,.078,.207,'+ffbf29')
 light(x,y,.986,7)
for i in range(71):
 X=U(-5,5);Y=U(-4,2)
 if X<-1.31 or Y<-2.99:ball(X,Y,U(.4,1.871),.014,.014,.014,'+fff683')
