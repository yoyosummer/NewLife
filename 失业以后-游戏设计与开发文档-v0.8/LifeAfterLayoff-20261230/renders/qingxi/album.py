"""在项目根目录用 .render 环境导出青溪镇后续场景。"""
import math
import sys

import finish_qx as q
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import cv2

# 交互点使用 640×360 预览坐标，指向物件，避开人物面部和招牌。
scenes = [
    ('yard', '01-Courtyard', '自家小院', '15:20', '采摘番茄', 0, 0),
    ('river', '02-Riverside', '青溪河畔', '17:45', '停止钓鱼', 0, 0),
    ('field', '03-RiceField', '青溪稻田', '09:10', '收割水稻', 221, 205),
    ('grove', '04-Orchard', '山坡橘园', '10:25', '采摘橘子', 286, 85),
    ('farm', '05-Coop', '鸡舍鱼塘', '07:30', '捡拾鸡蛋', 214, 88),
    ('bamboo', '06-Bamboo', '竹林小径', '14:10', '采摘野菇', 140, 143),
    ('camp', '07-Lakeside', '湖畔营地', '18:40', '进入帐篷', 201, 124),
    ('square', '08-Square', '村口广场', '16:15', '查看公告', 490, 60),
    ('market', '09-Market', '青溪集市', '08:45', '选购蔬菜', 228, 144),
    ('tea', '10-Teahouse', '老街茶馆', '08:05', '坐下喝茶', 296, 186),
    ('express', '11-Express', '青溪快递站', '11:20', '寄送农货', 209, 148),
    ('bus', '12-BusStop', '青溪镇站', '16:30', '乘车返城', 374, 160),
    ('kitchen', '13-Kitchen', '老家厨房', '12:05', '坐下吃饭', 218, 132),
    ('party', '14-Barbecue', '小院夜聚', '20:10', '翻转烤串', 234, 165),
]

# 复用小院的操作栏、字体和图标。店铺门头靠近上沿，给招牌让出空间。
header = q.source[q.source.index('def ui('):q.source.index(' card((38,946')]
header = header.replace("'08:30'", 'clock').replace('第 7 天', '第 36 天').replace('263,75','257,75')
header = header.replace('if j<6', 'if j<energy')
sun = header[header.index(' for i in range(8):'):header.index(' txt(122,75')]
header = header.replace(sun, """ if night:
  oval((64,57,99,92),yellow)
  oval((76,52,102,80),'#19262d')
  oval((96,58,101,63),white)
 else:
""" + ''.join(' '+s for s in sun.splitlines(keepends=True)))
tail = q.hud[q.hud.index(' # 快捷物品'):]
tail = tail.replace('x,y=(571,458) if style=="yard" else (961,988)', 'x,y=point')
tail = tail.replace("'采摘番茄' if style=='yard' else '停止钓鱼'", 'action').replace("if style=='yard':poly", 'poly')
location = """
 if shops:
  a=lay.crop(co((35,30,372,124)))
  b=lay.crop(co((1500,30,1888,124)))
  lay.paste((0,0,0,0),co((0,0,W,130)))
  lay.paste(a,co((514 if place=='青溪集市' else 423,954)))
  if place=='老街茶馆':
   lay.paste(b,co((1500,30)))
  else:
   lay.paste(b,co((798 if place=='青溪快递站' else 1020,954)))
 card((38,958,271+len(place)*24,1042),19)
 oval((67,980,97,1010),yellow)
 poly([(68,1000),(96,1000),(82,1021)],yellow)
 oval((76,989,88,1001),dark)
 txt(119,1000,'青溪镇',26,white)
 ln([(219,984),(219,1017)],'#728080',1)
 txt(242,1000,place,24,yellow)
"""
ui_code = (header + location + tail).replace('def ui(im,style):',
    'def ui(im,clock,place,action,point,energy,night,shops):')
exec(ui_code, vars(q))

def steam(im, name):
    sources = {
        'kitchen': [(1285, 340, 88), (1419, 371, 100), (681, 563, 55)],
        'tea': [(357, 359, 76), (489, 398, 79), (618, 430, 67)],
        'party': [(723, 588, 138), (786, 605, 101), (845, 617, 116)],
    }
    if name not in sources:
        return im
    mask = Image.new('L', im.size)
    draw = ImageDraw.Draw(mask)
    rng = np.random.default_rng(39)
    for x, y, height in sources[name]:
        for _ in range(16):
            offset, phase = rng.uniform(-26, 26), rng.uniform(0, math.tau)
            pts = [(x+offset+math.sin(t*.066+phase)*10-t*.31, y-t)
                   for t in range(0, int(height*rng.uniform(.42, 1.08)), 3)]
            draw.line(pts, fill=int(rng.uniform(42, 88)), width=4)
    return Image.composite(Image.new('RGB', im.size, '#fff6df'), im, mask.filter(ImageFilter.GaussianBlur(10)))

def export(row):
    key, filename, place, clock, action, x, y = row
    raw = Image.open(q.out / (key+'.png')).convert('RGB')
    assert raw.size == (2240, 1260)
    colors = {'party': (11, 13, 36), 'camp': (98, 51, 27), 'bamboo': (56, 73, 42),
              'kitchen': (48, 29, 11), 'tea': (79, 50, 25)}
    ctx = dict(vars(q), raw=raw, lightcolor=np.array(colors.get(key, (84,61,25)), np.float32))
    exec(q.post, ctx)
    im = steam(ctx['im'], key)
    if key in ('party', 'camp'):
        a = np.asarray(im, np.float32)
        bloom = cv2.GaussianBlur(np.maximum(a-166, 0), (0,0), 24)
        a += bloom * [.64, .44, .21]
        if key == 'party':
            a += np.maximum(1-a.mean(axis=2, keepdims=True)/105, 0)*[4, 8, 19]
        im = Image.fromarray(np.clip(a,0,255).astype('uint8'))
    im.save(q.dst / (filename+'-clean.png'))
    hour = int(clock[:2])
    energy = min(8, max(4, 9-hour//4))
    im = q.ui(im, clock, place, action, (3*x,3*y), energy, hour>=19, key in ('market','tea','express'))
    im.save(q.dst / (filename+'.png'))
    im.resize((960,540), Image.Resampling.LANCZOS).save(q.out / (key+'-check.jpg'), quality=95)
    print(filename, im.size, flush=True)

if __name__ == '__main__':
    for row in scenes[2:]:
        if len(sys.argv)==1 or row[0] in sys.argv[1:]:
            export(row)
