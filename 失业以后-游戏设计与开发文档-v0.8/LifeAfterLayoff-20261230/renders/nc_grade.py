from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from finish import *
import zipfile
base=Path('renders/paint_c23.py').read_text(encoding='utf-8')
dst=Path('LifeAfterLayoff/Nanchuan');dst.mkdir(exist_ok=True)
src=Path('renders/nanchuan')
scene=[
 ('room','出租屋','07:20','浏览订单',440,101,8),
 ('town','老城区全景','08:45','观察客流',434,176,7),
 ('market','菜市场','09:10','询问进价',542,196,6),
 ('cbd','商务区','11:50','查看招聘',483,212,5),
 ('flea','二手市场','15:30','检查成色',401,132,4),
 ('night','夜市','19:40','询问摊租',468,288,3)]
def make(idx):
 global src
 n,title,clock,prompt,sx,sy,eng=scene[idx]
 buf=base[base.index('a=np.array(raw)'):base.index('# 蒸汽')].replace('1.167','1.14').replace("a+=channel(np.clip(1-u", "a+=channel(np.clip(1-u")
 if n=='night':
  buf=buf.replace('col(81,60,25)','col(0,0,0)').replace('col(13,12,20)','col(4,8,17)').replace('1.14','1.105').replace('a+=blur(np.maximum(a-183,0),14)*.38','a+=blur(np.maximum(a-140,0),13)*.61')
 if n=='town':buf=buf.replace('stroke*.63','stroke*.39')
 if n=='room':buf=buf.replace('col(81,60,25)','col(0,0,0)')
 env=globals().copy()
 env['raw']=Image.open(src/('NC_'+n+'.png')).convert('RGB')
 exec(buf,env)
 im=env['im']
 if n=='night':
  steam=Image.new('L',im.size);ds=ImageDraw.Draw(steam)
  rng=np.random.default_rng(16)
  for xx,yy in [(408,278),(506,324),(1315,531),(1488,558)]:
   for j in range(13):
    ph=rng.random()*6.28
    pts=[(xx+j*4+math.sin(t*.057+ph)*9-t*.27,yy-t) for t in range(0,96,3)]
    ds.line(pts,fill=55+int(35*rng.random()),width=5)
  im=Image.composite(Image.new('RGB',im.size,(255,231,184)),im,steam.filter(ImageFilter.GaussianBlur(12)))
 f=Path('finish.py').read_text(encoding='utf8')
 hud=f[f.index('def ui('):f.index("names=")]
 hud=hud.replace('08:30',clock).replace('查看招工',prompt).replace('1069,509',str(round(sx*1920/900))+','+str(round(sy*1920/900))).replace('if j<6','if j<'+str(eng))
 if n=='night':
  hud=hud[:hud.index(' for i in range(8):')]+""" oval((61,53,105,97),yellow)
 oval((74,47,112,85),dark)
 oval((94,59,101,66),white)
"""+hud[hud.index(' txt(122,75,'):]
 exec(hud,env)
 im=env['ui'](im,n)
 im.save(dst/(str(idx+1).zfill(2)+'-'+n+'.png'))
 im.resize((960,540),Image.Resampling.LANCZOS).save(src/(n+'-preview.jpg'),quality=94)
 print(n,im.size,flush=True)
def pack():
 canvas=Image.new('RGB',(2616,2480),'#172628');d=ImageDraw.Draw(canvas)
 def label(x,y,t,k,c='fff6df'):
  d.text((x,y),t,fill='#'+c,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',k),anchor='lm')
 label(41,76,'失业以后    /    南川的一天',53)
 label(2040,78,'场景概念图   ·   第 7 天',39,'ebba72')
 for i,(n,title,t,action,*_) in enumerate(scene):
  x=40+1284*(i%2);y=146+(i//2)*773
  f=dst/(str(i+1).zfill(2)+'-'+n+'.png')
  with Image.open(f) as im:
   assert im.size==(1920,1080)
   canvas.paste(im.resize((1248,702),Image.Resampling.LANCZOS),(x,y))
  label(x+3,y+733,t,30,'f9c975')
  label(x+120,y+733,title,30);label(x+1104,y+733,action,27,'a6c4bb')
 canvas.save(dst/'Overview.jpg',quality=96,subsampling=0)
 canvas.resize((1308,1240),Image.Resampling.LANCZOS).save(src/'proof.jpg',quality=94)
 archive=dst/'Nanchuan.zip'
 with zipfile.ZipFile(archive,'w') as z:
  for f in [dst/'Overview.jpg']+sorted(dst.glob('*.png')):z.write(f,f.name)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and len(z.namelist())==7
  print(z.namelist())
if __name__=='__main__':
 for i in range(6):
  if not sys.argv[1:] or scene[i][0] in sys.argv[1:]:make(i)
 pack()
