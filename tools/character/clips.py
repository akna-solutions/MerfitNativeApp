# uygulama klipleri. fn(u in 0..1) -> (poz, yuz ifadeleri, goz (yaw,pitch))
# Govde hareketi gercek insan kaydindan (Microsoft Rocketbox, MIT) gelir; basparmak ve squat kollari elle yazilir.
from rig2 import *
import mocap as MC
TAU=2*np.pi
bump=lambda u,a,b,w:ss(np.clip((u-a)/w,0,1))*(1-ss(np.clip((u-b)/w,0,1)))
def blink(t,ts,w=.10):
    """hizli kapanir, yavas acilir"""
    o=0
    for c in ts:
        d=t-c;o=max(o,1-abs(d)/(w*.45) if d<0 else 1-d/w)
    return max(0,o)
def spring(t,f=2.2,z=.42):
    """0->1 hafif asarak oturan yay"""
    if t<=0:return 0.
    w=TAU*f;wd=w*np.sqrt(1-z*z);return 1-np.exp(-z*w*t)*(np.cos(wd*t)+z*w/wd*np.sin(wd*t))
def blend(A,B,k,arms='LR'):
    """iki poz arasinda yerel donme karisimi; k=0 A, k=1 B (kokler A/B arasi)"""
    return Mix(A,B,k)
class Mix:
    def __init__(s,A,B,k):s.A,s.B,s.k=A.out(),B.out(),k;s.err=list(A.err)+list(B.err)
    def out(s):return s.A if s.k<=0 else s.B if s.k>=1 else mixout(s.A,s.B,s.k)
def parent(b):
    sd=b[-2:] if b[-2:] in('.L','.R') else '';c=b[:-2] if sd else b;ch=['root']+SP+['neck01','neck02','neck03','head']
    if c=='root':return None
    if b in ch:return ch[ch.index(b)-1]
    if c.startswith('finger'):return 'wrist'+sd if c[-1]=='1' else c[:-1]+str(int(c[-1])-1)+sd
    return {'clavicle':'spine01','shoulder01':'clavicle'+sd,'upperarm':'clavicle'+sd,'lowerarm01':'upperarm'+sd,'lowerarm02':'upperarm'+sd,'wrist':'lowerarm02'+sd,'thigh':'root','shin':'thigh'+sd,'foot':'shin'+sd,'toe':'foot'+sd}[c]
REST={}
def resth(b):
    if b not in REST:
        sd=b[-1] if b[-2:] in('.L','.R') else '';c=b[:-2] if sd else b;m={'upperarm':SH,'shoulder01':SH,'lowerarm01':EL,'lowerarm02':EL,'wrist':WR,'thigh':HIP,'shin':KN,'foot':AN,'toe':BALL}
        REST[b]=HM if b=='root' else (m[c]*([1,1,1] if sd=='L' else [-1,1,1]) if c in m else j(b))
    return REST[b]
def mixout(A,B,k,only=None):
    """only: karisimin uygulanacagi kemik secici (govde A'da kalir)"""
    o={}
    for b in sorted(A,key=lambda b:depth(b)):
        p=parent(b);q=k if only is None or only(b) else 0.
        if p is None:o[b]=about(slerp(A[b][0],B[b][0],q),resth(b),at(A[b],resth(b))*(1-q)+at(B[b],resth(b))*q);continue
        la,lb=A[p][0].T@A[b][0],B[p][0].T@B[b][0];o[b]=about(o[p][0]@slerp(la,lb,q),resth(b),at(o[p],resth(b)))
    return o
def depth(b):
    n=0
    while b:=parent(b):n+=1
    return n
class Fixed:
    def __init__(s,o,err=()):s.o,s.err=o,list(err)
    def out(s):return s.o
K_ARM=dict(out=5,stance=.012)
S_IDLE=MC.Src('m_idle_neutral_03',171,480+12,12);S_LOOK=MC.Src('m_idle_look_around_01');S_NOD=MC.Src('m_gestic_listen_accept_01');S_CLAP=MC.Src('m_claphands_01');S_CHEER=MC.Src('m_cheer_03');S_WAVE=MC.Src('m_wave_01')
capt=lambda S,t,**k:MC.Cap(S.frame(t),S.nm,**{**K_ARM,**k})
REL=None
def soften(P,k=.55):
    """kayittaki pence gibi duran parmaklari gevsek ele yaklastir"""
    global REL
    if REL is None:
        R=Pose((0,-.006,.922))
        for sd in'LR':R.leg(np.array([.12,0,AZ]),Rz(13),(.25,-1,0),sd=sd)
        R.armfk((.31,.045,-1),(.07,-.22,-1),(-.45,1,0),RELAX,(10,14,10));REL=R.out()
    return Fixed(mixout(P.out(),REL,k,only=lambda b:b.startswith('finger')),P.err)
FS=None
def fist(P,k):
    global FS
    if FS is None:
        R=Pose((0,-.006,.922))
        for sd in'LR':R.leg(np.array([.12,0,AZ]),Rz(13),(.25,-1,0),sd=sd)
        R.armfk((.31,.045,-1),(.07,-.22,-1),(-.45,1,0),(74,90,52),(0,110,60));FS=R.out()
    return Fixed(mixout(P.out(),FS,k,only=lambda b:b.startswith('finger')),P.err)
def idle(u):
    T_=S_IDLE.dur();t=u*T_;P=soften(capt(S_IDLE,t));a=np.sin(TAU*u)
    gz=2.5*bump(u,.30,.46,.03)-3*bump(u,.66,.80,.03)
    return P,dict(smile=.52+.12*np.sin(TAU*u+.6),blinkL=blink(t,(1.4,3.1,3.45,6.2,8.7)),blinkR=blink(t,(1.4,3.1,3.45,6.2,8.7)),brows=.08+.25*bump(u,.32,.40,.05)),(gz,.6*a)
TU=(-26,-34,-20)
def thumbs(u):
    """kayittaki bas onayi + sag kolun hizli, hafif asan basparmak hareketi ve goz kirpma"""
    D_=3.4;t=u*D_;B=capt(S_NOD,min(t*.95,S_NOD.dur()));up=spring(t-.28,1.75,.50);dn=ss(np.clip((t-2.45)/.60,0,1));k=up*(1-dn);kb=ss(np.clip((t-.10)/.45,0,1))*(1-ss(np.clip((t-2.5)/.7,0,1)))
    wd=-.10*bump(t,.0,.20,.18)                       # geri hazirlik
    P=Pose((.018*kb,-.006-.012*kb,.920-.006*kb),pitch=1.5*kb,flex=-1.5-2.5*kb,twist=13*kb-5*bump(t,.02,.22,.16),head=3-2*kb,yaw=3*kb,roll=2.4*kb,clav=(1,0),clavR=(1+6*k,9*k))
    for sd in'LR':P.leg(np.array([.125,0,AZ]),Rz(13),(.22,-1,0),sd=sd)
    L1=.04*np.sin(TAU*2.1*t)*np.exp(-1.2*max(0,t-.9))*(t>.9)
    U=key(k,[(0,(.31,.045-wd,-1)),(1,(.50,-.62,-.52))]) if k<=1 else np.array([.50,-.62,-.52+.25*(k-1)]);Fv=(1-k)*np.array([.07,-.22,-1.])+k*np.array([-.42,-.86,.36+L1]);kn=(1-min(k,1))*np.array([-.45,1,0.])+min(k,1)*np.array([-.12,-.28,-1.])
    c=lambda a,b,q:tuple(L(np.array(a,float),np.array(b,float),np.clip(q,0,1)));kf=spring(t-.30,1.5,.7)*(1-dn)
    P.armfk(U,Fv,kn,c(RELAX,(76,92,50),kf),c((12,18,14),TU,kf),sd='R');P.armfk((.33+.08*kb,.06,-1),(.05,-.30-.12*kb,-1),(-.45,1,0),RELAX,(12,18,14),sd='L')
    o=P.out();m=B.out()
    # bas ve omurga: kaydin canli onay hareketi, kol ise yazilan hareket
    o=mixout(o,m,.55,only=lambda b:b.startswith(('neck','head')));w=bump(t,1.25,1.62,.10);bl=blink(t,(.18,2.75))
    return Fixed(o,P.err),dict(smile=.55+.45*kb,open=.12*kb,blinkR=max(w,bl),blinkL=max(.18*w,bl),brows=.08+.55*kb),(-3*kb,0)
def squat(u):
    """inis 1.5 sn kontrollu, altta kisa bekleme, guclu kalkis; govde, kafa ve kollar hafif gecikmeli"""
    D_=3.4;f=lambda u:ss(np.clip((u-.03)/.43,0,1))**1.05 if u<.53 else 1-(lambda q:1-(1-q)**2.2*(1+1.2*q))(np.clip((u-.53)/.33,0,1))
    s=float(np.clip(f(u),0,1));sl=float(np.clip(f(max(0,u-.025)),0,1));st=.160;br=np.sin(TAU*u)
    hz=L(.915,.492,s)+.004*bump(u,.86,.90,.04);lean=L(1.5,33,s)+2.5*bump(u,.54,.64,.06);P=Pose(np.array([0,L(-.006,.178,s),hz]),pitch=lean,flex=L(-1.5,-5,s)+1.2*br*(1-s),head=L(2,-24,sl),clav=(L(1.5,2,s)+.8*br,L(0,11,sl)))
    for sd in'LR':P.leg((st,0,AZ),Rz(19),(L(.42,.62,s),-1,0),sd=sd)
    k=ss(np.clip(sl/.62,0,1));up=key(k,[(0,(.36,.05,-1)),(1,(.36,-.90,-.46))]);fa=key(k,[(0,(.06,-.30,-1)),(1,(-.73,-.56,.30))]);kn=key(k,[(0,(-.45,1,0)),(1,(.05,-.15,-1.))])
    P.armfk(up,fa,kn,tuple(L(np.array(RELAX,float),np.array((70,84,46.)),k)),tuple(L(np.array((12,18,14.)),np.array((30,40,36.)),k)))
    ef=bump(u,.52,.74,.08);return P,dict(smile=.34+.16*(1-s)-.16*ef,brows=.05-.0*ef,open=.22*ef,blinkL=blink(u*D_,(.25,3.0)),blinkR=blink(u*D_,(.25,3.0))),(0,-5*sl)
def clap(u):
    T_=S_CLAP.dur();t=u*T_;k=bump(u,.10,.80,.12);P=soften(capt(S_CLAP,t),.35);return P,dict(smile=.55+.45*k,open=.30*k,blinkL=blink(t,(.5,3.0,6.2)),blinkR=blink(t,(.5,3.0,6.2)),brows=.10+.45*k),(0,0)
def cheer(u):
    T_=S_CHEER.dur();t=u*T_;k=bump(u,.04,.88,.10);P=fist(soften(capt(S_CHEER,t),.4*(1-k)),k);return P,dict(smile=.6+.4*k,open=.45*k,blinkL=blink(t,(.4,3.4)),blinkR=blink(t,(.4,3.4)),brows=.15+.6*k),(0,0)
def wave(u):
    T_=S_WAVE.dur();t=u*T_;k=bump(u,.08,.75,.15);return soften(capt(S_WAVE,t),.3),dict(smile=.6+.35*k,open=.12*k,blinkL=blink(t,(.2,2.3)),blinkR=blink(t,(.2,2.3)),brows=.1+.45*k),(0,0)
CLIPS=dict(idle=(S_IDLE.dur(),20,idle),thumbsUp=(3.4,24,thumbs),squat=(3.4,24,squat),clap=(S_CLAP.dur(),24,clap),cheer=(S_CHEER.dur(),24,cheer),wave=(S_WAVE.dur(),24,wave))
