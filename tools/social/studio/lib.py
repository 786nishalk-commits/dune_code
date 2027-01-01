import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Euler, noise
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; PI=math.pi
HD=os.path.join(os.path.dirname(bpy.__file__),'%d.%d'%bpy.app.version[:2],'datafiles/studiolights/world/')
if not os.path.isdir(HD): HD=os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles/studiolights/world/')
def lin(h):
    h=h.lstrip('#'); return tuple((lambda c: c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
class M:
    """node helper: principled material with optional procedural colour, roughness and bump"""
    def __init__(s,h,rough=.5,metal=0,**kw):
        s.m=bpy.data.materials.new('m'); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED')
        s.set('Base Color',lin(h)); s.set('Roughness',rough); s.set('Metallic',metal); s.tc=s.t.nodes.new('ShaderNodeTexCoord'); s.h=None
        for k,v in kw.items(): s.set(k.replace('_',' '),v)
    def set(s,k,v): s.b.inputs[k].default_value=v; return s
    def noise(s,scale,detail=8,stretch=(1,1,1),rough=.6,dist=0):
        mp=s.t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; s.t.links.new(s.tc.outputs['Object'],mp.inputs[0])
        n=s.t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist
        s.t.links.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def ramp(s,src,stops):
        r=s.t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for el,(p,c) in zip(e,stops): el.position=p; el.color=lin(c) if isinstance(c,str) else (c,c,c,1)
        s.t.links.new(src,r.inputs[0]); return r.outputs[0]
    def col(s,src,stops): s.t.links.new(s.ramp(src,stops),s.b.inputs['Base Color']); return s
    def rou(s,src,stops): s.t.links.new(s.ramp(src,stops),s.b.inputs['Roughness']); return s
    def met(s,src,stops): s.t.links.new(s.ramp(src,stops),s.b.inputs['Metallic']); return s
    def bump(s,src,strength,dist=.02):
        b=s.t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; s.t.links.new(src,b.inputs['Height'])
        if s.h: s.t.links.new(s.h.outputs[0],b.inputs['Normal'])
        s.h=b; s.t.links.new(b.outputs[0],s.b.inputs['Normal']); return s
def put(o,m,smooth=True):
    o.data.materials.clear(); o.data.materials.append(m.m if isinstance(m,M) else m)
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    return o
def add(data,m=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new('o',data); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: put(o,m)
    return o
def box(loc,size,m,bev=.01,rot=(0,0,0),seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.location=loc; o.rotation_euler=rot; put(o,m)
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=seg; w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def ball(loc,r,m,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=48,ring_count=24,location=loc); o=bpy.context.object; o.scale=scale; return put(o,m)
def wire(pts,r,m,cyc=False,kind='POLY',loc=(0,0,0),rot=(0,0,0),res=10):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True; s=c.splines.new(kind); s.points.add(len(pts)-1)
    for p,co in zip(s.points,pts): p.co=(*co,1)
    s.use_cyclic_u=cyc; s.use_smooth=True; return add(c,m,loc,rot)
def arc(cx,cy,r,a0,a1,n=24): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*i/n)),0) for i in range(n+1)]
def grid(nx,ny,x0,x1,y0,y1,f,m):
    vs=[(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny) for j in range(ny+1) for i in range(nx+1)]; vs=[(x,y,f(x,y)) for x,y in vs]
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    d=bpy.data.meshes.new('g'); d.from_pydata(vs,[],fs); return add(d,m)
def hdri(name,strength=1,rotz=0,show=True,bg='#000000',bgs=1):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; b=next(n for n in t.nodes if n.type=='BACKGROUND'); out=next(n for n in t.nodes if n.type=='OUTPUT_WORLD')
    tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(rotz)); e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(HD+name+'.exr')
    t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=strength
    if not show:
        b2=t.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=lin(bg); b2.inputs[1].default_value=bgs; lp=t.nodes.new('ShaderNodeLightPath'); mx=t.nodes.new('ShaderNodeMixShader')
        t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(b.outputs[0],mx.inputs[1]); t.links.new(b2.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0])
def light(loc,tgt,size,power,col='#ffffff',sy=None):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; l.color=lin(col)[:3]
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=add(l,None,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
def cam(loc,tgt,lens,focus,f):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=30; c.dof.use_dof=True; c.dof.focus_distance=(Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop=f
    o=add(c,None,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
def go(out,final,samples=200,look='AgX - Medium High Contrast',exp=0):
    S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=samples if final else 32; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.adaptive_threshold=.02; c.max_bounces=14; c.transmission_bounces=14
    S.render.resolution_x=1080; S.render.resolution_y=1350; S.render.resolution_percentage=100 if final else 50
    S.view_settings.view_transform='AgX'; S.view_settings.look=look; S.view_settings.exposure=exp; S.render.image_settings.file_format='PNG'; S.render.filepath=out; bpy.ops.render.render(write_still=True)
