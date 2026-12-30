"""导出与检查《失业以后》场景。用独立进程避免 Blender 场景间共享数据。"""
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
QX = 'yard river field grove farm bamboo camp square market tea express bus kitchen party'.split()
NC = 'room town market cbd flea night'.split()
QX_NAMES = 'Courtyard Riverside RiceField Orchard Coop Bamboo Lakeside Square Market Teahouse Express BusStop Kitchen Barbecue'.split()
JOBS = {}
for i, key in enumerate(QX):
    entry = 'scene' if i < 2 else 'run'
    JOBS[f'Qingxi/{i+1:02d}-{QX_NAMES[i]}'] = (f'renders/qingxi/{entry}.py',key)
for i, key in enumerate(NC):
    JOBS[f'Nanchuan/{i+1:02d}-{key}'] = ('renders/nc.py',key)
JOBS['Style/C2-C3-Morning'] = ('renders/c23scene.py','c23')
for style, title in zip(['pixel','ink','toy','real'],['A-Pixel','B-Ink','C-Miniature','D-Urban']):
    JOBS['Style/'+title] = ('street.py',style)

def inspect(b, key):
    scene = b.context.scene
    assert scene.camera and scene.camera.data.type == 'ORTHO', key
    assert any(o.type == 'LIGHT' for o in scene.objects), key
    assert any(o.type == 'MESH' for o in scene.objects), key
    assert not b.data.libraries, key
    textures = [i for i in b.data.images if i.source == 'FILE' and i.users]
    assert all(i.packed_file and i.packed_file.size > 0 for i in textures), key
    assert not [p for p in b.utils.blend_paths(absolute=True,packed=False) if p], key
    print('CHECK',key,len(scene.objects),'objects',len(textures),'packed',flush=True)

def save(b, key, target):
    scene = b.context.scene
    scene.render.filepath = '//output/'+key.split('/')[-1]+'.png'
    scene.cycles.device = 'CPU'
    scene['Source'] = ' '.join(JOBS[key])
    for img in b.data.images:
        if img.source == 'FILE' and img.users:
            img.pack()
            img.filepath_raw = '//textures/'+img.name
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.region_3d.view_perspective = 'CAMERA'
                space.shading.color_type = 'MATERIAL'
                space.overlay.show_overlays = False
    target.parent.mkdir(parents=True,exist_ok=True)
    b.context.preferences.filepaths.save_version = 0
    result = b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    assert 'FINISHED' in result, key
    inspect(b,key)

def build(key, target):
    entry, style = JOBS[key]
    # 临时副本使用相同相机、随机种子与灯光，只替换最后的渲染调用。
    with TemporaryDirectory(prefix='lal-') as work:
        stage = Path(work)
        for sub in ('', 'renders','renders/qingxi'):
            (stage/sub).mkdir(exist_ok=True)
            for src in (ROOT/sub).glob('*.py'):
                data = src.read_text(encoding='utf8')
                data = data.replace('b.ops.render.render(write_still=True)', '_save_scene(b)')
                (stage/sub/src.name).write_text(data,encoding='utf8')
        import os
        os.chdir(stage)
        sys.argv = [entry,style,'cpu']
        env = dict(__name__='__main__',__file__=entry,_save_scene=lambda b:save(b,key,target))
        try:
            exec(compile(Path(entry).read_text(encoding='utf8'),entry,'exec'),env)
        finally:
            os.chdir(ROOT)
        assert target.is_file(), target

def verify(keys):
    import bpy
    for key in keys:
        src = ROOT/'Blender'/(key+'.blend')
        bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
        inspect(bpy,key)
        assert bpy.context.scene.get('Source') == ' '.join(JOBS[key])

if __name__=='__main__':
    action,*keys = sys.argv[1:] or ['list']
    keys = keys or list(JOBS)
    if action=='list':
        for k in keys: print(k,*JOBS[k])
    elif action=='check':
        verify(keys)
    elif action=='_save':
        build(keys[0],Path(keys[1]))
    elif action in ('export','rebuild'):
        for k in keys:
            if k not in JOBS: raise ValueError(k)
            target=ROOT/('Blender' if action=='export' else 'Rebuilt')/(k+'.blend')
            if target.exists(): raise FileExistsError(target)
            subprocess.run([sys.executable,str(ROOT/'scenes.py'),'_save',k,str(target)],check=True,cwd=ROOT)
    else:
        raise SystemExit('list | check | export | rebuild [Qingxi/01-Courtyard ...]')
