from mk import *
wall('#E9D3B2','#DDC29B'); wd=M('#5a3519',.5); gr=wd.noise(2.2,9,(1,9,9),.6,.5); wd.col(gr,[(.25,'#3a2010'),(.5,'#63391c'),(.78,'#8a5730')]).bump(gr,.2,.012); rp=M('#c9a877',.9); rp.bump(rp.noise(60,4),.6,.01); br=M('#c8953a',.2,1)
W=2.55; H=1.53; cz=1.72
R=slab((0,-.36,cz),W,H,.12,.14,wd,rot=(math.radians(2),math.radians(-4.5),0),face=img('sign',.6),bev=.022)
nail=Vector((0.02,-.24,3.02)); a=math.radians(4.5)
def wp(x,z): return Vector((x*math.cos(a)-z*math.sin(a)*-1*-1, -.42, cz+x*math.sin(a)*1+z*math.cos(a)))
for sx in (-1,1):
    e=wp(sx*.95,.62); wire([tuple(nail+Vector((0,-.03,0))),tuple(nail.lerp(e,.5)+Vector((0,-.03,-.01))),tuple(e)],.021,rp); ball(tuple(e),.05,br,(1,.6,1))
bpy.ops.mesh.primitive_cylinder_add(radius=.035,depth=.4,location=(nail.x,-.16,nail.z),rotation=(PI/2,0,0)); put(bpy.context.object,br); ball((nail.x,-.37,nail.z),.07,br,(1,.5,1))
slab((.22,-1.25,.84),2.4,2.4*450/1360,.13,.19,WH(),rot=(math.radians(-3),math.radians(2.5),math.radians(-6)),face=img('order',.42,.05))
hdri('studio',.42,60,False,'#ffffff',1); sunwin((0,0,1.7),2.0)
cam((0,-10.4,1.75),(0,0,2.12),58,(0,-.4,1.8),6)
render()
