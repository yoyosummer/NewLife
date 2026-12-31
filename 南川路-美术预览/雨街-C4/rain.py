"""Blender bpy 4.5.3. Run with source Ink blend path, output stem, percent and samples."""
import bpy, bmesh,sys,random,math
from mathutils import Vector as V
from math import pi,sin,cos,radians as rad
from pathlib import Path
base=Path(__file__).resolve().parent
source,tag,pct,spp=sys.argv[1:5]
bpy.ops.wm.open_mainfile(filepath=str(Path(source).resolve()),use_scripts=False)
s=bpy.context.scene
s.name='南川路 ｜ 一场傍晚的雨'
s.frame_set(14)
O=bpy.data.objects; M=bpy.data.materials
random.seed(751); R=random.uniform; pick=random.choice
def col(n):
    global C
    C=bpy.data.collections.new('C4 · '+n); s.collection.children.link(C)
def put(n,data,p=(0,0,0),P=None):
    a=O.new(n,data); C.objects.link(a);a.parent=P;a.location=p;return a
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def bs(m):return M[m].node_tree.nodes.get('Principled BSDF')
def mat(n,c,e=0,rough=.58):
    m=M.new(n);m.use_nodes=True;m.diffuse_color=rgb(c)
    b=bs(n);b.inputs[0].default_value=rgb(c);b.inputs['Roughness'].default_value=rough
    b.inputs['Emission Color'].default_value=rgb(c);b.inputs['Emission Strength'].default_value=e
    m.cycles.emission_sampling='NONE'
def geo(n,v,f,m,P=None,p=(0,0,0)):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.materials.append(M[m]);d.update()
    return put(n,d,p,P)
def solid(n,p,d,m,P=None,roundness=0,sphere=False):
    bm=bmesh.new()
    if sphere:bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1)
    else:bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        for i in range(3):v.co[i]*=d[i]
    if roundness:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=roundness,segments=3,affect='EDGES')
    data=bpy.data.meshes.new(n);bm.to_mesh(data);bm.free();data.materials.append(M[m])
    if sphere:
        for f in data.polygons:f.use_smooth=True
    return put(n,data,p,P)
def orb(n,p,d,m,P=None):return solid(n,p,d,m,P,sphere=True)
def line(n,ps,r,m,P=None):
    cr=bpy.data.curves.new(n,'CURVE');cr.dimensions='3D';cr.bevel_depth=r;cr.bevel_resolution=1;cr.use_fill_caps=True
    cr.materials.append(M[m]);sp=cr.splines.new('POLY');sp.points.add(len(ps)-1)
    for pt,v in zip(sp.points,ps):pt.co=(*v,1)
    return put(n,cr,P=P)
def light(n,p,power,color,sz):
    d=bpy.data.lights.new(n,'POINT');d.color=color;d.energy=power;d.shadow_soft_size=sz;return put(n,d,p)
def child(a,n):return next(x for x in a.children if x.name.split('.')[0]==n)
def hide(a):a.hide_render=True;a.hide_viewport=True
col('雨后天光')
mat('象牙','FFF2D2',.28);mat('镍白','CCD8DC',.38,.24);mat('夜墨','332632',.09)
mat('橘光','FFAB40',3);mat('天青','8BC3D6',.38);mat('落雨','DDFAFF',1.18)
mat('布缝','795433',.12);mat('包边','5A6881',.2);mat('赤金','F6AC49',.34)
mat('檐影','763626',.16);mat('浓绿','345044',.17)
# Composition. Keep existing camera animation and the transfer contact coordinates.
bus=O['入站 · 公交车'];bus.delta_location=(.12,-1.58,0)
O['近景 · 东'].location.x+=.25
for a in list(O):
    if a.name.startswith('井盖') or (a.location.z<-.12 and abs(a.location.y+4.53)<.35):a.location.x-=.05
    if a.name.startswith('陶盆'):a.scale*=.86
    if a.name.startswith('凳面') and a.location.x<-1:a.location.z+=.075
    if a.name.startswith('头.') or a.name=='头':
        if a.type!='EMPTY':continue
        a.scale.x*=.85;a.scale.y*=.88;a.scale.z*=.84;a.location.z-=.014
        a.delta_rotation_euler.x=rad(9)
        if a.parent.parent.name=='少年 · 递伞':a.delta_rotation_euler=(rad(14),0,rad(-13))
        if a.parent.parent.name=='姑娘 · 接伞':a.delta_rotation_euler.z=rad(5)
        if a.parent.parent.name=='等车 · 看表':a.delta_rotation_euler.x=rad(-6)
    if a.name.startswith('手指'):a.scale.y*=1.34
    if a.name.startswith('双肩包'):a.scale*=.94
    if a.name.startswith('雨篷') or a.name.startswith('檐布') or a.name.startswith('波浪边'):
        if a.location.x<.58 and a.location.x>-2.9:a.location.z+=.065
    if a.name.startswith('铺面金光'):
        a.data.energy=45 if a.location.x<4 else 24
    if a.name.startswith('近光灯'):a.data.energy=85
O['招牌反光'].data.energy=9
O['雨天漫射'].data.energy=1180
O['天井'].data.energy=1570
O['摊位 · 红伞映色'].data.energy=28
O['街角 · 柔光'].data.energy=55
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.46,.52,.68,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.62
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.23
for m in M:
    if not m.use_nodes:continue
    for n in m.node_tree.nodes:
        if n.label=='晕染':
            k=.45 if m.name in ['木','竹','暖木','B27644','937357','CC9254','9B582D','E6A455'] else 1.02
            n.inputs[1].default_value=(k,)*3;n.inputs[2].default_value=(1-.68*k,)*3
        if n.label=='内描线':n.inputs[1].default_value=.85
        if n.type=='BUMP' and (m.name.startswith('砖') or m.name=='柏油'):
            n.inputs['Strength'].default_value=.35;n.inputs["Distance"].default_value=.016
        if n.type=='MAP_RANGE' and (m.name.startswith('砖') or m.name=='柏油'):
            n.inputs['To Min'].default_value=.029;n.inputs['To Max'].default_value=.215
for n in s.node_tree.nodes:
    if n.label=='浓墨限制':n.inputs[1].default_value=.49
    if n.label=='纸纹':n.inputs[0].default_value=.32
    if n.label=='墨线':n.inputs[2].default_value=(.038,.019,.026,1)
    if n.label=='灯火':n.inputs['Strength'].default_value=.27
bs('窗').inputs['Emission Strength'].default_value=.62
bs('玻璃').inputs['Alpha'].default_value=.31
bs('玻璃').inputs['Emission Strength'].default_value=.25
bs('车窗').inputs['Emission Strength'].default_value=.62
for m in ('铁','青绿','黑','木','头发'):
    bs(m).inputs['Emission Strength'].default_value=.24
for i in range(5):
    b=bs('砖'+str(i));b.inputs['Metallic'].default_value=.23
    b.inputs['Emission Color'].default_value=rgb('928582');b.inputs['Emission Strength'].default_value=.106
# Deliberate lantern highlights and bounced light
for x,y,z,w in [(-1.0,3.73,1.56,15),(-4.75,3.88,1.95,46),(3.69,5.79,1.67,42),(8.2,4,2.6,38)]:
    light('沿街灯色',(x,y,z),w,(1,.43,.095),.29)
light('站台天光',(5.62,-.86,3.54),110,(1,.88,.72),1.6)
light('雨中侧光',(.87,.46,2.46),20,(1,.71,.39),.78)
# Edge glints
col('玻璃雨棚与积水')
for i in range(6):
    x=4.14+i*.776
    line('拱梁天光',[(x,1.364+t/24*1.654,2.332+.172*sin(pi*t/24)) for t in range(25)],.011,'镍白')
for y in [1.318,2.98]:line('镶边',[(4.11,y,2.33),(8.05,y,2.33)],.012,'镍白')
for x in [4.22,7.94]:
    line('立柱亮面',[(x-.039,1.425,.13),(x-.039,1.425,2.28)],.007,'天青')
for i in range(4):
    x=4.25+i*1.14
    line('椅边',[(x+.1,2.098,.504),(x+.77,2.098,.504)],.007,'天青')
for i in range(3):
    x=4.84+i*1.24
    for j in range(3):
        line('玻璃擦光',[(x-.4+.08*j,2.874,1.03+.18*j),(x-.13+.067*j,2.874,1.66+.14*j)],.005,'天青')

def glints(name,m,pts,P=None):
    v=[];f=[]
    for x,y,z,w,h in pts:
        i=len(v);v.extend([(x-w,y,z),(x-w*.5,y+h,z),(x+w,y+h*.31,z),(x+w*.39,y-h,z)])
        f.append((i,i+3,i+2,i+1))
    a=geo(name,v,f,m,P);a.visible_shadow=False;a.visible_glossy=False;a.visible_diffuse=False
for m,c,e in [('灯影','FFAA46',1.42),('倒映','FF6934',.78),('霞光','ABC7EF',.67),('红影','FF3A1C',1.04)]:
    mat(m,c,e)
for x0,y0,y1,width,m,num in [(-4.56,3.73,-1.41,.19,'灯影',180),(-.9,3.81,-1.43,.22,'灯影',235),(-.42,3.43,.65,.13,'倒映',95),(4.494,6.71,3.77,.13,'灯影',117),(-.58,1.38,-5.26,.16,'红影',178),(1.76,2.19,-6.45,.23,'霞光',216),(6.98,1.78,-1.43,.15,'灯影',94),(1.84,-7.41,-9,.19,'灯影',134)]:
    pts=[]
    for i in range(num):
        y=R(y0,y1);x=x0+(y-y0)*.5095+random.gauss(0,width)*(.85+.35*cos(y*6))
        if -2.1<y<-1.45:continue
        pts.append((x,y,.004 if y>-1.45 else -.163,R(.004,.044),R(.003,.024)))
    glints('湿地 · '+m,m,pts)
for x0,m in [(4.82,'灯影'),(6.46,'灯影'),(7.64,'霞光')]:
    pts=[]
    for i in range(106):
        t=R(0,1);x=x0+.62*(t-.5)+random.gauss(0,.075)
        pts.append((x,1.364+t*1.654,2.302+.172*sin(pi*t),R(.003,.029),R(.003,.018)))
    glints('顶棚倒影',m,pts)
pts=[]
for i in range(330):
    t=R(0,1)
    pts.append((R(4.14,8.02),1.364+t*1.654,2.304+.172*sin(pi*t),R(.003,.012),R(.006,.018)))
glints('棚顶水珠','落雨',pts)
col('人物 · 递伞与等车')
seller=O['少年 · 递伞'];buyer=O['姑娘 · 接伞']
for root in [seller,buyer,O['等车 · 纸袋'],O['等车 · 看表'],O['等车 · 长裙'],O['阿婆'],O['行人 · 往西'],O['行人 · 往东']]:
    B=child(root,'上身'); H=child(B,'头')
    H.delta_rotation_euler.x=rad(-3 if root==seller else 1 if root==buyer else -5)
    if root==seller:H.delta_rotation_euler.z=rad(-6)
    if root==buyer:H.delta_rotation_euler.z=rad(-8)
    if root.name=='等车 · 看表':H.delta_rotation_euler.x=rad(28)
    for a in H.children:
        if a.name.startswith(('虹膜','瞳孔','眼神光')):
            a.location.x+=.007 if root==seller else -.006 if root==buyer else 0
        if a.name.startswith('嘴角'):a.data.bevel_depth=.006
    for d in [-1,1]:
        if root==seller:
            line('兜帽嵌边',[(d*.15,-.109,1.292),(d*.198,.016,1.323),(d*.118,.187,1.333),(0,.253,1.283)],.012,'布缝',B)
            line('肩带',[(d*.156,-.132,1.1),(d*.16,-.102,1.264),(d*.135,.015,1.32),(d*.163,.171,1.23)],.024,'293752',B)
            line('侧兜',[(d*.188,-.071,.903),(d*.192,-.046,.936),(d*.177,-.064,.978)],.006,'布缝',B)
            line('包滚边',[(d*.184,.207,.896),(d*.191,.201,1.14),(d*.17,.195,1.208)],.006,'包边',B)
            solid('皮搭扣',(d*.099,.355,1.024),(.025,.02,.059),'竹',B,.006)
        for a in B.children:
            if a.name.startswith('肩关节') and a.location.x*d>0:
                h=child(a,'手')
                if (root==seller and d<0) or (root==buyer and d>0):
                    h.scale=(.054,.061,.053)
                    h.delta_location=((-0.027,-.014,.002) if root==seller else (.01,.009,.025))
                    for finger in h.children:
                        if finger.name.startswith('手指'):finger.location.x-=.28
    for shoe in [a for a in root.children_recursive if a.name.startswith('鞋')]:
        shoe.scale.z*=.85
        orb('沿条',(0,-.039,-.411),(.083,.151,.022),'象牙' if root==seller else '黑',shoe.parent)
        if root==seller:
            for yy in [-.113,-.088,-.067]:
                line('球鞋系带',[(-.048,yy,-.33),(0,yy,-.311),(.05,yy,-.332)],.005,'包边',shoe.parent)
    if root==seller:
        for i in range(8):
            u=R(-.17,.12);z=R(.17,.26)
            line('发丝',[(u,-.123,z),(u-.017,-.175,z-.043),(u-.042,-.184,z-.102)],.005,'594044',H)
        for i in range(4):
            u=R(-.14,.06)
            line('翘发',[(u,0,.225),(u-.05,.022,.301),(u-.1,.024,.283)],.008,'头发',H)
    if root==buyer:
        bag=child(B,'手提袋');bag.location.y=-.035
        solid('帆布袋侧面',(-.319,-.032,.835),(.012,.32,.256),'E6A455',B,.005)
        for y in [-.163,.088]:
            line('提袋挂绳',[(-.323,y,.914),(-.275,y,1.078),(-.189,0,1.297)],.013,'竹',B)
    if root.name=='等车 · 纸袋':
        # Repose the original arm. Sleeve and fingers follow the elbow and wrist.
        J=next(a for a in B.children if a.name.startswith('肩关节') and a.location.x<0)
        rods=[a for a in J.children if a.name.startswith('杆件')]
        e=V((-.189,-.185,.097));w=V((-.057,-.21,.372))
        child(J,'手').location=w;child(J,'圆面').location=e
        for arm,u,v in [(rods[0],V((0,0,0)),e),(rods[1],e,w)]:
            arm.location=(u+v)*.5;arm.scale.z=(v-u).length;arm.rotation_quaternion=(v-u).to_track_quat('Z','Y')
        P=put('挡雨的牛皮纸',None,(0,-.049,1.719),B);P.rotation_euler=(rad(13),rad(-10),0)
        solid('纸面',(0,0,0),(.577,.423,.041),'CC9254',P,.01)
        for d in [-1,1]:
            f=solid('折边',(d*.289,0,-.043),(.083,.421,.023),'B27644',P)
            f.rotation_euler.y=rad(52*d)
        line('压痕',[(-.2,-.212,.021),(.25,-.212,.021)],.006,'象牙',P)
    if root.name=='等车 · 看表':
        for a in B.children:
            if a.name.startswith('肩关节'):
                a.rotation_euler.x=rad(-18 if a.location.x>0 else -9)
        child(B,'腕表').location.z+=.115
        orb('表盘',(0,-.397,1.227),(.039,.017,.039),'象牙',B)
    if root.name=='阿婆':
        H.rotation_euler.z+=.1;H.delta_rotation_euler.z=rad(15)
        orb('擦手巾',(0,-.339,1.097),(.108,.064,.046),'象牙',B)
        solid('垂下的巾角',(-.058,-.368,1.036),(.13,.04,.157),'象牙',B,.019).rotation_euler.y=.25
# Thin player ring
line('脚下 · 选中圈',[(.31+.373*cos(i*pi/48),1.659+.373*sin(i*pi/48),.01) for i in range(97)],.009,'象牙')
col('沿街细节 · 五金与木作')
bus.delta_location=(-.896,-1.91,0)
O['近景 · 东'].location.x+=.42
O['近景 · 东'].location.z-=.27
O['近景 · 西'].location.z-=.14
# Umbrella stand and rain canopy
U=O['撑开的伞'];U.location+=V((.055,.115,.072))
for a in list(O):
    if not a.parent and (a.location-V((-.58,2.208,1.305))).length<.01:a.location+=V((.055,.115,.072))
    if a.name.startswith('凳面') and a.location.x<-1:a.location.z-=.075
    if a.name.startswith('窗玻璃') and not a.parent and (a.location.y>5 and a.location.z<2.3 or a.location.y<5 and a.location.x>6):
        a.material_slots[0].link='OBJECT';a.material_slots[0].material=M['暗窗']
    if a.name.startswith('防雨绸') and a.parent==U:
        if '朱红伞面' not in M:mat('朱红伞面','E4221C',.22)
        a.material_slots[0].link='OBJECT';a.material_slots[0].material=M['朱红伞面']
    if a.name.startswith('滚边') and a.parent==U:a.data.materials[0]=M['檐影']
    if a.name.startswith('雨篷') or a.name.startswith('波浪边') or a.name.startswith('檐布'):
        if a.active_material.name=='奶油':
            if '褪色帆布' not in M:mat('褪色帆布','E2BB93',.11)
            a.material_slots[0].link='OBJECT';a.material_slots[0].material=M['褪色帆布']
S=O['十八元一把']
for d in [-1,1]:
    solid('横撑',(0,d*.216,.189),(.626,.042,.048),'竹',S,.006)
    for b in [-1,1]:
        line('桌脚',[(d*.328,b*.236,0),(d*.294,b*.201,.592)],.025,'竹',S)
        orb('价牌铆钉',(.111+d*.214,-.318,.511+b*.14),(.01,.007,.01),'木',S)
    solid('翻开的纸板',(d*.402,0,.81),(.14,.515,.016),'CC9254',S).rotation_euler.y=rad(44*d)
for a in list(S.children)+list(O['交接中的青伞'].children):
    if a.name.startswith('收拢的伞'):
        for j in range(5):
            q=j*2*pi/5
            line('伞褶',[(1.04*cos(q),1.04*sin(q),-.484),(4.31*cos(q),4.31*sin(q),.481)],.069,'夜墨',a)
# edge reflections on umbrella
pts=[]
for j in range(298):
    t=R(0,2*pi);u=R(.04,1)**.5
    pts.append((1.012*u*cos(t),1.012*u*sin(t),.008-1.012*(.105*u+.294*u*u+.032*cos(t*12)*u**4),R(.003,.009),R(.004,.014)))
glints('伞面水珠','落雨',pts,U)

col('香樟与盆栽 · 折叶')
for m,h in [('深叶','45572C'),('樟绿','778337'),('黄栌','ADAC38'),('叶脉','D4C163'),('叶背','556731'),('新芽','A2AD3C'),('苔绿','7C9139')]:mat(m,h,.18)
def leaf(v,f,ms,p,d,w,large):
    # pointed, folded lobes with a central light catch
    axis=V((0,0,1)).cross(d).normalized()*w
    axis.z=R(-.39,.36)*w
    pt=len(v);mid=p+d*.43+V((0,0,w*.31))
    v.append(mid)
    if large:
        profile=[(0,0),(-.37,.14),(-.98,.25),(-.72,.39),(-.96,.68),(-.42,.62),(-.27,.76),(0,1),(.27,.76),(.42,.62),(.96,.68),(.72,.39),(.98,.25),(.37,.14)]
    else:profile=[(0,0),(-.81,.22),(-.93,.432),(-.61,.72),(0,1),(.64,.72),(.93,.432),(.81,.22)]
    k=pick([0,1,1,2,4,5,6]);side=pick([1,4,6,0]) if k in (0,4,1) else pick([6,1,5])
    for a,b in profile:v.append(p+d*b+axis*a+V((0,0,w*(sin(b*pi)*.31-b*b*.69))))
    for j in range(len(profile)):
        f.append((pt,pt+1+(j+1)%len(profile),pt+1+j));ms.append(k if j<len(profile)/2 else side)
    if k in [1,2,5,6]:
        j=len(v);top=mid+V((0,0,.004))
        v.extend([p+V((0,0,.004)),top-axis*.032,p+d*.92-V((0,0,w*.42)),top+axis*.032])
        f.append((j,j+1,j+2,j+3));ms.append(3)
for tree in [o for o in list(O) if o.name.startswith(('近景 ·','香樟 ·','陶盆'))]:
    large=not tree.name.startswith('陶盆')
    vs=[];fs=[];ms=[]
    for a in list(tree.children):
        if a.name.split('.')[0] not in ('树叶','叶'):continue
        hide(a)
        ang=R(0,6.28);w=a.scale.y
        for j in range(3 if large else 5):
            t=ang+j*2.4
            d=V((cos(t),sin(t),R(-.74,.68)))*w*R(.64,1.42)
            leaf(vs,fs,ms,a.location-d*.22,d,d.length*R(.35,.55) if large else d.length*.26,large)
    if not vs:continue
    g=geo('雨中新叶',vs,fs,'深叶',tree)
    for m in ['樟绿','黄栌','叶脉','叶背','新芽','苔绿']:g.data.materials.append(M[m])
    g.data.polygons.foreach_set('material_index',ms)
# More canopy near the left border
for i in range(4):
    vs=[];fs=[];ms=[]
    p=V((-6.2+i*.537,3.21,5.56+.12*i))
    line('垂枝',[(-6.8,3.2,4.65),p],.052,'木')
    for j in range(68):
        t=R(0,2*pi)
        leaf(vs,fs,ms,p+V((R(-.51,.51),R(-.41,.41),R(-.32,.29))),V((cos(t),sin(t),R(-.86,.12)))*R(.28,.53),R(.122,.205),True)
    g=geo('樟树新梢',vs,fs,'深叶')
    for m in ['樟绿','黄栌','叶脉','叶背','新芽','苔绿']:g.data.materials.append(M[m])
    g.data.polygons.foreach_set('material_index',ms)
col('早点摊 · 橘子')
# Move the ginger cat onto a low slat shelf, head facing the street
for a in list(O):
    if not a.parent and -2.1<a.location.x<-1.69 and 3.25<a.location.y<3.55 and .225<a.location.z<.41:
        a.location+=V((0,-.092,.082))
solid('下层搁板',(-1.96,3.49,.196),(.548,.383,.047),'竹',None,.008)
for d in [-1,1]:
    orb('白爪',(-1.884+.069*d,3.22,.263),(.048,.065,.039),'奶油')
    orb('口鼻',(-1.85+.026*d,3.203,.348),(.032,.021,.021),'奶油')
    for j in range(2):
        line('猫须',[(-1.85+.044*d,3.197,.343+.011*j),(-1.85+.11*d,3.175,.334+.023*j)],.0024,'象牙')
orb('鼻尖',(-1.85,3.19,.36),(.012,.007,.008),'檐影')
for i in range(3):
    line('狸花纹',[(-2.061+i*.051,3.368,.418),(-2.072+i*.051,3.279,.388),(-2.071+i*.051,3.265,.345)],.011,'A44E33')
light('檐下反光',(-2.051,3.047,.352),2.7,(1,.54,.27),.18)
# Shop framing and restrained highlights
for x in [-4.64,-1.17,8.69]:
    w={-4.64:3.13,-1.17:3.29,8.69:3.95}[x]
    for d in [-1,1]:
        for dx in [-.043,.037]:
            line('立柱镶线',[(x+d*w*.48+dx,4.811,.048),(x+d*w*.48+dx,4.811,2.73)],.006,'竹')
        for z in [1.105,1.54,1.895]:
            solid('窗格',(x+d*w*.34,4.619,z),(.587,.034,.036),'木')
    for i in range(6):
        x1=x+R(-.72,.72)
        line('木色',[(x1,4.874,.976),(x1,4.874,2.21)],.008,'暖木')
    for i in range(2):
        line('雨篷支撑',[(x-w*.5,4.124,2.598+i*.039),(x+w*.5,4.124,2.598+i*.039)],.012,'木')
for j in range(2):
    line('巷尾电线',[(3.34+t*.17,5.141+t*.018,3.66-.51*sin(t*pi/20)+.114*j) for t in range(21)],.007,'黑')
solid('接线盒',(3.208,5.126,2.347),(.231,.17,.316),'716F65',None,.015)
for x,z in [(-1.17,3.32)]:
    for d in [-1,1]:
        for i in range(4):orb('铜钉',(x-1.717+1.143*i,4.818,z+d*.35),(.014,.012,.014),'竹')
# brass dome fruit stand light
line('吊灯线',[(-4.71,4.04,2.57),(-4.71,4.04,2.017)],.013,'黑')
orb('搪瓷灯罩',(-4.71,4.04,2.014),(.25,.25,.094),'暖木')
orb('灯罩金边',(-4.71,4.04,1.986),(.249,.249,.016),'橘光')
orb('梨形灯泡',(-4.71,4.04,1.945),(.066,.066,.081),'亮')
# fine contrasting seams in pavement
for i in range(-17,19):
    for j in range(11):
        x=.12+i*.64;y=-1.12+j*.65
        if random.random()<.35:
            line('砖沿',[(x-.285,y-.314,.001),(x+R(-.13,.286),y-.314,.001)],.0035,'82828A')
        if random.random()<.27:
            line('磨损',[(x-.314,y-.301,.001),(x-.314,y+R(-.096,.294),.001)],.0032,'镍白')
# Headlamps, wipers, destination display, blue-silver reflections
col('末班车 · 玻璃与车灯')
mat('风挡蓝','546273',.18,.14);mat('车身浅蓝','678392',.11,.15)
mat('夜窗','40505D',.12,.13)
for a in bus.children:
    if a.name.startswith(('前风挡','侧窗')):
        a.material_slots[0].link='OBJECT';a.material_slots[0].material=M['夜窗']
    if a.name.startswith('路线'):a.data.body='  18  ';a.data.size=.195
for d in [-1,1]:
    solid('门胶条',(-.084,d*1.026,1.798),(.019,.029,1.317),'黑',bus)
    line('窗框高光',[(-.086,d*.99,2.487),(-.086,d*.557,2.487)],.011,'镍白',bus)
    for j in range(3):
        y=.28*d+j*.144
        geo('车窗斜光',[(-.083,y,1.155),(-.083,y+.07,1.155),(-.083,y-.27,2.486),(-.083,y-.36,2.486)],[(0,1,2,3)],'风挡蓝',bus)
    line('刮片',[(-.132,d*.326,1.258),(-.132,d*.879,1.62)],.017,'黑',bus)
    solid('转向灯',(-.105,d*1.017,.66),(.032,.083,.138),'橘光',bus,.013)
    for i in range(3):
        x=.25+i*.226
        geo('侧窗斜光',[(x,-1.204,1.218),(x+.092,-1.204,1.218),(x+.34,-1.204,2.415),(x+.223,-1.204,2.415)],[(0,1,2,3)],'风挡蓝',bus)
solid('前窗胶条',(-.087,0,1.639),(.018,.032,1.078),'黑',bus)
line('镀铬条',[(-.09,-1.056,.868),(-.09,1.056,.868)],.014,'镍白',bus)
light('站棚灯反光',(6.27,3.747,3.38),25,(1,.54,.19),.32)
# More atmospheric aerial perspective
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.56
for a in O:
    if a.name.startswith('铺面金光'):a.data.energy*=.65
bs('窗').inputs['Emission Strength'].default_value=.31
for i in range(5):
    b=bs('砖'+str(i));b.inputs['Emission Strength'].default_value=.068
for n in s.node_tree.nodes:
    if n.label=='浓墨限制':n.inputs[1].default_value=.54
    if n.label=='纸纹':n.inputs[0].default_value=.405
for n in M['细雨'].node_tree.nodes:
    if n.type=='MIX_SHADER':n.inputs[0].default_value=.332
# station glass noise control: transparent BSDF with explicit tint
m=M['玻璃'];nt=m.node_tree
tra=nt.nodes.new('ShaderNodeBsdfTransparent');tra.inputs[0].default_value=(1,1,1,1)
em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.014,.026,.032,1)
add=nt.nodes.new('ShaderNodeAddShader');nt.links.new(tra.outputs[0],add.inputs[0]);nt.links.new(em.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
m.cycles.emission_sampling='NONE'

s.cycles.transparent_max_bounces=22
s.view_layers[0].pass_alpha_threshold=.95
# single-sheet glazing on the back; transparent panels no longer stack
for a in list(O):
    if a.name.startswith('背板'):
        x=a.location.x
        hide(a)
        geo('候车亭玻璃',[(x-.605,2.9,.23),(x+.605,2.9,.23),(x+.605,2.9,2.27),(x-.605,2.9,2.27)],[(0,1,2,3)],'玻璃')
    if a.name.startswith('陶盆') and 2<a.location.x<3.3:
        a.location+=V((.646,.179,0));a.scale*=.893
    if a.name.startswith('果筐') or a.name.startswith('木条'):
        a.scale.x*=.964
    if a.name.startswith(('罐子','圆柱')) and a.location.x>6 and abs(a.location.y-4.818)<.003:hide(a)
    if a.name.startswith('伞褶'):a.data.bevel_depth=.068
    if a.name.startswith('飘雨'):
        vs=a.data.vertices
        for j in range(0,len(vs),3):
            v1,v2,v3=vs[j:j+3]
            x=(v1.co.x+v2.co.x)*.5
            for v in [v1,v2]:v.co.x=x+(v.co.x-x)*.67
            v3.co.z+=(v3.co.z-v1.co.z)*.28
# shade the wet side street; evening apartment lights
for a in list(O):
    if a.name.startswith('窗玻璃') and not a.parent and 3<a.location.z<5 and a.location.x>-.6 and a.location.x<2.55:
        a.material_slots[0].link='OBJECT';a.material_slots[0].material=M['窗']
# Character clothing and a curled, high contrast umbrella handle
col('雨夜 · 细线')
for root in [seller,buyer,O['等车 · 纸袋'],O['等车 · 看表'],O['等车 · 长裙']]:
    legs=sorted([a for a in root.children if a.name.startswith('腿')],key=lambda a:a.location.x)
    for j,L in enumerate(legs):
        L.location.y+=(-.071 if j==0 else .056) if root==seller else (-.032 if j==1 else .015)
        if root==seller:
            K=child(L,'小腿')
            for d in [-1,1]:
                line('裤线',[(d*.089,0,-.014),(d*.083,-.007,-.151),(d*.068,-.021,-.31)],.004,'包边',K)
            orb('卷裤脚',(0,0,-.308),(.081,.08,.034),'384862',K)
B=child(seller,'上身')
for J in B.children:
    if J.name.startswith('肩关节') and J.location.x<0:
        ob=next(a for a in J.children if len(a.children)==1 and a.name.startswith('杆件'))
        for d in [-1,1]:
            line('肘部褶线',[(-.81,-.62,d*.045),(-1.11,-.09,.06+d*.06),(-1.061,.15,.08+d*.09)],.021,'布缝',ob)
for P in [S,O['交接中的青伞']]:
    for a in P.children:
        if a.name.startswith('曲线'):
            a.data.bevel_depth=.019
            for p in a.data.splines[0].points:
                p.co.z+=.026
        if a.name.startswith('杆件'):
            a.scale.z+=.029;a.location.z+=.0135
# warm steam just above bamboo baskets
mat('蒸汽','FFE9C4',.43)
bs('蒸汽').inputs['Alpha'].default_value=.08
for j in range(3):
    x=-.46+j*.095
    a=line('笼屉热气',[(x+.041*sin(k*.36+j),4.19,1.68+k*.017) for k in range(24)],.015,'蒸汽')
    a.visible_shadow=False
    for k,p in enumerate(a.data.splines[0].points):p.radius=.14+sin(k*pi/23)*1.03
# restore a warm-light emphasis under the sign
light('早点摊灶火',(-1.048,3.87,1.475),7,(1,.492,.162),.27)
for n in s.node_tree.nodes:
    if n.label=='线条强度':n.inputs[1].default_value=1.2

for a in list(O):
    if a.name.startswith('侧围'):
        x=a.location.x
        hide(a)
        geo('侧面玻璃',[(x,1.48,.205),(x,2.88,.205),(x,2.88,2.275),(x,1.48,2.275)],[(0,1,2,3)],'玻璃')
    if a.name.startswith('玻璃擦光'):a.data.bevel_depth=.0027
    if a.name.startswith('顶棚倒影') or a.name.startswith('棚顶水珠'):a.location.z+=.004
    if a.name.startswith('巷尾电线'):a.location.z+=.16
    if a.name.startswith('罐子') and a.location.x<-2.82:
        if a.location.z<1.7:a.scale*=.79
# small wire basket and turn indicators
bike=O['薄荷绿电动车']
for t in [0,.33,.67,1]:
    w=.14+.032*t;x=-.708-.026*t;z=.506+t*.227
    line('车筐边',[(x,-w,z),(x,w,z),(-.515,w,z),(-.515,-w,z),(x,-w,z)],.009,'黑',bike)
for j in range(7):
    line('车筐竖线',[(-.709,(j-3)*.046,.506),(-.734,(j-3)*.057,.733)],.006,'黑',bike)
for d in [-1,1]:
    for j in range(4):line('车筐侧线',[(-.568-j*.042,d*.14,.506),(-.571-j*.045,d*.172,.733)],.006,'黑',bike)
    orb('反光灯',(-.486,d*.118,.857),(.025,.017,.026),'赤金',bike)
# wet sunken seams across the old curb
for i in range(-15,16):
    x=i*.65
    for j in range(1,4):
        xx=x+R(-.301,.301)
        line('沿石磨痕',[(xx,-1.659,-.154),(xx+.012,-1.66,-.03)],.004,'716F65')
    line('沿石高光',[(x-.301,-1.648,-.003),(x+R(-.08,.298),-1.648,-.003)],.0045,'镍白')
# keep the two pedestrians clear of the stall
O['行人 · 往西'].delta_location.x=-.89
O['行人 · 往东'].delta_location.x=1.04
# paper granulation, lifted shadow floor
nt=s.node_tree
output=next(a for a in nt.nodes if a.type=='COMPOSITE')
src=output.inputs[0].links[0].from_socket
curve=nt.nodes.new('CompositorNodeMixRGB');curve.label='薄暮纸色';curve.location=(640,178)
curve.inputs[0].default_value=.032;curve.inputs[2].default_value=(.236,.164,.169,1)
nt.links.new(src,curve.inputs[1]);nt.links.new(curve.outputs[0],output.inputs[0]);output.location=(890,178)

U.rotation_euler=(rad(-20),rad(-13),0)
U.scale=(1.043,1.043,1.043)
# Pole remains upright; only the canopy tilts
for a in U.children:
    if a.name.startswith('杆件') and a.scale.z>.88:
        hide(a)
line('伞尖',[(U.location.x,U.location.y,2.42),tuple(U.location+V((0,0,.083)))],.015,'黑')
# stop cart reflections competing with the hands
for a in list(O):
    if a.name.startswith('湿地 · 灯影') and any(v.co.y>4.65 for v in a.data.vertices):
        a.location.x+=.73
for n in s.node_tree.nodes:
    if n.label=='排除地砖的缓坡':n.inputs[1].default_value=.23
# ensure all source images remain embedded
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')

# Maintain a mechanical hinge between the vertical pole and tilted umbrella ribs.
U.rotation_euler=(rad(-34),rad(-1),0)
U.scale=(1.054,1.054,1.26)
U.location+=V((.113,.092,.089))
bpy.context.view_layer.update()
hub=U.matrix_world@V((0,0,-.46*1.012))
for a in list(O):
    if a.name=='伞尖':hide(a)
    if a.name.startswith('杆件') and not a.parent and (a.location-V((-.525,2.323,1.377))).length<.018:hide(a)
line('摊伞立杆',[(hub.x,hub.y,.029),hub],.024,'木')
line('伞轴',[(0,0,-.477),(0,0,.063)],.018,'黑',U)
orb('万向接头',hub,(.045,.045,.045),'铁')
for a in list(O):
    if a.name.startswith('沿条'):
        a.location.z-=.009
    if a.name.startswith('伞褶'):
        # keep edge detail close to the folded fabric
        a.data.splines[0].points[0].co.z=-.446
    if a.name.startswith('收拢的伞'):
        orb('尾帽',(0,0,-.501),(1.02,1.02,.024),'黑',a)
    if a.name.startswith('玻璃擦光'):hide(a)
    if a.name.startswith('笼屉热气'):a.data.bevel_depth=.018
# steam is additive to avoid stochastic depth edges from near-invisible strands
t=M['蒸汽'].node_tree
tr=t.nodes.new('ShaderNodeBsdfTransparent')
e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(.043,.035,.027,1)
ad=t.nodes.new('ShaderNodeAddShader')
t.links.new(tr.outputs[0],ad.inputs[0]);t.links.new(e.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],t.nodes['Material Output'].inputs[0])
# Frame the entire umbrella and hands on the detail camera
O['03  ·  借一把伞'].data.ortho_scale=5.94
O['03  ·  借一把伞'].location.z+=.168

nt=M['朱红伞面'].node_tree
facing=nt.nodes.new('ShaderNodeNewGeometry');facing.location=(-590,260)
mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-344,261)
mix.inputs[1].default_value=rgb('E4221C');mix.inputs[2].default_value=rgb('921C1A')
nt.links.new(facing.outputs['Backfacing'],mix.inputs[0])
for channel in ['Base Color','Emission Color']:nt.links.new(mix.outputs[0],bs('朱红伞面').inputs[channel])

# OUTPUT
from time import time
if 'detail' in tag:s.camera=O['03  ·  借一把伞']
if 'back' in tag:s.camera=O['02  ·  站台回望']
s.render.resolution_percentage=100;s.cycles.samples=28;s.cycles.preview_samples=8
s.render.image_settings.file_format='PNG';s.render.filepath='//C4-'
s.cycles.device='CPU'
if tag=='final':
    bpy.context.preferences.filepaths.save_version=0
    s['作品说明']='C4 | 南川路 • 第45帧交接。01全景 / 02反向 / 03特写。F12查看合成。'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active;view.region_3d.view_perspective='CAMERA';view.overlay.show_overlays=False
            view.shading.color_type='MATERIAL';view.region_3d.view_camera_zoom=12
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'南川路-雨天卖伞.blend'))
s.cycles.samples=int(spp);s.render.resolution_percentage=int(pct)
s.render.filepath=str((base if tag in ('final','detail','back') else Path('/tmp'))/(tag+'.png'))
bpy.ops.render.render(write_still=True)
