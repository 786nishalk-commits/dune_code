from mk import *
wall('#2FC9BB','#25B5A8'); W=.475; g=.512; wh=M('#FBFCFD',.42); we=M('#D5E3EA',.42); dk=M('#0D1422',.34); yl=M('#FFD25E',.4)
for n in range(1,29):
    i=(n-1)%7; k=(n-1)//7; x=(i-3)*g; z=2.66-k*g
    if n==11: slab((x+.01,-.62,z+.02),W*1.28,W*1.28,.16,.15,yl,rot=(math.radians(-6),math.radians(5),math.radians(-7)),face=img('d11',.4,.1)); continue
    slab((x,-.10,z),W,W,.13,.115,we if i>4 else wh,face=img(f'd{n}',.42))
slab((.38,-1.15,.98),2.15,2.15*520/1240,.13,.17,dk,rot=(math.radians(-3),math.radians(-3),math.radians(6)),face=img('appt',.4,.3))
hdri('studio',.42,60,False,'#ffffff',1); sunwin((0,0,1.7),1.95)
cam((.0,-10.4,1.75),(0,0,2.12),58,(0,-.3,2),6)
render()
