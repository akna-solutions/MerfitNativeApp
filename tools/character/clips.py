# uygulama klipleri. fn(u in 0..1) -> (Pose, yuz ifadeleri, goz (yaw,pitch))
from rig2 import *
TAU=2*np.pi
bump=lambda u,a,b,w:ss(np.clip((u-a)/w,0,1))*(1-ss(np.clip((u-b)/w,0,1)))
def blink(u,ts,w=.016):return max(max(0,1-abs(u-t)/w) for t in ts)
def relaxed(P,sd,sw=0,out=0):
    return P.armfk((.20+out,.045+sw*.4,-1),(.07+out*.6,-.22+sw,-1),(-.45,1,0),RELAX,(12,18,14),sd=sd)
def stand(u,br=1,shift=1):
    a=np.sin(TAU*u);b=np.sin(TAU*u*2)*br;x=.010*a*shift
    P=Pose((x,-.006,.922+.0015*b),pitch=.5,flex=-1.5-1.0*b,twist=1.6*a*shift,head=3+1.0*b,yaw=-1.0*a*shift,roll=.9*a*shift,clav=(1.6*b+1,0))
    for sd,s in(('L',1),('R',-1)):P.leg((.118-s*0,0,AZ),Rz(13),(.22,-1,0),sd=sd) if False else None
    feet(P);return P,a,b
def feet(P,w=.115,ang=13,ank=None):
    for sd in'LR':P.leg(np.array([w,0,AZ]) if ank is None else ank,Rz(ang),(.25,-1,0),sd=sd)
def idle(u):
    P,a,b=stand(u);relaxed(P,'LR',sw=.02*b)
    bl=blink(u,(.22,.71));return P,dict(smile=.38+.08*a,blinkL=bl,blinkR=bl,brows=.1+.1*max(0,a)),(3*bump(u,.34,.55,.03),0)
def thumbs(u):
    """sag el one uzanir, basparmak yukari, goz kirpma"""
    k=bump(u,.05,.80,.17);p=np.sin(np.clip((u-.26)/.5,0,1)*TAU*2)*bump(u,.28,.70,.08)
    P=Pose((.014*k,-.006,.922),pitch=.5-1*k,flex=-1.5-2*k,twist=9*k,head=3-3*k,yaw=3*k,roll=2.2*k,clav=(1,0),clavR=(1+5*k,8*k));feet(P);relaxed(P,'L',out=.10*k)
    h=key(k,[(0,(.07,-.22,-1)),(1,(-.55,-.80,.34+.05*p))]);up=key(k,[(0,(.20,.045,-1)),(1,(.45,-.42,-.80))]);kn=key(k,[(0,(-.45,1,0)),(1,(-.15,-.25,-1))])
    c=lambda a,b:tuple(L(np.array(a,float),np.array(b,float),k))
    P.armfk(up,h,kn,c(RELAX,(76,92,46)),c((12,18,14),TU),sd='R')
    w=bump(u,.36,.56,.05);bl=blink(u,(.90,));return P,dict(smile=.38+.62*k,open=.10*k,blinkR=max(w,bl),blinkL=bl,brows=.1+.65*k),(0,0)
TU=(-28,-34,-22)
def squat(u):
    s=ss(np.clip(u/.46,0,1)) if u<.5 else 1-ss(np.clip((u-.52)/.44,0,1));st=.155
    hz=L(.908,.500,s);lean=L(2,36,s);P0=np.array([0,L(-.006,.175,s),hz])
    P=Pose(P0,pitch=lean,flex=L(-1,-3,s),head=L(2,-25,s),clav=(L(1,2,s),L(0,10,s)))
    for sd in'LR':P.leg((st,0,AZ),Rz(20),(.55,-1,0),sd=sd)
    k=ss(np.clip(s/.55,0,1));up=key(k,[(0,(.22,.03,-1)),(1,(.34,-.85,-.62))]);fa=key(k,[(0,(.07,-.22,-1)),(1,(-.58,-.64,.46))]);kn=key(k,[(0,(-.45,1,0)),(1,(.1,-.3,-1.))])
    P.armfk(up,fa,kn,tuple(L(np.array(RELAX,float),np.array((78,92,46.)),k)),tuple(L(np.array((12,18,14.)),np.array((38,50,45.)),k)))
    ef=bump(u,.5,.84,.08);return P,dict(smile=.22+.10*(1-s),brows=.1,open=.16*ef,blinkL=blink(u,(.97,)),blinkR=blink(u,(.97,))),(0,-4*s)
CLIPS=dict(idle=(5.0,20,idle),thumbsUp=(3.0,24,thumbs),squat=(3.0,24,squat))
