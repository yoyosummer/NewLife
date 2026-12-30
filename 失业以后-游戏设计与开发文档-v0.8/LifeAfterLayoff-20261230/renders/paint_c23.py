from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from finish import *
raw=Image.open(src/'c23.png').convert('RGB')
a=np.array(raw)
h,w=a.shape[:2]
rng=np.random.default_rng(122)
def paper(n,m=None):
 return cv2.resize(rng.standard_normal((h//(m or n),w//n),dtype='float32'),(w,h),interpolation=cv2.INTER_CUBIC)
y,x=np.mgrid[:h,:w].astype('float32')
u=x/w;v=y/h
def col(*rgb):return np.array(rgb,np.float32)
def channel(t):return t[:,:,None]
def blur(arr,s):return cv2.GaussianBlur(arr,(0,0),s)
a0=a.astype('float32')
a=cv2.bilateralFilter(a,9,26,5)
a=cv2.bilateralFilter(a,7,18,4)
g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
major=cv2.Canny(blur(g,1.42),41,95)
fine=cv2.Canny(blur(g,.65),40,79)
# 暗红褐色轮廓，保留亮部原始颜色
stroke=cv2.dilate(major,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
m=blur(np.maximum(stroke*.63,fine*.59).astype('float32'),.62)/255
a=a.astype('float32')*.85+a0*.15
lum=channel(g.astype('float32')/255)
a=lum*255+(a-lum*255)*1.167
a=(a-115)*1.095+115
a+=col(13,12,20)*(1-lum)**2+col(11,4,-8)*lum
a+=channel(paper(29,21)*2.5+paper(8,5)*1.51+paper(63,49)*2)
a+=np.sin(a*.31)*1.95
a=a*(1-channel(m))+np.minimum(a*.52+col(10,6,10),col(78,52,51))*channel(m)
a+=blur(np.maximum(a-183,0),14)*.38
a+=channel(np.clip(1-u*1.32-v*1.5,0,1)**2)*col(81,60,25)
a*=channel(1-.205*((u-.504)**2+(v-.502)**2))
a=cv2.remap(a,x+paper(10)*.61+paper(2)*.25,y+paper(9)*.62+paper(2)*.25,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
f=channel(np.clip((abs(v-.5)-.305)*4.6,0,1)**1.45)
a=a*(1-f)+blur(a,5.4)*f
a+=channel(paper(1)*3.39+paper(3,2)*1.82)
im=Image.fromarray(np.uint8(np.clip(a,0,255))).resize((W,H),Image.Resampling.LANCZOS)
# 蒸汽分层绘制
steam=Image.new('L',im.size);ds=ImageDraw.Draw(steam)
for sx,sy in [(653,368),(731,400),(799,426),(868,424)]:
 for j in range(13):
  ph=rng.random()*6.28
  pts=[(sx+j*3+math.sin(t*.057+ph)*10-t*.27,sy-t) for t in range(0,95,3)]
  ds.line(pts,fill=60+int(55*rng.random()),width=4)
steam=steam.filter(ImageFilter.GaussianBlur(10))
im=Image.composite(Image.new('RGB',im.size,(255,251,232)),im,steam)
im=ui(im,'c23')
im.save(dest/'C2-C3-Morning.png')
im.resize((1440,810),Image.Resampling.LANCZOS).save(src/'c23view.jpg',quality=96)
