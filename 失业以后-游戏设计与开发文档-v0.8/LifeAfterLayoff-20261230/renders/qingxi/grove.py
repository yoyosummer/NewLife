scaleCam=13.3;el=51;az=28;direction=(.66,.44,-1.39)
ground('879245')
for x in range(-10,11):
 box(x,.47*sin(.71*x),-.04,1.1,3.08,.099+.00063*x,'~caa86e',a=.1*sin(x))
for k in [-1,1]:
 for i in range(170):
  x=U(-9,9);y=U(1.34,6)*k+.47*sin(.71*x)
  for a in range(4):tuft(x+U(-.27,.27),y+U(-.22,.22),0,U(.7,1.85))
  if i%5==1:flowers(x,y,0,.26,7,pick(['fffcdb','ffbc32','fff9bc']))
pebbles(0,0,15,2.08,239)
def citrus(x,y,s):
 cyl(x,y,.694*s,.102*s,1.36*s,pine)
 for j in range(10):
  a=j*2.4;r=U(.71,1.23)*s;X=x+r*cos(a);Y=y+r*sin(a);Z=U(1.41,2.59)*s
  rod((x,y,.74*s),(X,Y,Z),.043*s,pine)
  for k in range(3):
   u=X+U(-.41,.41)*s;v=Y+U(-.43,.43)*s;w=Z+U(-.16,.4)*s
   ball(u,v,w,.619*s,.579*s,.46*s,pick(['315633','437130','416934','2b6040']),True)
   for h in range(86):
    t=U(-1,1);a=U(0,T);r=(1-t*t)**.5*s;dx=cos(a)*r;dy=sin(a)*r
    xx=u+.527*dx;yy=v+.497*dy;zz=w+.417*t*s
    leaf(xx,yy,zz,a+U(-.7,.7),.089*s,.229*s*r,(t*.204+U(-.116,.13))*s,pick(['39803d','91ad36','418e42','698b26','a6b629']) if t>.11 else pick(['2e6939','337a46','558f36','236439']))
    if h%28==2 and t<.68:
     ball(xx+.153*dx,yy+.161*dy,zz-.066*s,.135*s,.131*s,.134*s,pick(['ff9810','fc6c10','ed660b','ffc42c']))
     leaf(xx+.16*dx,yy+.15*dy,zz+.067*s,a,.033,.11,.047,'367734')
for x,y,s in [(-6,2.45,1.31),(-1.88,2.66,1.13),(2.31,3.08,1.161),(6.5,2.86,1.361),(6.78,-3.45,.912),(-4.46,-4.41,1.127),(-.82,-6.36,.997),(-7.95,-1.24,1.016)]:citrus(x,y,s)
clouds(-10,6.9,6)
for x in [-3.04,-2.38]:
 rod((x,.39,.01),(x-.14,1.54,2.59),.039,rail)
for i in range(8):
 X=-3.04-.014*i
 rod((X,.46+.142*i,.18+.32*i),(X+.687,.46+.142*i,.18+.32*i),.041,'d19d61')
here(-.667,-.37,-2.48)
for i in range(3):crate(.955+i*1.05,-1.05+.32*i,0,'ff9810 fe7e08 ffc224')
crate(3.066,-.427,.465,'ff9517 fe7111')
basket(-1.481,-.813)
for i in range(21):
 X=U(-3.49,3.99);Y=U(.56,2.04)
 ball(X,Y,.074,.103,.101,.091,'fe8f0c')
fence(-2.04,-3.658,6);edge(.735,-3.6,6.12,.58,66,1.32)
board(3.01,1.28,'橘园')
