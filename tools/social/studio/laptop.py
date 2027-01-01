from mk import *
wall('#A9BED0','#98AEC2',True); al=M('#3a4250',.34,.85); al.bump(al.noise(160,2),.05,.002); bk=M('#07090d',.25); key=M('#12161e',.5)
w,d=3.15,2.1; yb=-1.0  # hinge line y
slab((0,yb-d/2,.06),w,d,.11,.14,al,rot=(-PI/2,0,0))
for r in range(5):
    n=13
    for i in range(n): box((-w/2+.32+(i+.5)*(w-.64)/n,yb-.33-r*.2,.122),((w-.64)/n-.025,.172,.02),key,.012)
slab((0,yb-1.70,.118),1.05,.58,.012,.05,M('#323947',.28,.8),rot=(-PI/2,0,0),bev=.004)
t=math.radians(-13); L=2.06; R=slab((0,yb+.03-math.sin(t)*L/2*1,.10+math.cos(t)*L/2),w,L,.07,.14,al,rot=(t,0,0))
def on(o): o.parent=R; return o
on(slab((0,-.037,0),w-.05,L-.05,.012,.12,bk,bev=.004)); on(quad(w-.2,(w-.2)*.625*1.0,img('lap',.5,.27,.3,False),-.046))
c=slab((.36,-2.35,.90),2.05,2.05*470/1240,.11,.15,M('#0D1422',.36),rot=(math.radians(-4),math.radians(3),math.radians(-5)),face=img('late',.4,.35))
hdri('studio',.42,60,False,'#ffffff',1); sunwin((0,0,1.6),1.9)
cam((0,-10.2,2.55),(0,0,1.62),62,(0,-1.6,1.2),5)
render()
