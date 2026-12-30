s=Path('renders/nc_market.py').read_text(encoding='utf8')
exec(s[s.index('def produce'):s.index('for k in range(3):\n x=-6.17')])
def shopfront(x,y,w,t,col='9e3321',shade='257571'):
 box(x,y+2,1.99,w,4,4,plaster)
 for k in [-1,1]:
  box(x+k*(w/2-.148),y-.09,1.996,.21,.275,3.99,pine)
  box(x+k*(w/2-.148),y-.092,.259,.29,.35,.54,'~858177')
 box(x,y-.007,1.502,w-.52,.134,3.017,'252c31')
 for i in range(9):
  X=x+(i-4)*(w-.54)/9
  box(X,y-.142,1.384,(w-.54)/9-.036,.068,2.684,pick(['4a5758','31444a','494435','343839']))
  box(X,y-.183,.59,(w-.54)/9-.047,.017,1.067,'~70412b')
 box(x,y-.18,3.391,w-.46,.129,.855,pine)
 sign(x,y-.255,3.39,w-.55,.756,t,col,milk,border=1)
 roof(x,y+1.99,4.15,w+.024,2.674)
 if shade:awning(x,y-.31,w-.45,shade,'f7d89c')
 else:
  for k in [-1,1]:
   redlamp(x+k*(w*.5-.429),y-.504,2.82,1.27)
   light(x+k*(w*.5-.431),y-.672,2.524,26)
 for z in [.169,2.722]:
  box(x,y-.19,z,w-.41,.334,.149,pine)
def parasol(x,y,z,r,c):
 cyl(x,y,z/2,.038,z,pine)
 for i in range(16):
  a=T*i/16;a1=T*(i+1)/16
  patch([(x,y,z+.34),(x+cos(a)*r,y+sin(a)*r,z),(x+cos(a1)*r,y+sin(a1)*r,z)],c if i%4!=1 else milk)
  rod((x,y,z+.348),(x+cos(a)*r,y+sin(a)*r,z),.009,cream)
  patch([(x+r*cos(t),y+r*sin(t),z-h)for t,h in [(a,0),(a,.147),(a1,.147),(a1,0)]],c if i%4!=1 else milk)
def tea(x,y):
 cyl(x,y,.337,.137,.691,pine);cyl(x,y,.728,.695,.113,'~ad713c')
 for i in range(3):
  a=T*i/3
  X=x+.428*cos(a);Y=y+.428*sin(a)
  cyl(X,Y,.853,.076,.131,milk);cyl(X,Y,.923,.063,.008,'9a5b26');circ(X,Y,.886,.078,.007,navy)
 ball(x,y,.907,.184,.175,.155,'8e3f21')
 cyl(x,y,1.04,.122,.038,'89342a')
 ball(x,y,1.09,.046,.046,.042,pine)
 rod((x+.086,y,.91),(x+.325,y,1.016),.065,'9b4927',cone)
 circ(x-.14,y,.966,.107,.023,'924924',1)
def bun(x,y,h):
 for j in range(3):
  cyl(x,y,h+.104+j*.148,.414,.141,'ce8941');circ(x,y,h+.17+j*.148,.411,.018,'7f5026')
 for i in range(8):
  X=x+.278*cos(i*T/8);Y=y+.271*sin(i*T/8)
  ball(X,Y,h+.56,.111,.105,.096,milk);ball(X,Y,h+.64,.047,.04,.039,milk)
 ball(x,y,h+.564,.113,.119,.113,milk)
def plants(x,y):
 for i in range(4):plant(x+U(-.4,.388),y+U(-.447,.48),U(.57,1.29))
def lane():
 floor(0,1,32,28,1,'8e7d6a',['baac92','bdab97','cebeab','b4ab95'])
 pebbles(0,-1.2,18,6,148)
 for k in [-1,1]:
  tree(10.096*k,-1.874,4.008)
  tree(k*8.86,-6.04,3.178)
