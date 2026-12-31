"""C4 jacket, satchel, shoes and a humanoid skeleton. Run with bpy 4.5.3."""
import bpy, bmesh, math, random
from math import sin,cos,pi,sqrt
from mathutils import Vector
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[1]/'Assets/Art/Characters/C4Hero'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(42)
# Authored in cm, X across, Y forward, Z up.
P=[]; F=[]; C=[]; W=[]
def add(p,col,weight,shade=1):
    x,y,z=p
    C.append(tuple(min(1,(int(col[i:i+2],16)/255)**2.2*shade) for i in (0,2,4))+(1,))
    W.append({weight:1} if isinstance(weight,str) else weight(*p) if callable(weight) else weight)
    P.append((x*.01,-y*.01,z*.01))
    return len(P)-1

def loft(rows,col,w,n=16,power=1,axis=2,warp=None):
    # row: height, width radius, depth radius, across, forward, shade
    rings=[]
    def sm(a):return math.copysign(abs(a)**power,a)
    for k,row in enumerate(rows):
        h,a,b,x,y,v=(*row,0,0,1)[0:6] if len(row)==3 else (*row,1)[:6]
        ring=[]
        for j in range(n):
            u=2*pi*j/n
            p=(x+a*sm(sin(u)),y+b*sm(cos(u)),h)
            if warp:p=warp(*p,k,u)
            if axis!=2:p=(p[2],p[1],p[0])
            ring.append(add(p,col,w,v))
        if rings:
            r=rings[-1]
            for j in range(n): F.append((r[j-1],r[j],ring[j],ring[j-1]))
        rings.append(ring)
    F.extend([rings[0][::-1],rings[-1]])
def ball(p,r,col,w,n=12,l=8):
    x,y,z=p;a,b,c=r
    loft([(z+c*sin(t),a*cos(t),b*cos(t),x,y,.87+.13*cos(t)) for t in [pi*(i/l-.5)*.97 for i in range(l+1)]],col,w,n)
def line(points,r,col,w,n=7):
    ps=list(map(Vector,points)); last=None
    for i,p in enumerate(ps):
        d=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        if i==0: side=d.orthogonal().normalized()
        side=(side-d*side.dot(d)).normalized()
        up=d.cross(side)
        thick=r if isinstance(r,(float,int)) else r[i]
        ring=[add(p+thick*(side*cos(2*pi*j/n)+up*sin(2*pi*j/n)),col,w) for j in range(n)]
        if last:
            for j in range(n): F.append((last[j-1],last[j],ring[j],ring[j-1]))
        else:F.append(ring[::-1])
        last=ring
    F.append(last)
def mix(t,a,b):
    t=max(0,min(1,t)); return {a:1-t,b:t}
def coat(x,y,z):
    if z<103:return mix((z-88)/15,'Hips','Spine')
    return mix((z-103)/15,'Spine','Chest')
def sidebone(s,name):return ('Left' if s>0 else 'Right')+name
def strand(pts,r,c,w):line(pts,r,c,w,8)

amber='F7AA24';gold='FFC443';rust='B05920';trim='68361D';dark='242336';blue='32405B';bag='293953';ice='FFEFCE';skin='FFBC86';hair='2B2027';ink='251925';head='Head';ch='Chest'
# Chin, brow, cheeks
loft([(138.4,2,3,0,7,.72),(139.2,5.1,6.4,0,5,.81),(141.1,8,9.7,0,2.4,.95),(144,10.5,11.6,0,1.1),(147,11.35,12.3,0,.55),(150.3,11.45,12.4,0,.1),(154,11.9,12.45,0,0,.96),(158,11.7,11.6,0,0,.85),(163,9,9,0,0,.75),(165,6,5,0,0)],skin,head,32,.87)
loft([(126,6,5,0,-.5),(136,5.3,5.4,0,-.7,.76),(145,6,6,0,-1,.62)],'E89364','Neck')
for s in [-1,1]:
    ball((s*11.38,.4,146.5),(2.35,1.95,3.25),'FCB27C',head)
    ball((s*12,.91,146.5),(1.34,1.52,2.05),'CF7054',head)
    # outer lash and iris
    ball((s*5.2,11.46,148.95),(2.07,.68,1.52),'FFF2D8',head)
    ball((s*5.04,11.99,148.98),(1.15,.53,1.62),ink,head)
    ball((s*5.01,12.41,148.5),(.68,.16,.68),'85412C',head,8,5)
    ball((s*4.7,12.51,149.61),(.39,.2,.39),'FFFEFA',head,8,5)
    strand([(s*x,y,z) for x,y,z in [(2.8,12.36,149.5),(4.3,12.45,150.44),(5.8,11.94,150.64),(7.4,10.8,150.39),(8.3,10,150.8)]],[.09,.34,.49,.33,.03],ink,head)
    strand([(s*x,y,z) for x,y,z in [(2.4,12.5,152.92),(4.6,12.2,153.1),(6.3,11.5,153.29),(8.6,9.7,152.64)]],[.19,.61,.58,.08],hair,head)
    for j in range(3):
        x=6.3+j*.7
        line([(s*x,11.4-j*.42,146.6),(s*(x+.39),11.19-j*.43,147.29)],.105,'D9795F',head,5)
loft([(145.25,.65,.5,0,12.6),(145.97,1.37,1.45,0,12.67),(147,1.05,1.36,0,12.55),(149,.58,.45,0,12.34)],'FCA873',head,10)
strand([(-2.94,12.17,143.4),(-1.58,12.69,143.14),(.3,12.78,143.02),(2.07,12.54,143.19),(3.16,12.1,143.63)],[.06,.24,.23,.24,.08],'823D38',head)
# Swept, tousled cap. Individual tapered locks at the silhouette.
def lock(points,radii,color,bone):
    # Smooth the silhouette and taper along the same curve as the centre line.
    keys=[Vector((*p,r)) for p,r in zip(points,radii)]
    curve=[]
    for i in range(len(keys)-1):
        a,b,c,d=keys[max(0,i-1)],keys[i],keys[i+1],keys[min(i+2,len(keys)-1)]
        for t in (0,.5):
            curve.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))))
    curve.append(keys[-1])
    line([p.xyz for p in curve],[p.w for p in curve],color,bone,9)
ball((0,-3.15,155.3),(13.68,12.9,13.41),hair,head,26,16)
ball((0,3.8,159.98),(12.58,10.45,8.48),'31232B',head,22,12)
for s in [-1,1]:
    lock([(s*9,-4,162),(s*13.8,-5,158.2),(s*16.4,-6.1,156.9)],[3.3,1.95,.03],hair,head)
    lock([(s*6,-9.6,163),(s*9.4,-12,161),(s*11,-15.8,162.8)],[3.2,2.2,.04],'372730',head)
ball((0,-6.1,149.1),(12.3,9.2,8.7),hair,head,22,12)
for s in (-1,1):
    for j in range(5):
        lock([(s*8,-3-j*1.6,158),(s*11,-j*2.4,152),(s*(12-j*.6),-j*2.86,143.6-j*.61),(s*(13-j*.56),-j*3.2,141.51-j*.47)],[4,3.3,1,.04],hair,head)
    lock([(s*8,5,159),(s*11,5.8,153),(s*10.6,6.7,146.62)],[4.9,2.91,.15],hair,head)
for x,y,z,dx,dz,r in [(-10,5,159,-7,-4,4),(-6,10,161,-8,-6,4.3),(-2,10,160,-6,-9,3.6),(4,10,161,-6,-6.7,4.6),(7,8,161,-3,-9.8,3.7),(9,5,160,1,-7,3.1),(9,3,160,6,-6,3),(-8,3,163,-8,-.4,4.25),(1,5,166,-12,-1,3),(-2,1,165,-11,4.7,3.2),(2,3,166,-6,4.9,2.7),(9,0,162,6,-.6,3.0),(6,-4,163,7,4,3)]:
    pts=[(x*.63,y*.6,z-3),(x,y,z),(x+dx*.56,y+2,z+dz*.33+.7),(x+dx,y+3,z+dz)]
    lock(pts,[r,r*1.03,r*.67,.065],random.choice([hair,'36262B','291E26','30232A']),head)
    if y>4: lock([(x,y+r,z+.53),(x+dx*.52,y+2+r*.66,z+dz*.33+1),(x+dx*.83,y+3+r*.26,z+dz*.8)],[.03,.29,.025],'60413F',head)
# Shell, ribbed hem, zipper and pocket seams
def crease(x,y,z,k,t):
    return (x*(1+.017*sin(6*t+k)),y+.32*sin(5*t+.71*k),z+.48*sin(4*t+k*.38))
loft([(80,16.4,11.9,0,0,.57),(82,18,12.7),(85,19.5,13.6),(87,18.4,13,0,0,.83),(90,20,13.8),(93,19,13.3),(96,19.6,13.6),(107,19.6,13.8),(118,21,14),(122,22,13.8),(126,22,12.1),(129,18,10),(131,11,8.4),(132,6,6)],amber,coat,28,.81,warp=crease)
loft([(79.8,16.8,12.1),(80.5,17.6,12.66),(83.5,17.7,12.91)],'BF6D20',coat,24,.8)
for s in (-1,1):
    line([(s*.51,y,z) for z,y in [(80,12.5),(84,13.8),(89,14.15),(97,13.9),(109,14.42),(120,14.53),(124,13.6),(129,10.5)]],.34,trim if s==-1 else 'FFE296',coat)
    for i in (0,1):line([(s*x,y-i*.23,z-i*.79) for x,y,z in [(10,12.9,90),(13.36,11.6,95.7),(16.7,9.3,100.1)]],.55,rust if i==0 else 'FFCC56',coat)
    for h in [87,92,110]:
        strand([(s*16,9.55,h+3),(s*12,12.28,h+1),(s*6,13.83,h)],[.07,.47,.03],'DA8020',coat)
    strand([(s*9,-7,134),(s*13,2,132),(s*8.9,10.7,129),(s*1,14,123)],[6.4,5.4,3.5,.4],gold,ch)
    line([(s*5,14,127),(s*4.44,14.7,122),(s*5.36,14.6,116)],.31,'573827',ch)
    ball((s*5.36,14.6,116),(.43,.42,1),'FDE1AA',ch,8,4)
ball((0,-10,130),(18.3,10.4,8.6),'EE901A',ch,22,10)
# Rolled edge of the hood, visible above the backpack.
strand([(-15,-14,133),(-10,-17.7,134.3),(0,-18.7,135.1),(10,-17.7,134.3),(15,-14,133)],[.09,.52,.63,.52,.09],'FFD269',ch)
loft([(124,7,7,0,-.4),(128,10,9),(132,9.5,8.8),(134,7.8,7.5)],'503329',ch)
ball((0,14.74,121),(.65,.51,1.55),'544D42',ch)
# Backpack with a handle, piping, front compartment and canvas straps.
loft([(87,12,6,0,-18,.73),(90,16.2,8,0,-18),(94,16.6,8.6,0,-18),(117,16,8.9,0,-17),(123,13,7,0,-17),(126,8,5.8,0,-17)],bag,ch,24,.54)
loft([(91,12,3,0,-27),(94,14,4,0,-27),(103,13.8,4,0,-27),(106,11,3,0,-27)],'334864',ch,18,.48)
line([(-12,-29,103),(-8,-31,104),(8,-31,104),(12,-29,103)],.59,'141D30',ch)
line([(-6,-21,124),(-4,-21,130),(4,-21,130),(6,-21,124)],1.35,bag,ch)
line([(-3,-26.32,115),(3,-26.32,115)],1.39,'CC8850',ch)
for s in (-1,1):
    line([(s*x,y,z) for x,y,z in [(11,-22,90),(15.62,-22,95),(15.5,-22,114),(13,-22,121),(9,-22,124)]],.57,'495879',ch)
    line([(s*x,y,z) for x,y,z in [(10,-19,115),(15,-11,128),(15,-4,131),(15,4,130),(14,10,126),(13,12.4,120),(14,11.5,112),(16.5,9,106),(19,2,99),(16,-13,93)]],2.04,bag,coat,10)
    line([(s*13.9,13.59,113),(s*15,13.14,110)],2,'121D31',coat)
    line([(s*12.55,14.45,112),(s*16.55,13.51,111)],.53,'B88F65',coat)
    line([(s*11,-30.5,104),(s*10,-31.4,100.5)],.66,'DC9651',ch)
# Sleeves, placket, relaxed hands and individual fingers.
for s in (-1,1):
    def limb(name):return sidebone(s,name)
    ua,fa,hand=map(limb,('UpperArm','LowerArm','Hand'))
    def arm(x,y,z):
        t=abs(x)
        if t<26:return mix((t-12)/14,ch,ua)
        if t<65:return mix((t-40)/11,ua,fa)
        return mix((t-65)/7,fa,hand)
    def sleeve(x,y,z,k,u):
        fold=max(0,1-abs(abs(z)-44)/12)
        return x+.33*fold*sin(3*u+k),y,z+s*(.7*sin(2*u+.58*k)+fold*1.48*cos(u+.37*k))
    loft([(s*t,h,d,123,0,v) for t,h,d,v in [(14,6,7,.8),(18,9,9,.96),(22,9.7,9.6,1),(26,9.4,9,1),(31,8.53,8.6,1),(35,8.2,8.2,1),(39,8.7,8.8,.97),(42,7.9,7.9,.73),(44,8.8,8.7,1),(47,7.8,7.6,.76),(50,8.3,8.2,.99),(59,7.4,7.1,1),(62,6.6,6.7,.87),(64,7.15,7.4,1),(66,6,6,.96)]],amber,arm,16,axis=0,warp=sleeve)
    loft([(s*t,r,r,123,0) for t,r in [(65.2,5.65),(67,5.66),(69,4.92)]],'C8741E',fa,16,axis=0)
    for t in (66.2,68.7):loft([(s*t,5.73,5.73,123,0),(s*(t+.4),5.6,5.6,123,0)],trim,fa,14,axis=0)
    loft([(s*t,r,b,h,0) for t,r,b,h in [(68,3.4,4,123),(71,3.45,4.3,123),(75,3.15,4.93,123),(78,2.65,4.2,122.7)]],skin,arm,14,axis=0)
    for j in range(4):
        y=3.37-j*2.2;e=[83,84,83.5,82][j]
        line([(s*76,y,123),(s*(e-3),y,122.1),(s*e,y,119),(s*(e-.5),y,117.86)],[1.34,1.22,1.17,.72],skin,hand,8)
    line([(s*72,3,123),(s*74,5.21,121.8),(s*77,6.1,119.8),(s*78,6,119.23)],[2.3,1.95,1.7,.61],skin,hand)
    # Chinos with ankle turn-ups
    thigh,shin,foot=map(limb,('UpperLeg','LowerLeg','Foot'))
    def leg(x,y,z):
        if z>70:return mix((z-74)/12,thigh,'Hips')
        if z>20:return mix((z-40)/13,shin,thigh)
        return mix((z-7)/7,foot,shin)
    loft([(z,r,d,s*x,y,v) for z,r,d,x,y,v in [(12,6,6,10,0,.78),(17,7.2,7.4,10,0,1),(19,8,8,10,0,1),(20,7.4,7.2,10,0,.74),(24,7.71,8,10,-.4,1),(36,8.14,8.5,10,0,1),(41,8,8,10,1,.84),(45,8.7,9.33,10,1,1),(48,8.6,9.3,10,1,.95),(52,8.49,9,10,.6,1),(62,9.1,10,10,0,1),(73,9.67,10.88,9.8,0,.93),(80,10.1,11.6,9.2,0,.78),(85,9.3,11,8.5,0,.64)]],blue,leg,18,.9,warp=crease)
    loft([(z,r,r,s*10,0) for z,r in [(12.5,7.51),(13,7.73),(17,7.8),(17.65,7.4)]],'475571',shin,16)
    loft([(z,r,d,s*10,y) for z,r,d,y in [(.3,6.68,13.98,6),(.82,7.2,14.51,6),(2.9,7.5,14.65,6),(4.2,7.4,14.5,6)]],ice,foot,24,.75)
    loft([(z,r,d,s*10,y) for z,r,d,y in [(4,7.3,14.46,6),(6.37,7.2,13.93,5.76),(8.2,6.9,11.6,4),(10.15,6.5,8.8,1.6),(13.96,6.1,6.4,0)]],'F2DAB1',foot,22,.79)
    for i in range(3):line([(s*10-3.8,7+i*2,10.5-i*.57),(s*10,7+i*2,11-i*.57),(s*10+3.8,7+i*2,10.5-i*.57)],.47,'FFF9DE',foot)
    line([(s*16.66,-2,8),(s*17.22,4,5.7),(s*17,8,6.8)],.72,'BD7534',foot)
ball((0,0,80),(17.9,12.4,9),blue,'Hips',18,8)
# Single mesh, flat vertex paint, shared bone names for retargeting.
mesh=bpy.data.meshes.new('C4_Daypack')
mesh.from_pydata(P,[],F);mesh.update()
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
for p in mesh.polygons:p.use_smooth=True
colors=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
for i,c in enumerate(C):colors.data[i].color=c
mesh.color_attributes.active_color=colors
mat=bpy.data.materials.new('Rain yellow');mat.use_nodes=True
node=mat.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Pigment'
mat.node_tree.links.new(node.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
mesh.materials.append(mat)
body=bpy.data.objects.new('C4_Coat',mesh)
bpy.context.collection.objects.link(body)
rig=bpy.data.armatures.new('RainRig');actor=bpy.data.objects.new('Daypack',rig)
bpy.context.collection.objects.link(actor)
bpy.context.view_layer.objects.active=actor
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    v=rig.edit_bones.new(name)
    def xyz(p):return (p[0]*.01,-p[1]*.01,p[2]*.01)
    v.head=xyz(a);v.tail=xyz(b)
    if parent:v.parent=rig.edit_bones[parent]
for a,b,key,parent in [(82,96,'Hips',None),(96,109,'Spine','Hips'),(109,129,'Chest','Spine'),(129,140,'Neck','Chest'),(140,165,'Head','Neck')]:
    bone(key,(0,0,a),(0,0,b),parent)
for s in (-1,1):
    names=[sidebone(s,x) for x in ('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes')]
    parent='Chest'
    for i,(a,b) in enumerate([(7,20),(20,45),(45,69),(69,78)]):
        bone(names[i],(s*a,0,123),(s*b,0,123),parent);parent=names[i]
    pts=[(10,0,82),(10,1,46),(10,0,9),(10,13,4),(10,19,4)]
    for i in range(4):
        def legpos(k):x,y,z=pts[k];return (s*x,y,z)
        bone(names[4+i],legpos(i),legpos(i+1),'Hips' if i==0 else names[3+i])
bpy.ops.object.mode_set(mode='OBJECT')
groups={b.name:body.vertex_groups.new(name=b.name) for b in rig.bones}
for i,weights in enumerate(W):
    for k,v in weights.items():
        if v>0:groups[k].add([i],v,'REPLACE')
body.parent=actor
body.modifiers.new('Locomotion','ARMATURE').object=actor
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'C4Hero.blend'))
bpy.ops.export_scene.fbx(filepath=str(out/'C4Hero.fbx'),object_types={'MESH','ARMATURE'},add_leaf_bones=False,bake_anim=False,axis_forward='-Z',axis_up='Y',colors_type='SRGB',apply_scale_options='FBX_SCALE_UNITS')
print('C4',len(mesh.vertices),len(mesh.loop_triangles),body.dimensions[:])
