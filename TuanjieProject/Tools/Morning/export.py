"""Run using bpy 4.5.3, numpy 1.26.4 and Pillow. Reads the approved, packed Blender still."""
from pathlib import Path
import gzip, io, struct, math, re, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from PIL import Image

project=Path(__file__).resolve().parents[2]
src=project.parent/'南川路-美术预览/南川路-阿婆早点.blend'
dest=project/'Assets/Runtime/Blockout/Resources/Morning.ncm'
bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
dg=bpy.context.evaluated_depsgraph_get()
# Numbering in the art scene follows c23scene.py. Group by use, not by material.
def index(o):
    if o.name=='crown':return 3607
    match=re.fullmatch(r'part\.(\d+)',o.name)
    if not match:return -1
    n=int(match[1])
    return n+5 if n>=4171 else (-1 if n>=3607 else n)

def sector(i):
    if 3466<=i<=3607:return 'Canopy'
    if 643<=i<1399 or 1872<=i<2265:return 'Shopfronts'
    if 2265<=i<3055 or 3157<=i<3466:return 'StreetLife'
    if 4176<=i<4410 or 4503<=i<4635:return 'Details'
    if 473<=i<643 or 4635<=i<5067 or 5123<=i<5186:return 'Litter'

# Atlas of original embedded sign textures, with edge padding for mipmaps.
atlas=Image.new('RGB',(2048,2048),'white')
rects={}; ax=ay=row=0
def pack(mat):
    global ax,ay,row
    if mat.name in rects:return rects[mat.name]
    tex=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    img=Image.open(io.BytesIO(tex.packed_file.data)).convert('RGB')
    img.thumbnail((1000,300),Image.Resampling.LANCZOS)
    w,h=img.size
    if ax+w+12>2048:ax=0;ay+=row;row=0
    assert ay+h+12<=2048
    atlas.paste(Image.fromarray(np.pad(np.asarray(img),((6,6),(6,6),(0,0)),mode='edge')),(ax,ay))
    rects[mat.name]=((ax+6,2048-ay-6-h),(w,h))
    ax+=w+12;row=max(row,h+12)
    return rects[mat.name]

def array(items,key,n,dtype='f'):
    a=np.empty(len(items)*n,dtype=dtype);items.foreach_get(key,a);return a.reshape(-1,n)
def paint(m):
    c=m.name.strip('+~')[:6]
    return [*bytes.fromhex(c),255 if m.name.startswith('+') else 0]

groups={}
for obj in bpy.context.scene.objects:
    i=index(obj);key=sector(i)
    if obj.hide_render or obj.type!='MESH' or not key:continue
    if 3033<=i<=3042 or 4410<=i<=4502:continue
    if key=="Litter" and obj.location.y>3:continue
    if 4635<=i<5067 and i%3:continue
    o=obj.evaluated_get(dg);mesh=o.data;mesh.calc_loop_triangles()
    pos=array(mesh.vertices,'co',3)
    tri=array(mesh.loop_triangles,'loops',3,'i')
    verts=array(mesh.loops,'vertex_index',1,'i').flatten()
    norm=array(mesh.corner_normals,'vector',3)
    mat=np.array(o.matrix_world)
    pos=pos[verts]@mat[:3,:3].T+mat[:3,3]
    norm=norm@np.linalg.inv(mat[:3,:3])
    norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],.0001)
    uv=np.full((len(pos),2),-1.,dtype='f')
    if o.active_material.name.startswith('print'):
        p,s=pack(o.active_material)
        uv[:]=(array(mesh.uv_layers.active.data,'uv',2)*s+p)/2048
        colors=np.tile([255,255,255,0],(len(pos),1))
    elif len(o.material_slots)>1:
        palette=np.array([paint(m.material) for m in o.material_slots])
        colors=palette[np.repeat(array(mesh.polygons,'material_index',1,'i').ravel(),array(mesh.polygons,'loop_total',1,'i').ravel())]
    else:colors=np.tile(paint(o.active_material),(len(pos),1))
    if key=='Canopy':
        pos-=(-4.21,1.18,0)
        # Retain leaf clusters but reduce fine quads, shared across every street tree.
        if i==3607:tri=tri.reshape(-1,6)[::3].reshape(-1,3)
    if 2964<=i<2989:pos[:,1]+=.94
    if 3331<=i<3368:pos[:,1]+=.94
    if 3368<=i<3405:continue # keep the crossing clear
    if 3455<=i<3466:pos[:,1]+=.55
    if 4176<=i<=4193 or 4623<=i<=4628:pos[:,1]-=.91
    if 4194<=i<=4211 or 4629<=i<=4634:
        pos[:,1]-=1.48
        pos[:,0]+=1.95
    if 4212<=i<4388: # wire endpoints follow the lamp posts
        side=np.clip((pos[:,0]+.37)/11.993,0,1)
        weight=np.clip((6.02-pos[:,1])/3.9,0,1)
        pos[:,0]+=1.95*side*weight
        pos[:,1]-=(.91+.57*side)*weight
    if key=='Litter':
        pos[:,2]+= .16 if obj.location.z<0 else .02
    else:pos[:,2]+=.014
    chunk=np.hstack([pos,norm,colors,uv])
    groups.setdefault(key,[]).append((chunk,tri))
    # Reuse one balcony bay and the green canopy without the fruit-shop sign.
    if 882<=i<940 and i!=883 or 1872<=i<1998 and i!=1899:
        module=chunk.copy()
        if i<940:
            name='Balcony'
            module[:,:3]-=(3,6.13,3.814)
        else:
            name='Market'
            module[:,:3]-=(-3.87,6.11,.014)
        groups.setdefault(name,[]).append((module,tri))

def merge(chunks):
    chunks_v=[];chunks_t=[];offset=0
    for v,t in chunks:
        chunks_v.append(v);chunks_t.append(t+offset);offset+=len(v)
    t=np.vstack(chunks_t);v=np.vstack(chunks_v)
    v,ix=np.unique(np.round(v[t.flatten()],5),axis=0,return_inverse=True)
    return v,ix.reshape(-1,3)
meshes={name:merge(parts) for name,parts in groups.items()}
assert len(rects)>=20 and len(meshes)==7
print('Meshes:',[(k,len(v),len(t)) for k,(v,t) in meshes.items()])
# Short-range ambient occlusion, leaving sunlight and actor shadows to URP.
v,t=merge([m for k,m in meshes.items() if k not in ('Canopy','Litter','Balcony','Market')])
tree=BVHTree.FromPolygons(v[:,:3].tolist(),t.tolist(),all_triangles=True)
dirs=[]
for j in range(14):
    z=2*(j+.5)/14-1;r=math.sqrt(1-z*z);dirs.append(Vector((r*math.cos(j*2.4),r*math.sin(j*2.4),z)))
def occlusion(v):
    n=Vector(v[3:6]);p=Vector(v[:3])+n*.008
    occ=0
    for d in dirs:
        if d.dot(n)<.06:continue
        hit=tree.ray_cast(p,d,1.18)[3]
        if hit is not None:occ+=1-hit/1.18
    return max(.48,1-occ*.075)
buf=io.BytesIO();atlas.save(buf,format='PNG')
with gzip.GzipFile(filename=str(dest)+'.tmp',mode='wb',mtime=0) as f:
    f.write(b'NCM1');f.write(struct.pack('<i',len(buf.getvalue())));f.write(buf.getvalue())
    f.write(struct.pack('<i',len(meshes)))
    for k,(v,t) in meshes.items():
        print(k,flush=True)
        if k not in ('Canopy','Litter','Balcony','Market'):
            ao=np.array([occlusion(p) for p in v])
            v[:,6:9]*=np.sqrt(ao)[:,None]
        f.write(bytes([len(k)])+k.encode());f.write(struct.pack('<ii',len(v),t.size))
        # Blender Z-up to Unity Y-up. The basis swap also converts the winding.
        f.write(v[:,[0,2,1]].astype('<f4').tobytes());f.write(v[:,[3,5,4]].astype('<f4').tobytes())
        f.write(v[:,6:10].astype('u1').tobytes());f.write(v[:,10:].astype('<f4').tobytes())
        f.write(t.astype('<i4').tobytes())
Path(str(dest)+'.tmp').replace(dest)
print(dest,dest.stat().st_size)
