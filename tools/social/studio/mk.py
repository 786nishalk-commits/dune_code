from lib import *
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tx/')
def img(name,rough=.45,emit=.0,coat=0,alpha=True):
    m=bpy.data.materials.new('i'); m.use_nodes=True; t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(T+name+'.png'); i.interpolation='Cubic'
    t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    if alpha: t.links.new(i.outputs[1],b.inputs['Alpha'])
    if emit: t.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m
def quad(w,h,m,y=0,bend=None,n=1,z0=0):
    vs=[];fs=[];uv=[]
    for j in range(n+1):
        v=j/n; z=-h/2+h*v; yy=bend(v) if bend else 0
        for x in (-w/2,w/2): vs.append((x,y+yy,z+z0)); uv.append((0 if x<0 else 1,v))
    for j in range(n): fs.append((2*j,2*j+1,2*j+3,2*j+2))
    d=bpy.data.meshes.new('q'); d.from_pydata(vs,[],fs); L=d.uv_layers.new()
    for l in d.loops: L.data[l.index].uv=uv[l.vertex_index]
    return add(d,m)
def slab(loc,w,h,dep,r,m,rot=(0,0,0),face=None,bev=.018):
    p=[]
    for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): p+=[(cx+r*math.cos(math.radians(a0+t*5)),cz+r*math.sin(math.radians(a0+t*5))) for t in range(19)]
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=dep/2-bev; c.bevel_depth=bev; c.bevel_resolution=5; c.offset=-bev; s=c.splines.new('POLY'); s.points.add(len(p)-1)
    for q,co in zip(s.points,p): q.co=(*co,0,1)
    s.use_cyclic_u=True; R=bpy.data.objects.new('r',None); S.collection.objects.link(R); o=add(c,m,rot=(PI/2,0,0)); o.parent=R
    if face: f=quad(w,h,face,-dep/2-.003); f.parent=R
    R.location=loc; R.rotation_euler=rot; return R
def wall(col,dark,floor=False):
    m=M(col,.88); m.col(m.noise(.7,6,dist=.5),[(.25,dark),(.75,col)]).bump(m.noise(3.2,10,rough=.62),.22,.03).bump(m.noise(38,6),.10,.008); m.set('Specular IOR Level',.25)
    box((0,.25,3),(30,.5,30),m,0)
    if floor: box((0,-9,-.15),(30,18.5,.3),m,0)
def sunwin(tgt,energy=3.2,col='#fff3e2',az=-38,el=34,seed=0):
    """sun through a window: soft bars of shade on the wall"""
    a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    l=bpy.data.lights.new('s','SUN'); l.energy=energy; l.angle=math.radians(2.6); l.color=lin(col)[:3]; o=add(l); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    k=M('#000000',1); q=d.to_track_quat('Z','Y'); c=Vector(tgt)+d*9; R=bpy.data.objects.new('g',None); S.collection.objects.link(R); R.location=c; R.rotation_euler=q.to_euler()
    for x,w in ((3.35,.9),(-3.9,1.2)): b=box((x,0,0),(w,12,.05),k,0); b.parent=R; b.visible_camera=False
    b=box((0,4.6,0),(12,.8,.05),k,0); b.parent=R; b.visible_camera=False
def fin(samples=170):
    S.render.engine='CYCLES'; f=sys.argv[2]=='1'; go_=S.cycles; go(sys.argv[1],f,samples)
def std():
    import types
    bpy.types.Scene  # noqa
def render(samples=90,exp=0):
    c=S.cycles; S.render.engine='CYCLES'; f=sys.argv[2]=='1'; c.device='CPU'; c.samples=samples if f else 32; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.adaptive_threshold=.02
    S.render.resolution_x,S.render.resolution_y=WHX if "WHX" in globals() else (1080,1350); S.render.resolution_percentage=100 if f else 50
    S.view_settings.view_transform='Standard'; S.view_settings.exposure=exp; S.render.image_settings.file_format='PNG'; S.render.filepath=sys.argv[1]; bpy.ops.render.render(write_still=True)
WH=lambda: M('#FFFFFF',.42)
