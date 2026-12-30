from pathlib import Path
import sys
out=Path('renders/qingxi')
sys.path.insert(0,str((out/'lib').resolve()))
import cv2,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
dst=Path('LifeAfterLayoff/Qingxi')
dst.mkdir(exist_ok=True)
W,H=1920,1080
base=Path('renders/paint_c23.py').read_text(encoding='utf8')
post=base[base.index('a=np.array(raw)'):base.index('# 蒸汽')]
post=post.replace('1.167','1.125').replace('stroke*.63,fine*.59','stroke*.50,fine*.42').replace('col(81,60,25)','lightcolor').replace('1.095','1.076').replace('a+=channel(paper(1)*3.39','a+=channel(paper(1)*2.6')
source=Path('finish.py').read_text(encoding='utf8')
hud=source[source.index('def ui('):source.index("names=")]
hud=hud[:hud.index(' card((38,946')]+"""
 card((38,958,444 if style=='river' else 367,1042),19)
 oval((67,980,97,1010),yellow)
 poly([(68,1000),(96,1000),(82,1021)],yellow)
 oval((76,989,88,1001),dark)
 if style=='river':
  txt(119,1000,'青溪河',26,white)
  ln([(219,984),(219,1017)],'#728080',1)
  txt(244,1000,'已钓获  3  条',24,yellow)
 else:
  txt(119,1000,'青溪镇',26,white)
  ln([(219,984),(219,1017)],'#728080',1)
  txt(242,1000,'自家小院',24,yellow)
"""+hud[hud.index(' # 快捷物品'):]
hud=hud.replace('第 7 天','第 36 天').replace('263,75','257,75').replace("'08:30'","'15:20' if style=='yard' else '17:45'").replace("'查看招工'","'采摘番茄' if style=='yard' else '停止钓鱼'").replace('x,y=1069,509','x,y=(571,458) if style=="yard" else (961,988)').replace(" poly([(x-10,y+29)"," if style=='yard':poly([(x-10,y+29)").replace("if j<6","if j<(7 if style=='yard' else 6)")
exec(hud)
def make(style):
 raw=Image.open(out/(style+'.png')).convert('RGB')
 assert raw.size==(2560,1440)
 ctx=globals().copy()
 ctx.update(raw=raw,lightcolor=np.array([84,61,25] if style=='yard' else [124,83,36],dtype='float32'))
 exec(post,ctx);im=ctx['im']
 if style=='river':
  a=np.array(im).astype('float32')
  v,u=np.mgrid[:H,:W].astype('float32')
  glow=np.exp(-((u-437)/630)**2-((v-133)/660)**2)
  a+=glow[:,:,None]*[22,9,2]
  a+=cv2.GaussianBlur(np.maximum(a-179,0).astype('float32'),(0,0),22)*[.39,.21,.04]
  im=Image.fromarray(np.uint8(np.clip(a,0,255)))
 name='01-Courtyard' if style=='yard' else '02-Riverside'
 im.save(dst/(name+'-clean.png'))
 im=ui(im,style)
 im.save(dst/(name+'.png'))
 im.resize((1152,648),Image.Resampling.LANCZOS).save(out/(style+'-check.jpg'),quality=96)
 print(name,im.size)
if __name__ == '__main__':
 for s in sys.argv[1:]:make(s)
