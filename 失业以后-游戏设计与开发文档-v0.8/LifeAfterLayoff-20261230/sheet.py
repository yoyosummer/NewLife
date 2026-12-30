from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import zipfile, shutil
p=Path('LifeAfterLayoff')
if (p/'C-Miniaturetest.png').exists():shutil.move(p/'C-Miniaturetest.png','renders/initial.png')
names=['A-Pixel','B-Ink','C-Miniature','D-Urban']
titles=['精致像素','手绘卡通','微缩模型','写实插画']
board=Image.new('RGB',(2412,1512),'#192629')
d=ImageDraw.Draw(board)
font=lambda sz:ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',sz)
for i,n in enumerate(names):
 f=p/(n+'.png')
 im=Image.open(f);im.load()
 assert im.size==(1920,1080)
 x=36+i%2*1188;y=20+i//2*744
 d.text((x+1,y+3),n[0],fill='#ffd373',font=font(36))
 d.text((x+59,y+4),titles[i],fill='#fff5de',font=font(34))
 board.paste(im.resize((1152,648),Image.Resampling.LANCZOS),(x,y+65))
 print(f,f.stat().st_size)
board.save(p/'Compare.jpg',quality=96,subsampling=0)
board.resize((1206,756)).save('renders/compare-check.jpg',quality=95)
with zipfile.ZipFile(p/'LifeAfterLayoff-Art.zip','w',zipfile.ZIP_STORED) as z:
 for f in [n+'.png' for n in names]+['Compare.jpg','Compare.html']:z.write(p/f,f)
with zipfile.ZipFile(p/'LifeAfterLayoff-Art.zip') as z:assert z.testzip() is None

