# Katalogdaki egzersizlerin klipleri: moves2.py'deki poz fonksiyonlari + tekrar temposu + yuz + ekipman.
# CLIPS3[ad]=(sure, fps, fn(u)->(poz, ifade, goz, ekipman), sabit ekipman)
from rig2 import *
from moves2 import MV,BT,X1,UP
from clips import blink,bump
import props3 as Q
TAU=2*np.pi
BKP=np.array([0,.098,1.425])
def back_squat(s):
    hz=L(.915,.470,s);le=L(4,38,s);T=lambda y:Pose((0,y,hz),le,L(-2,1,s),0,L(0,-24,s),clav=(6,-6));y=-.055-T(0).cp(BKP)[1];p=T(y);b=p.cp(BKP)
    p.leg((.175,0,AZ),Rz(19),(.42,-1,0));p.arm(b+[.40,0,0],p.c((-.12,.25,1)),X1,p.c((.35,.45,-1)));return p,{'bar':(I3,b)}
def deadlift(s):
    a=min(s/.42,1);b=max((s-.42)/.58,0);b=ss(b)*.5+b*.5;le=L(L(63,58,a),0,b);kn=L(L(94,146,a),177,b);by=L(-.125,-.135,s);off=L(-.005,.115,b);d=np.sqrt(Lt**2+Ls**2-2*Lt*Ls*np.cos(np.radians(kn)))
    T=lambda y,z:Pose((0,y,z),le,L(4,0,b),0,L(-28,0,b),clav=(0,L(8,0,b)));y=by+off-T(0,0).sh()[1];dx=.125-HIP[0];p=T(y,AZ+np.sqrt(d*d-y*y-dx*dx));p.leg((.125,0,AZ),Rz(10),(.16,-1,0));sh=p.sh();gx=.255;zb=sh[2]-.55
    for _ in range(30):h=N(np.array([gx,by,zb])-sh);w=wrist_for((gx,by,zb),handR((h[0]*.5,h[1],h[2]),X1));zb-=((Lu+Lf)*.997-np.linalg.norm(w-sh))*.9
    p.arm((gx,by,zb),(h[0]*.5,h[1],h[2]),X1,(.5,1,0));return p,{'bar':(I3,np.array([0,by,zb]))}
def pushup(s):
    ball=np.array([.10,.80,.022]);RF=Rx(L(70,76,s));ank=ball-RF@(BALL-AN);zt=L(.532,.235,s);Lb=HIP[2]-AN[2];lo,hi=0,30
    def T(ph):r=np.radians(ph);return Pose((0,ank[1]-Lb*np.cos(r),ank[2]+Lb*np.sin(r)),90-ph,2,0,-20,clav=(0,L(-8,8,s)))
    for _ in range(25):
        m=(lo+hi)/2
        if T(m).sh()[2]>zt:hi=m
        else:lo=m
    p=T(m);p.leg(ank,RF,(0,-.3,-1),toe=-L(64,72,s));p.arm((.265,-.44,.035+FL),(-.12,-1,0),X1,(.75,1,.35),FLAT,(0,0,0),wrist=True);return p,{}
MV.update({
'back-squat':(back_squat,'','',((-3.0,-3.8,1.15),(0,0,.86),2.6),'','dn'),
'deadlift':(deadlift,'','',((-3.2,-3.0,1.3),(0,0,.8),2.6),'','up'),
'push-up':(pushup,'','',((-3.6,-2.0,1.05),(0,.05,.3),2.1),'mat','dn')})
# mod -> (sure, s(t), efor(t)). kontrollu inis, guclu kalkis, kisa beklemeler
def seg(*k):
    T=sum(d for d,_ in k)
    def f(t):
        o=k[-1][1]
        for d,v in k:
            if t<d:return o+(v-o)*ss(t/d)
            t-=d;o=v
        return o
    return T,f
def timing(m,mode):
    if mode=='dn':T,f=seg((.25,0),(1.55,1),(.15,1),(1.0,0),(.25,0));return T,f,lambda t:bump(t,1.85,2.65,.25)
    if mode=='up':T,f=seg((.2,0),(1.0,1),(.25,1),(1.55,0),(.2,0));return T,f,lambda t:bump(t,.30,1.25,.25)
    if mode=='alt':T,f=seg((.15,0),(1.35,1),(.1,1),(1.0,0),(.15,0),(1.35,-1),(.1,-1),(1.0,0));return T,f,lambda t:bump(t,1.6,2.4,.25)+bump(t,4.2,5.0,.25)
    if mode=='sym':return 2.8,lambda t:.5+.5*np.sin(TAU*t/2.8)*(1-.10*np.cos(2*TAU*t/2.8))/1.10,lambda t:.35
    if mode=='swing':return 1.6*2,lambda t:.5-.5*np.cos(TAU*t/1.6),lambda t:bump(t%1.6,.15,.7,.2)
    T,n={'plank':(4.,1),'mountain-climber':(1.0,4),'burpee':(4.6,1),'jumping-jack':(1.05,3),'treadmill-running':(.70,4),'jump-rope':(.58,5)}[m];return T*n,lambda t:(t/T)%1 if t<T*n-1e-6 else 0.,lambda t:.3
def build(m):
    fn,_,_,cam,stat,mode=MV[m];T,f,eff=timing(m,mode);z=0.;lift=0.
    if m=='treadmill-running':lift=.11;z=lift+FL-min(fn(s)[1]['_lo'] for s in np.linspace(0,1,40,False))
    hw=np.mean([abs(fn(s)[1]['rope'][0][0]) for s in np.linspace(0,1,12)]) if m=='jump-rope' else 0
    def g(u):
        t=u*T;p,pr=fn(f(t));pr=dict(pr);pr.pop('_lo',None);o=p.out();e=float(np.clip(eff(t),0,1));dy={}
        if z:o={b:(R,v+[0,0,z]) for b,(R,v) in o.items()}
        for k,v in pr.items():
            if k=='rope':
                a=np.degrees(v[2])-51.6;c=(v[0]+v[1])/2;dy['rope']=(Rx(a),c,None)
                for s_ in'LR':dy['hrope'+s_]=(*p.hand(s_),None)
            elif k in Q.LINE:R,c,l=Q.line(*v);dy[k]=(R,c,l)
            else:dy[k]=(*v,None)
        bl=blink(t,np.arange(1.1,T,2.7))
        return type('O',(),dict(out=lambda _:o,err=p.err))(),dict(smile=.34-.14*e,open=.16*e,blinkL=max(bl,.10*e),blinkR=max(bl,.10*e),brows=.05),(0,0),dy
    st=[q for n in stat.split() for q in Q.static(n)]
    if lift:st=[Q.tr(q,t=(0,0,lift)) for q in st]
    return T,24 if T>2 else 30,g,st
def dynmesh(m,k):
    if k=='rope':return Q.rope(np.mean([abs(MV[m][0](s)[1]['rope'][0][0]) for s in np.linspace(0,1,12)]))
    return Q.dyn('hrope' if k.startswith('hrope') else k)
NAMES=[m for m in MV if m!='squat']
