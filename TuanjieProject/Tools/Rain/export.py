"""Export C4 frame 14 from Blender 4.5.3 using the project's NCM1 importer."""
import bpy, gzip, io, struct, sys
import numpy as np
from PIL import Image
from pathlib import Path

project = Path(__file__).resolve().parents[2]
src = project.parent/'南川路-美术预览/雨街-C4/南川路-雨天卖伞.blend'
dest = project/'Assets/Art/Rain/RainStreet.ncm'
# Keep the original diorama intact. The live C4 presenter uses a separate version of Sale.
counter_only = '--counter' in sys.argv
if counter_only:
    dest = project/'Assets/Runtime/Blockout/Resources/C4Counter.ncm'
if '--source' in sys.argv:
    src=Path(sys.argv[sys.argv.index('--source')+1])
bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
scene = bpy.context.scene
scene.frame_set(14)
dg = bpy.context.evaluated_depsgraph_get()
atlas = Image.new('RGB',(2048,1024))
regions = {}
for name,x,y,w,h in [('Breakfast',8,8,2000,447), ('Station',8,480,510,510), ('Price',544,480,700,495)]:
    img = bpy.data.images[name+'.png']
    sign = Image.open(io.BytesIO(img.packed_file.data)).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
    atlas.paste(Image.fromarray(np.pad(np.asarray(sign),((6,6),(6,6),(0,0)),mode='edge')),(x-6,y-6))
    regions[name] = ((x,1024-y-h),(w,h))

def group(o):
    root=o
    while root.parent: root=root.parent
    name=root.name
    if name.startswith(('飘雨','雨点 ·','笼屉热气')): return None
    if name.startswith(('少年 ·','姑娘 ·','交接中的','脚下 ·','十八元','摊伞立杆','伞轴','万向接头','撑开的伞')): return 'Sale'
    if name.startswith('湿地 · 红影'): return 'Sale'
    if name.startswith(('等车 ·','行人 ·','阿婆')): return 'People'
    if name.startswith('入站 ·'):return 'Bus'
    if name.startswith(('香樟','近景 ·','樟树','垂枝','陶盆')):return 'Trees'
    if o.active_material and o.active_material.name=='玻璃':return 'Glass'
    if name.startswith(('湿石板','积水沥青','砖沿','磨损','湿地 ·','盲道','车道线','斑马线','铺装基层','边线','路沿')):return 'Street'
    if name.startswith(('顶棚','棚顶','拱梁','立柱','背板','檐口','Station','站牌','长椅','椅边','镶边')):return 'Shelter'
    return 'Shopfronts'

def array(items,key,n,dtype='f'):
    a=np.empty(len(items)*n,dtype=dtype)
    items.foreach_get(key,a)
    return a.reshape(-1,n)

def paint(m):
    c=np.array(m.diffuse_color[:3])
    glow={'窗':108,'亮':255,'灯':255,'橘光':255,'灯影':195,'倒映':132,'红影':138,'霞光':80,'落雨':130,'镍白':45,'天青':42}.get(m.name,0)
    if m.name in regions:return [255,255,255,52]
    if m.name=='玻璃':c=np.array([.27,.51,.52])
    return [*np.rint(np.clip(c,0,1)**(1/2.2)*255),glow]

groups={}
for obj in scene.objects:
    if obj.hide_render or obj.type not in ('MESH','CURVE','FONT'):continue
    key=group(obj)
    if counter_only:
        root=obj
        while root.parent:root=root.parent
        if key!='Sale' or root.name.startswith('少年 ·'):continue
        key='Shopfronts'  # main mesh name used by MorningImporter
    if not key:continue
    o=obj.evaluated_get(dg)
    mesh=o.to_mesh()
    mesh.calc_loop_triangles()
    if len(mesh.loop_triangles)==0:
        o.to_mesh_clear()
        continue
    transform=np.array(o.matrix_world)
    tri=array(mesh.loop_triangles,'loops',3,'i')
    verts=array(mesh.loops,'vertex_index',1,'i').ravel()
    pos=array(mesh.vertices,'co',3)[verts]@transform[:3,:3].T+transform[:3,3]
    normal=array(mesh.corner_normals,'vector',3)@np.linalg.inv(transform[:3,:3])
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],.0001)
    uv=np.full((len(pos),2),-1.,dtype='f')
    if o.active_material.name in regions:
        p,size=regions[o.active_material.name]
        uv[:]=(array(mesh.uv_layers.active.data,'uv',2)*size+p)/(2048,1024)
    elif obj.name.startswith(('湿石板','积水沥青')):
        uv[:,0]=-2 if obj.name.startswith('湿石板') else -3
    palette=np.array([paint(m.material) for m in o.material_slots])
    colors=palette[np.repeat(array(mesh.polygons,'material_index',1,'i').ravel(),array(mesh.polygons,'loop_total',1,'i').ravel())]
    groups.setdefault(key,[]).append((np.hstack([pos,normal,colors,uv]),tri))
    o.to_mesh_clear()

assert set(groups)==({'Shopfronts'} if counter_only else {'Shopfronts','Shelter','Trees','People','Bus','Glass','Street','Sale'})
buf=io.BytesIO()
atlas.save(buf,format='PNG')
tmp=dest.with_suffix('.tmp')
with gzip.GzipFile(filename=str(tmp),mode='wb',compresslevel=5,mtime=0) as f:
    f.write(b'NCM1'+struct.pack('<i',len(buf.getvalue()))+buf.getvalue())
    f.write(struct.pack('<i',len(groups)))
    for k,parts in groups.items():
        chunks=[]; offset=0; triangles=[]
        for v,t in parts:
            chunks.append(v);triangles.append(t+offset);offset+=len(v)
        a=np.round(np.vstack(chunks),5).astype('<f4')
        a[a==0]=0
        v,ix=np.unique(a.view('V48').ravel(),return_inverse=True)
        v=v.view('<f4').reshape(-1,12)
        t=ix.ravel()[np.vstack(triangles)]
        print(k,len(v),len(t),flush=True)
        assert len(v)<1000000 and t.size<=6000000 and np.isfinite(v).all()
        f.write(bytes([len(k)])+k.encode()+struct.pack('<ii',len(v),t.size))
        for data in (v[:,[0,2,1]],v[:,[3,5,4]],v[:,6:10].astype('u1'),v[:,10:],t.astype('<i4')):
            f.write(data.tobytes())
tmp.replace(dest)
print(dest,dest.stat().st_size)
