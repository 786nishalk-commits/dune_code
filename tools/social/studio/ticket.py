from mk import *
wall('#22345A','#1A294A',True); b1=M('#15181e',.42); b1.bump(b1.noise(220,2),.10,.002); gl=M('#0a0c10',.16); led=M('#22d39a',.3); led.set('Emission Color',lin('#22e0a2')).set('Emission Strength',4)
y=-1.15
box((0,y,.44),(2.15,1.55,.88),b1,.11); box((0,y-.02,.905),(1.9,1.2,.06),gl,.03); box((0,y-.12,.945),(1.50,.11,.03),M('#000000',.8),.006); box((0,y-.16,.955),(1.50,.02,.035),M('#9aa2ad',.25,1),.004)
box((0,y-.776,.60),(1.95,.01,.008),gl,0); ball((.82,y-.765,.70),.028,led,(1,.4,1)); box((-.78,y-.772,.70),(.26,.02,.07),M('#2a2f38',.35),.02)
pw=1.34; ph=pw*1.19
q=quad(pw,ph,img('tick',.75,.04,0,False),0,lambda v:.05*math.sin(v*2.2)-.30*max(0,v-.45)**2,60); q.location=(0,y-.12,.93+ph/2-.02); q.modifiers.new('s','SOLIDIFY').thickness=.006
for p in q.data.polygons: p.use_smooth=True
slab((.36,-2.5,.70),2.0,2.0*300/1300,.13,.2305,M('#0FA37B',.38),rot=(math.radians(-4),math.radians(-3),math.radians(-6)),face=img('sent',.38,.25))
hdri('studio',.45,60,False,'#ffffff',1); sunwin((0,0,1.6),2.3)
cam((0,-10.2,2.5),(0,0,1.60),61,(0,-1.4,1.9),5)
render()
