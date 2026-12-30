from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageEnhance
import numpy as np, cv2,sys,math,os
from pathlib import Path
src=Path('renders');dest=Path('LifeAfterLayoff');dest.mkdir(exist_ok=True)
W,H=1920,1080
def ui(im,style):
 S=2
 lay=Image.new('RGBA',(W*S,H*S))
 d=ImageDraw.Draw(lay)
 def co(p):return tuple(round(a*S) for a in p)
 def rr(p,r,col,stroke=None,sw=1):
  d.rounded_rectangle(co(p),radius=r*S,fill=col,outline=stroke,width=sw*S)
 def oval(p,col,stroke=None,sw=1):d.ellipse(co(p),fill=col,outline=stroke,width=sw*S)
 def poly(p,c):d.polygon([co(a) for a in p],fill=c)
 def ln(p,c,w=2):d.line([co(a) for a in p],fill=c,width=w*S,joint='curve')
 def txt(x,y,s,sz,col,anchor='lm',font='msyhbd.ttc'):
  f=ImageFont.truetype('C:/Windows/Fonts/'+font,round(sz*S))
  b=f.getbbox(s); dx=0 if anchor=='lm' else (b[2]-b[0])/2 if anchor=='mm' else b[2]-b[0]
  d.text(co((x-dx,y-(b[3]+b[1])/(2*S)) if anchor=='lm' else (x-dx/S,y-(b[3]+b[1])/(2*S))),s,font=f,fill=col)
 white='#fff8e4';dark='#202b30';panel='#17242cec';yellow='#ffd267';sub='#bac9c6'
 def card(p,r=17):
  a,b,x,y=p
  rr((a,b+4,x,y+4),r,'#00000037');rr(p,r,panel,'#fdf1cf44',1)
 card((38,34,367,117),20)
 for i in range(8):
  a=i*math.pi/4
  ln([(82+math.cos(a)*r,75+math.sin(a)*r) for r in [18,24]],yellow,3)
 oval((69,62,95,88),yellow)
 txt(122,75,'08:30',35,white)
 ln([(240,57),(240,94)],'#728080',1)
 txt(263,75,'第 7 天',24,yellow)
 # 调整留白
 #txt(354,75,'周一',18,white,'mm')
 card((1506,34,1882,117),20)
 oval((1531,57,1569,95),yellow);oval((1535,61,1565,91),None,'#dc9a39',2)
 txt(1550,76,'¥',22,'#954b19','mm')
 txt(1580,75,'2,680',31,white)
 ln([(1688,57),(1688,94)],'#728080',1)
 poly([(1724,55),(1709,78),(1721,78),(1718,96),(1739,70),(1727,70),(1733,55)],'#8de3ae')
 for j in range(8):rr((1751+j*13,66,1761+j*13,85),2,'#90e3a8' if j<6 else '#51615d')
 card((38,946,401,1042))
 rr((60,970,108,1018),12,'#ffc765')
 ln([(70,992),(84,980),(98,992)],dark,4)
 ln([(74,991),(74,1006),(94,1006),(94,991)],dark,3)
 rr((82,997,86,1006),1,dark)
 txt(126,978,'房租还有 3 天到期',23,white)
 txt(126,1012,'应付  ¥1,500',19,yellow)
 # 快捷物品和手机
 card((1596,957,1882,1042))
 for j,t in enumerate(['手机','背包','地图']):
  x=1646+93*j
  if j==0:
   rr((x-11,970,x+11,1002),5,None,white,3);ln([(x-4,996),(x+4,996)],white,2)
   oval((x+5,965,x+17,977),'#ef7050')
  if j==1:
   rr((x-6,968,x+6,981),5,None,white,2);rr((x-15,973,x+15,1002),7,dark,white,3);rr((x-10,988,x+10,1001),3,None,white,2)
  if j==2:
   ln([(x-17,975),(x-6,970),(x+6,974),(x+17,969),(x+17,997),(x+6,1002),(x-6,998),(x-17,1003),(x-17,975)],white,2)
   for a in [-6,6]:ln([(x+a,974),(x+a,998)],white,2)
  txt(x,1020,t,16,white,'mm')
 # 主角与交互点
 x,y=1069,509
 card((x-102,y-30,x+102,y+30),15)
 rr((x-89,y-18,x-53,y+18),8,yellow)
 txt(x-71,y,'E',22,dark,'mm');txt(x-38,y,'查看招工',24,white)
 poly([(x-10,y+29),(x+10,y+29),(x,y+40)],panel)
 im=Image.alpha_composite(im.convert('RGBA'),lay.resize((W,H),Image.Resampling.LANCZOS))
 return im.convert('RGB')
names={'pixel':'A-Pixel','ink':'B-Ink','toy':'C-Miniature','real':'D-Urban'}

def grade(a,sat,contrast,tint):
 l=(a*np.array([.25,.65,.1])).sum(axis=2)[:,:,None]
 a=l+(a-l)*sat
 return np.clip((a-123)*contrast+123+np.array(tint),0,255).astype('uint8')
def go(style,preview=''):
 rng=np.random.default_rng(16)
 a=np.array(Image.open(src/(style+preview+'.png')).convert('RGB')).astype('float32')
 yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]].astype('float32')
 u=xx/a.shape[1];v=yy/a.shape[0]
 lum=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
 a=a+((1-lum/255)**2)[:,:,None]*[-3,4,10]
 a=a*(1-.18*((u-.5)**2+(v-.5)**2))[:,:,None]
 if style=='toy':
  a=grade(a,1.27,1.09,[5,1,1]).astype('float32')
  a+=cv2.GaussianBlur(np.maximum(a-203,0),(0,0),10)*.39
  f=np.clip((np.abs(v-.515)-.23)*3.95,0,1)[:,:,None]**1.65
  a=a*(1-f)+cv2.GaussianBlur(a,(0,0),9)*f
 if style=='real':
  a=grade(a, .88,1.16,[10,4,0]).astype('float32')
  a+=cv2.GaussianBlur(np.maximum(a-170,0),(0,0),13)*.45
  a+=np.clip(1-u*1.5-v*.87,0,1)[:,:,None]**2*[75,51,25]
  a+=rng.normal(0,3.8,lum.shape)[:,:,None]
  a=cv2.detailEnhance(np.clip(a,0,255).astype('uint8'),sigma_s=9,sigma_r=.14)
 if style=='ink':
  a=grade(a,1.14,1.14,[11,6,1])
  a=cv2.bilateralFilter(a,7,48,5)
  a=cv2.pyrMeanShiftFiltering(a,5,21)
  g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
  edges=cv2.Canny(cv2.GaussianBlur(g,(5,5),.85),42,85)
  ink1=cv2.dilate(edges,np.ones((3,3),'uint8'))
  ink2=cv2.Canny(g,29,60)
  w=cv2.GaussianBlur(np.maximum(ink1*.94,ink2*.77),(3,3),.55)[:,:,None]/255
  a=a.astype('float32')
  a+=np.clip((a%24-12)*2.8,-10,10)*-.82
  a=a*.87+np.array([255,235,191])*.13
  a=a*(1-w)+np.array([60,43,48])*w
  def tex(s):
   return cv2.resize(rng.standard_normal((a.shape[0]//s,a.shape[1]//s)).astype('float32'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
  a=cv2.remap(a,xx+tex(8)*.67+tex(2)*.24,yy+tex(9)*.74+tex(3)*.28,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  a+=(tex(1)*4.8+tex(17)*2.9+tex(50)*2.1)[:,:,None]
 if style=='pixel':
  a=grade(a,1.29,1.25,[-5,0,6])
  a=cv2.resize(a,(640,360),interpolation=cv2.INTER_AREA)
  a=cv2.bilateralFilter(a,5,34,2)
  g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
  ed=(cv2.dilate(g,np.ones((3,3),'uint8'))-g)>49
  a[ed]=np.clip(a[ed]*.47+[15,10,26],0,255)
  a=np.maximum(a,[33,29,53])
  a=np.asarray(Image.fromarray(a.astype('uint8')).quantize(colors=78,method=0,dither=0).convert('RGB'))
 im=Image.fromarray(np.uint8(np.clip(a,0,255))).resize((W,H),Image.Resampling.NEAREST if style=='pixel' else Image.Resampling.LANCZOS)
 # 早饭蒸汽
 steam=Image.new('L',im.size);ds=ImageDraw.Draw(steam)
 for sx,sy in [(656,375),(727,403),(788,436)]:
  for j in range(8):
   ph=rng.random()*6.28
   pts=[(sx+j*4+math.sin(t*.084+ph)*9-t*.29,sy-t) for t in range(0,86,3)]
   ds.line(pts,fill=95+int(35*rng.random()),width=7)
 steam=steam.filter(ImageFilter.GaussianBlur(12 if style!='pixel' else 6))
 if style=='pixel':steam=steam.resize((640,360)).point(lambda p:int(p/17)*17).resize(im.size,0)
 im=Image.composite(Image.new('RGB',im.size,(255,249,223)),im,steam)
 im=ui(im,style)
 im.save(dest/(names[style]+preview+'.png'))
 im.resize((960,540)).save(src/(style+'-check.jpg'),quality=92)
if __name__=='__main__':
 for s in sys.argv[1:]:go(s.replace('test',''),'test' if s.endswith('test') else '')

