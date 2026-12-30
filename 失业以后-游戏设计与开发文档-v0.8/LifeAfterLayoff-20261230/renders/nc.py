from pathlib import Path
import sys,ast
base=Path('renders/c23scene.py').read_text(encoding='utf8')
exec(base[:base.index('# 铺路')])
name=style
out=root/'renders'/'nanchuan'
out.mkdir(exist_ok=True)
style='NC_'+name
for f in ast.parse(base).body:
 if isinstance(f,ast.FunctionDef) and f.lineno>96:
  exec(ast.get_source_segment(base,f).replace('s*Z-(.129 if y<-2.4 else 0)','s*Z').replace('range(113)','range(57)'))
scaleCam=16;az=30;el=56;target=(0,0,1.42);light=5;fill=1;solar=(1,.79,.55);skycolor=(.49,.714,1.,1);direction=(.9,.45,-1.03)
def lamp(x,y,z,power=33,c='ffac55',r=.46):
 l=b.data.lights.new('glow','POINT');l.energy=power;l.color=rgb(c)[:3];l.shadow_soft_size=r
 o=b.data.objects.new('lamp',l);sc.collection.objects.link(o);o.location=(x,y,z)
def floor(x,y,w,h,tile=1,col='a3937e',colors=['d6c6b0','c8c0ab','c0b59e','cec6ba']):
 box(x,y,-.089,w,h,.134,'~'+col)
 for i in range(round(w/tile)):
  for j in range(round(h/tile)):
   box(x-w/2+(i+.5)*tile,y-h/2+(j+.5)*tile,-.04,tile-.014,tile-.014,.08,'~'+pick(colors))
def hero(x=0,y=-.6,a=3.0):
 human(x,y,a,'f9a726','36475b',True,walk=.151)
 for i in range(32):
  t=pi*i/16
  rod((x+.516*cos(t),y+.516*sin(t),.039),(x+.516*cos(t+pi/16),y+.516*sin(t+pi/16),.039),.019,'+ffdf8a')
def npc(x,y,a=0,c=None,h=False,w=.098):
 human(x,y,a,c or pick([milk,'489e9e','d65536','bb7967','5a8b94','c8b99a','f39d55','85a976','576697']),cap=h,scale=U(.89,1.015),walk=w)
def table(x,y,w,d,h=.82,c='b97747'):
 box(x,y,h-.05,w,d,.1,c,be=.026)
 for a in [-1,1]:
  for j in [-1,1]:box(x+a*(w*.5-.093),y+j*(d*.5-.078),h/2,.081,.081,h-.06,'60413a')
def carton(x,y,z=0,s=1):
 box(x,y,z+.275*s,.74*s,.62*s,.55*s,'~b88554',be=.023)
 box(x,y-.313*s,z+.275*s,.108*s,.012,.55*s,'eace93')
 box(x,y,z+.555*s,.11*s,.625*s,.012,'dfc58b')
 box(x-.18*s,y-.317*s,z+.18*s,.142*s,.011,.106*s,milk)
def books(x,y,z,n):
 for i in range(n):
  X=x+i*.111;h=U(.25,.42)
  box(X,y,z+h/2,.103,.25,h,pick([red,navy,'488485',milk,'d9b056','d4815c']))
  box(X,y-.128,z+.065,.085,.008,.024,milk)
def monitor(x,y,z,s=1,c='346b82'):
 box(x,y,z+.023,.43*s,.26*s,.048,black,be=.016)
 box(x,y,z+.164*s,.068*s,.079*s,.3*s,black)
 box(x,y,z+.44*s,.94*s,.099*s,.584*s,'263641',be=.031)
 box(x,y-.051*s,z+.44*s,.865*s,.012,.493*s,c)
 if c!='161c2c':
  for i in range(7):box(x-.232*s,y-.061*s,z+(.6-i*.046)*s,U(.06,.32)*s,.007,.012*s,pick([milk,'71c3bf','cad567']))
  box(x+.193*s,y-.061*s,z+.51*s,.293*s,.008,.225*s,'80adb1')
 box(x,y-.32*s,z+.024,.61*s,.176*s,.046,'37404c',be=.008)
 for i in range(3):box(x,y-(.27+i*.049)*s,z+.049,.58*s,.021,.009,'89999a')
 ball(x+.41*s,y-.32*s,z+.04,.063*s,.084*s,.038,black)
def car(x,y,c,z=-.13):
 box(x,y,z+.61,4.14,1.81,.73,c,be=.28)
 box(x-.13,y,z+1.06,2.52,1.64,.77,'364d61',be=.35)
 box(x-.12,y,z+1.45,2.26,1.47,.112,c,be=.105)
 for k in [-1,1]:
  box(x,y+k*.82,z+1.19,.11,.08,.51,c)
  box(x-2.055,y+.59*k,z+.736,.06,.36,.15,'ffe4a3')
  box(x+2.055,y+.59*k,z+.736,.06,.36,.15,red)
  for t in [-1,1]:
   for w,d,col in [(.352,.141,black),(.206,.157,steel),(.092,.166,black)]:rod((x+k*1.307,y+t*.827-d,z+.37),(x+k*1.307,y+t*.827+d,z+.37),w,col)
def bench(x,y):
 for k in [-1,1]:box(x+.87*k,y,.275,.093,.53,.52,black);box(x+.87*k,y+.23,.68,.069,.061,.77,black)
 for j in range(4):box(x,y-.217+.144*j,.53,2.22,.128,.071,wood,be=.022)
 for j in range(2):box(x,y+.24,.77+.15*j,2.22,.07,.131,wood,be=.018)
def lamps(x,y,h=4):
 cyl(x,y,h/2,.058,h,'2b494d');cyl(x,y,.23,.145,.46,navy)
 rod((x,y,h),(x,y-.81,h+.27),.056,navy);box(x,y-1,h+.25,.32,.6,.105,navy);box(x,y-1,h+.19,.31,.55,.03,'+ffedc8')
exec((Path('renders')/('nc_'+name+'.py')).read_text(encoding='utf8'))
end=base[base.index('cam=b.data'):]
exec(end[:end.index("print('start")])
camera.rotation_euler=(rad(el),0,rad(az));cam.ortho_scale=scaleCam
camera.location=Vector(target)+camera.rotation_euler.to_matrix()@Vector((0,0,68))
sun.energy=light;sun.color=solar;o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
sky.inputs[0].default_value=skycolor;sky.inputs[1].default_value=fill
sc.cycles.samples=3 if test else (14 if name in ['night','room'] else 9)
sc.render.resolution_x=960 if test else 2176;sc.render.resolution_y=sc.render.resolution_x*9//16
print('start',style,len(sc.objects),sc.cycles.device,flush=True)
b.ops.render.render(write_still=True)