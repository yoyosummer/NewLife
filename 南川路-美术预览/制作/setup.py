"""Blender 4.5.3, run with bpy + Pillow and NumPy from repo root."""
import bpy as b, os, sys, math
from mathutils import Vector,Matrix
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import numpy as np
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parents[1]
art=root/'TuanjieProject/Assets/Art/Characters/Protagonist'
src=next(root.glob('失*/Life*/Blender/Style/C2*.blend'))
b.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
sc=b.context.scene
O=list(sc.collection.objects)
def vec(p):return Vector(p)
def newmat(name):
 m=b.data.materials.new(name);m.use_nodes=True
 return m,m.node_tree.nodes,m.node_tree.links.new,m.node_tree.nodes.get('Principled BSDF')
def register(obj,col):
 for c in list(obj.users_collection):c.objects.unlink(obj)
 col.objects.link(obj)
def collection(name):
 c=b.data.collections.new(name);sc.collection.children.link(c)
 return c
def sign(o,text,bg,fg):
 w,h=1024,round(1024*o.dimensions.z/o.dimensions.x)
 # Typeset new shop fascias as UV textures.
 im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
 d.rectangle((5,5,w-6,h-6),outline=fg,width=2)
 font=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',int(min(.78*h,w*.87/len(text))),index=0)
 x,y,X,Y=font.getbbox(text);d.text(((w-x-X)/2,(h-y-Y)/2),text,font=font,fill=fg,stroke_width=1,stroke_fill=fg)
 import tempfile
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'fascia.png';im.save(path)
  tex=b.data.images.load(str(path));tex.name=text;tex.pack();tex.filepath_raw='//'+text+'.png'
 node=next(node for node in o.active_material.node_tree.nodes if node.type=='TEX_IMAGE');node.image=tex
def hero(angle):
 b.ops.import_scene.fbx(filepath=str(art/'Protagonist_Rigged.fbx'),use_image_search=False)
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 mesh=next(o for o in sc.objects if o.type=='MESH' and o.parent==rig)
 action=next(a for a in b.data.actions if 'idle' in a.name.lower())
 rig.animation_data_create();rig.animation_data.action=action
 sc.frame_set(int(action.frame_range[0])+2)
 mat,nodes,link,bs=newmat('黄外套 / 街头晨光')
 def tex(name,non=False):
  t=nodes.new('ShaderNodeTexImage');t.image=b.data.images.load(str(art/'Textures'/('Protagonist_'+name+'.png')))
  if non:t.image.colorspace_settings.name='Non-Color'
  t.image.pack()
  return t.outputs['Color']
 link(tex('Diffuse'),bs.inputs[0]);link(tex('Roughness',True),bs.inputs['Roughness'])
 norm=nodes.new('ShaderNodeNormalMap');norm.inputs[0].default_value=.55
 link(tex('Normal',True),norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
 mesh.data.materials.clear();mesh.data.materials.append(mat)
 g=b.context.evaluated_depsgraph_get()
 obj=mesh.evaluated_get(g)
 # Bake only the idle pose for this still, leaving the game rig untouched.
 data=b.data.meshes.new_from_object(obj,depsgraph=g)
 tr=Matrix.Rotation(math.radians(angle),4,'Z')@obj.matrix_world
 data.transform(tr)
 verts=np.zeros(3*len(data.vertices),dtype='f')
 data.vertices.foreach_get('co',verts);verts=verts.reshape(-1,3)
 mn=verts.min(axis=0);mx=verts.max(axis=0);center=(mx+mn)*.5
 f=1.70/(mx[2]-mn[2])
 data.transform(Matrix.Translation((-center[0],-center[1],-mn[2])))
 player=b.data.objects.new('黄外套 / 待机 1.70 m',data);cast.objects.link(player)
 player.scale=(f,f,f);player.location=(3,3,.026)
 b.data.objects.remove(mesh,do_unlink=True);b.data.objects.remove(rig,do_unlink=True)
 return player
def camera(name,x,y,z,width,tilt=34):
 c=sc.camera.copy();c.data=c.data.copy();c.name=name;cameras.objects.link(c)
 c.data.type='ORTHO';c.data.ortho_scale=width
 c.rotation_euler=(math.radians(90-tilt),0,math.radians(30))
 c.location=vec((x,y,z))+c.rotation_euler.to_matrix()@vec((0,0,35))
 return c
def grade():
 sc.use_nodes=True;t=sc.node_tree;t.nodes.clear()
 def node(kind,x,y):
  o=t.nodes.new('CompositorNode'+kind);o.location=(x,y);return o
 link=t.links.new
 src=node('RLayers',-900,150)
 hue=node('HueSat',-690,150);hue.inputs['Saturation'].default_value=1.13
 link(src.outputs['Image'],hue.inputs['Image'])
 glow=node('Glare',-460,180);glow.glare_type='FOG_GLOW';glow.quality='HIGH'
 if 'Strength' in glow.inputs:glow.inputs['Strength'].default_value=.19
 if 'Threshold' in glow.inputs:glow.inputs['Threshold'].default_value=1.7
 link(hue.outputs[0],glow.inputs['Image'])
 edge=node('Filter',-460,-220);edge.filter_type='SOBEL'
 link(hue.outputs[0],edge.inputs['Image'])
 lum=node('RGBToBW',-210,-210);link(edge.outputs[0],lum.inputs[0])
 fade=node('Math',10,-210);fade.operation='MULTIPLY';fade.inputs[1].default_value=.13;fade.use_clamp=True;link(lum.outputs[0],fade.inputs[0])
 ink=node('MixRGB',210,140);ink.blend_type='MULTIPLY'
 link(fade.outputs[0],ink.inputs[0]);link(glow.outputs[0],ink.inputs[1]);ink.inputs[2].default_value=(.18,.095,.068,1)
 final=node('Composite',450,150);link(ink.outputs[0],final.inputs[0])
START,firstRing,firstVendor,treeBegin,treeEnd,table,board,shopEnd=643,3055,3157,3466,4176,2791,2826,2265
dx=4.78;dy=3.45
cast=collection('行人 / Actors')
shops=collection('南川路 / 临街商铺')
props=collection('摊位 / 道具')
road=collection('南川路 / 铺装')
trees=collection('行道树')
def shift(o,x,y,z=0):o.location+=vec((x,y,z))
def copy(o,col,x,y):
 v=o.copy();col.objects.link(v);shift(v,x,y);return v
# Reconstruct the 7 m carriageway at Y = -4.5. North curb -1, south curb -8.
for i,o in enumerate(O):
 x,y,z=o.location
 if o.type=='CAMERA' or o.type=='LIGHT' and o.data.type=='SUN':continue
 shift(o,dx,dy)
 if i<START:
  register(o,road)
  if i==1:o.dimensions.y=16.65
  if i<2:continue
  if abs(y+3.04+round((-3.04-y)/.75)*.75)<.001 and abs(x-5.35)<.001 and o.dimensions.x>2:
   o.location.x=4;o.location.y=-1.40-round((-3.04-y)/.75)*.686;o.dimensions.x=3;continue
  if abs(y+5.45)<.002:o.location.y=-4.5;continue
  if y<=-2.13:
   o.location.y=y+1.14
   if abs(y+2.14)<.002:copy(o,road,0,-7)
  if abs(y+1.62)<.002:
   copy(o,road,.41,-2.16);copy(o,road,0,-1.44)
   if abs(y+1.62)<.002:copy(o,road,.41,-.72)
  if o.dimensions.y>.6 and o.dimensions.x<.82:
   copy(o,road,0,-13.95)
  if -1.01<=y<=-.79 and o.dimensions.x<.61 and z>0:o.location.y-=1.5
  if y<-2.35 and abs(y+2.54)<.01 and abs(o.location.x-4)<1.3:o.location.x+=2
  continue
 if firstRing<=i<firstRing+32:
  shift(o,3.025-dx,3.67-dy);register(o,cast)
 elif firstRing+32<=i<firstVendor:
  o.hide_render=True;o.hide_viewport=True
 elif firstVendor<=i<treeBegin:
  register(o,cast)
  if y<-3:shift(o,1.64,-2.6)
  if i>=3455:shift(o,-.98,-.51)
 elif treeBegin<=i<treeEnd:
  register(o,trees)
  d=[(-1.25,-.75),(.05,-1.9),(0,0),(0,-3.2),(0,-3.2)][(i-treeBegin)//142]
  shift(o,*d)
 elif table<=i<table+35:shift(o,.62+3.42-dx,2.98+.35-dy);register(o,props)
 elif board<=i<board+8:shift(o,5.48-.96-dx,3.7-.54-dy);register(o,props)
 elif 1.58<x<1.60 and abs(y+4.11)<.25 or abs(y+4.11)<.43 and abs(x-1.59)<.41 and z<0:shift(o,.65,-2.31)
 elif i>=treeEnd and abs(y+2.3)<.13 and z<0:shift(o,0,-2.31)
 elif i<shopEnd:register(o,shops)
 else:register(o,props)
# Shift repair shop nearer to the stall, retaining a pedestrian gap.
for i in [*range(1119,1399),*range(2111,2250),*range(2260,2265),*range(3043,3055)]:
 o=O[i];o.location.x=10.14+(o.location.x-dx-9.14)*.76;o.scale.x*=.76
for i in range(3244,3331): O[i].hide_render=True;O[i].hide_viewport=True
for i in range(3331,3368):shift(O[i],-1.63,-1.2)
for i in range(3368,3405):shift(O[i],-1.0,0)
for i in range(2728,2756):shift(O[i],-2.85,0)
for i in range(2936,2950):shift(O[i],-1.22,.23)
for i in range(2964,2989):shift(O[i],-.95,-1.02)
sign(O[1899],'南 川 水 果 店','#006d67','#fff1cc')
sign(O[2138],'老 周 修 车 铺','#164882','#fff1cc')
for i in range(3055,3087):O[i].hide_render=True;O[i].hide_viewport=True
b.ops.mesh.primitive_torus_add(location=(3,3,.036),major_radius=.46,minor_radius=.014,major_segments=96,minor_segments=8)
ring=b.context.object;register(ring,cast);ring.name='脚下定位圈'
m,n,l,bs=newmat('晨光 / 定位');e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.76,.32,1);e.inputs[1].default_value=1.7;l(e.outputs[0],n.get('Material Output').inputs['Surface']);ring.data.materials.append(m)
# Free the sightline from the main counter to the shopkeeper.
for i in range(3157,3194):shift(O[i],2.08,.03)
for i in range(4176,4194):shift(O[i],0,-.7)
for o in O:
 if o.type=='LIGHT' and o.data.type=='SUN':
  o.data.angle=.14
hero(205)
for i in range(4623,4629):shift(O[i],0,-.70)
for i in [414,415]:O[i].hide_render=True;O[i].hide_viewport=True
# Reserve the left half of the counter for the price so the player's head never covers it.
tag=O[2568];tag.scale.x*=.47;shift(tag,-.79,-.015,0)
b.context.view_layer.update()
sign(tag,'鲜肉包 2元','#a42316','#fff7bd')
for i in range(2728,2756):shift(O[i],-9.42,-1.20)
for i in range(9,13):
 for k in range(1,7):
  copy(O[i],road,-.6*k,0)
  copy(O[i+396],road,.6*k,0)
# Align the commuter sightline and keep the right edge of the awning clear.
for o in O[3157:3194]:shift(o,.1,0)
for o in O[3608:3750]:shift(o,.58,0)
for o in O[3368:3405]:shift(o,0,-.54)
def steam(x,y,z,seed):
 # A noise-shaped volume that thins towards the top of the plume.
 mat,n,l,bs=newmat('笼屉热气 '+str(seed));n.remove(bs)
 def op(kind,a,c):
  p=n.new('ShaderNodeMath');p.operation=kind
  for k,v in enumerate([a,c]):
   if isinstance(v,(float,int)):p.inputs[k].default_value=v
   else:l(v,p.inputs[k])
  return p.outputs[0]
 tc=n.new('ShaderNodeTexCoord').outputs['Generated']
 noise=n.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['W'].default_value=seed;noise.inputs['Scale'].default_value=3.2;noise.inputs['Detail'].default_value=3;l(tc,noise.inputs[0])
 m=n.new('ShaderNodeVectorMath');m.operation='DISTANCE';l(tc,m.inputs[0]);m.inputs[1].default_value=(.5,.5,.42)
 falloff=op('MAXIMUM',op('SUBTRACT',.49,m.outputs['Value']),0.)
 density=op('MULTIPLY',op('MAXIMUM',op('SUBTRACT',noise.outputs[0],.41),0),op('MULTIPLY',falloff,15.))
 scatter=n.new('ShaderNodeVolumePrincipled');l(density,scatter.inputs['Density']);scatter.inputs['Color'].default_value=(1,.96,.88,1)
 l(op('MULTIPLY',density,.52),scatter.inputs['Emission Strength'])
 scatter.inputs['Emission Color'].default_value=(1,.89,.71,1)
 l(scatter.outputs[0],n.get('Material Output').inputs['Volume'])
 b.ops.mesh.primitive_cube_add(location=(x,y,z+.37));o=b.context.object;o.scale=(.32,.29,.52);o.rotation_euler.y=.20;o.name='蒸汽';o.data.materials.append(mat);register(o,props)
for i,(x,h) in enumerate([(-3.85,1.66),(-3.1,1.5),(-2.37,1.36),(-1.62,1.66)]):steam(x+dx,1.22+dy,h,i+1)
cameras=collection('镜头 / Camera')
sc.camera.hide_render=True
wide=camera('01 · 白模默认视野',3,3,.72,5.11875*32/9)
close=camera('02 · 早餐窗口',3.05,3.28,1.79,13.2)
sc.camera=wide
grade()
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.resolution_x=2560;sc.render.resolution_y=1440
sc.render.filepath='//南川路-清晨.png'
sc.view_settings.exposure=.18
sc.render.use_file_extension=True
b.context.preferences.filepaths.save_version=0
if 'draft' not in sys.argv:
 b.ops.wm.save_as_mainfile(filepath=str(out/'南川路-阿婆早点.blend'),compress=True)
def render(cam,name,w,samples):
 sc.camera=cam;sc.render.filepath=str(out/(name+'.png'))
 sc.render.resolution_x=w;sc.render.resolution_y=w*9//16;sc.cycles.samples=samples
 b.ops.render.render(write_still=True)
if 'draft' in sys.argv:render(wide,'制作/draft',1152,4);render(close,'制作/close',1024,3)
else:
 render(wide,'01-南川路-游戏视角',2560,16)
 render(close,'02-阿婆早点-近景',2240,14)
