"""生成离线图册、纯场景总览、压缩包，并检查交付文件。"""
from album import scenes
from finish_qx import dst, out
from zipfile import ZipFile, ZIP_STORED
from PIL import Image, ImageDraw, ImageFont, ImageChops
from hashlib import sha256
import re

files = []
seen = set()
titles = ['午后小院','好友垂钓','金秋稻田','橘园采摘','鸡舍与池塘','竹林小径','湖畔露营',
          '村口棋局','早市赶集','早点与茶馆','快递站与加工厂','返城班车','家常午饭','夏夜烧烤']
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size)

def sheet(path, start, end, cols, width):
    h = width*9//16
    gap,top,bottom = 24,112,64
    rows = (end-start+cols-1)//cols
    w = cols*(width+gap)+gap
    page = Image.new('RGB',(w,top+rows*(h+bottom)+12),'#f8f4e9')
    d=ImageDraw.Draw(page)
    d.text((gap,26),'青溪镇  /  田园生活',font=font(43,True),fill='#234a3c')
    d.text((w-gap,57),f'失业以后    ·    {start+1:02d} — {end:02d}',anchor='rm',font=font(24),fill='#706449')
    for i in range(start,end):
        x=gap+(i-start)%cols*(width+gap)
        y=top+(i-start)//cols*(h+bottom)
        with Image.open(dst/(scenes[i][1]+'-clean.png')) as im:
            page.paste(im.resize((width,h),Image.Resampling.LANCZOS),(x,y))
        d.text((x,y+h+9),f'{i+1:02d}',font=font(22,True),fill='#b06936')
        d.text((x+44,y+h+6),titles[i],font=font(25,True),fill='#234a3c')
    page.save(path,quality=95,subsampling=0)
    if start==2:
        page.resize((1080,round(page.height*1080/page.width)),Image.Resampling.LANCZOS).save(out/'review.jpg',quality=93)

cards=[]
for i,(_,name,_,_,_,_,_) in enumerate(scenes):
    ui=dst/(name+'.png')
    clean=dst/(name+'-clean.png')
    for f in (ui,clean):
        with Image.open(f) as im:
            im.load()
            assert im.format=='PNG' and im.size==(1920,1080) and im.mode=='RGB',f
            k=sha256(im.tobytes()).hexdigest()
            assert k not in seen
            seen.add(k)
        files.append(f)
    with Image.open(ui) as a, Image.open(clean) as b:
        diff=ImageChops.difference(a,b)
        assert diff.crop((40,962,358,1039)).getbbox() and not diff.crop((0,390,300,900)).getbbox()
    cards.append(f'<a href="{clean.name}" data-clean="{clean.name}" data-ui="{ui.name}"><img src="{clean.name}" alt="{titles[i]}" width="1920" height="1080"><span>{i+1:02d}　{titles[i]}</span></a>')
sheet(dst/'Overview.jpg',0,14,2,800)
sheet(dst/'New-12.jpg',2,14,3,640)
html="""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>青溪镇 · 田园生活 | 失业以后</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:0 3vw 4rem;max-width:1800px;background:#f8f4e9;color:#234a3c;font:16px/1.6 "Microsoft YaHei",sans-serif}
header,nav,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{position:sticky;top:0;padding:16px 0;background:#f8f4e9f5;z-index:1}
h1{font-size:clamp(20px,2.1vw,34px);margin:0}button,footer a{cursor:pointer;background:transparent;color:inherit;font:inherit;border:1px solid #bbc3b3;border-radius:28px;padding:7px 18px}
button[aria-pressed=true],button:hover,footer a{color:white;background:#234a3c}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:26px}
a{color:inherit;text-decoration:none}a:hover span{text-decoration:underline}img{width:100%;height:auto;display:block}span{display:block;font-weight:bold;margin:8px 0}
dialog{background:#14231f;border:0;color:white;width:min(99vw,1800px);padding:10px;max-width:100%;max-height:100vh}
dialog::backdrop{background:#0b100eed}dialog img{object-fit:contain;max-height:80vh}footer{margin-top:10px;justify-content:center}footer button,footer a{font-size:14px;padding:5px 12px}
</style>
<header><h1>青溪镇 · 田园生活</h1><nav><button id="clean" aria-pressed="true">纯场景</button><button id="ui" aria-pressed="false">游戏界面</button></nav></header>
<main>
""" + '\n'.join(cards) + """
</main>
<dialog><img id="large" alt=""><footer><b></b><button id="prev">上一张</button><button id="switch">看界面</button><button id="next">下一张</button><a target="_blank">打开原图</a><button id="close">关闭</button></footer></dialog>
<script>
const $=s=>document.querySelector(s), cards=[...document.querySelectorAll('main a')], box=$('dialog');
let mode='clean', i=0;
function show(n){
 i=(n+cards.length)%cards.length;
 const card=cards[i];
 $('#large').src=$('footer a').href=card.dataset[mode];
 $('#large').alt=card.querySelector('img').alt;
 $('footer b').textContent=card.textContent;
 $('#switch').textContent=mode==='clean'?'看界面':'看纯场景';
}
function setMode(m){
 mode=m;
 for(const id of ['clean','ui']) $('#'+id).setAttribute('aria-pressed',String(m===id));
 for(const card of cards) card.querySelector('img').src=card.href=card.dataset[m];
 if(box.open) show(i);
}
cards.forEach((card,j)=>card.onclick=e=>{e.preventDefault();show(j);box.showModal()});
$('#ui').onclick=()=>setMode('ui');$('#clean').onclick=()=>setMode('clean');
$('#switch').onclick=()=>setMode(mode==='ui'?'clean':'ui');
$('#close').onclick=()=>box.close();$('#prev').onclick=()=>show(i-1);$('#next').onclick=()=>show(i+1);
document.addEventListener('keydown',e=>{if(box.open&&['ArrowRight','ArrowLeft'].includes(e.key))show(i+(e.key==='ArrowRight'?1:-1))});
</script></html>"""
assert set(re.findall(r'[\w-]+\.png',html))=={f.name for f in files}
(dst/'index.html').write_text(html,encoding='utf8')
files.extend([dst/'index.html',dst/'Overview.jpg',dst/'New-12.jpg'])
archive=dst/'Qingxi.zip'
with ZipFile(archive,'w',ZIP_STORED) as z:
    for f in files:
        z.write(f,f.name)
with ZipFile(archive) as z:
    assert z.testzip() is None and len(z.namelist())==31
print('OK', len(seen), 'unique full HD PNGs, 14 pairs, 31 files, ZIP CRC OK', archive.stat().st_size)
