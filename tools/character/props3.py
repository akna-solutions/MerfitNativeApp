# Egzersiz ekipmanlari: bagimliliksiz mesh uretimi (Blender ekseni: x sag, -y on, z yukari). Parca: [P, N, T, renk, malzeme]
import numpy as np
from rig import N,Rx,Ry,Rz,rot
BT=.44;FL=-.016;I3=np.eye(3)
# renkler dogrusal (linear) uzayda
STEEL=((.50,.52,.56),'gloss');RUB=((.018,.019,.023),'solid');HUB=((.30,.31,.34),'gloss');BLUE=((.016,.125,.84),'solid');PAD=((.030,.033,.042),'solid');FRM=((.16,.17,.20),'gloss');DRK=((.035,.038,.048),'solid');MATB=((.020,.085,.42),'solid')
def lathe(prof,m,seg=28,sm=None):
    """profil [(r,x)...] x ekseni etrafinda doner; her parca kendi normaliyle (sert kenar)"""
    a=np.linspace(0,2*np.pi,seg+1);c,s=np.cos(a),np.sin(a);P=[];Nn=[];T=[];o=0
    for (r0,x0),(r1,x1) in zip(prof,prof[1:]):
        d=np.array([x1-x0,r1-r0]);n=np.array([-(r1-r0),(x1-x0)]);n=n/(np.linalg.norm(n)+1e-12)   # (nx,nr)
        for r,x in((r0,x0),(r1,x1)):P.append(np.c_[np.full(seg+1,x),r*c,r*s]);Nn.append(np.c_[np.full(seg+1,n[0]),n[1]*c,n[1]*s])
        i=np.arange(seg);T+=[np.c_[o+i,o+i+1,o+seg+1+i],np.c_[o+i+1,o+seg+2+i,o+seg+1+i]];o+=2*(seg+1)
    return orient([np.concatenate(P),np.concatenate(Nn),np.concatenate(T),m])
def orient(p):
    P,Nn,T,m=p;f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ok=np.linalg.norm(f,axis=1)>1e-12;T=T[ok];f=f[ok];b=(f*Nn[T].sum(1)).sum(1)<0;T=T.copy();T[b]=T[b][:,::-1];return [P,Nn,T,m]
def tr(p,R=I3,t=(0,0,0)):return [p[0]@np.asarray(R).T+np.asarray(t,float),p[1]@np.asarray(R).T,p[2],p[3]]
def cyl(r,l,m,x=0,bev=.0015,seg=28):
    b=min(bev,l*.45,r*.45);h=l/2;return tr(lathe([(0,-h),(r-b,-h),(r,-h+b),(r,h-b),(r-b,h),(0,h)],m,seg),t=(x,0,0))
def ring(R,r,m,x=0,seg=40,ms=6):
    a=np.linspace(0,2*np.pi,seg+1);b=np.linspace(0,2*np.pi,ms+1);A,B_=np.meshgrid(a,b,indexing='ij');n=np.stack([np.sin(B_),np.cos(B_)*np.cos(A),np.cos(B_)*np.sin(A)],2);c=np.stack([np.full_like(A,x),R*np.cos(A),R*np.sin(A)],2);P=(c+n*r).reshape(-1,3)
    i,j=np.meshgrid(np.arange(seg),np.arange(ms),indexing='ij');k=(i*(ms+1)+j).ravel();w=ms+1;return orient([P,n.reshape(-1,3),np.r_[np.c_[k,k+w,k+1],np.c_[k+1,k+w,k+w+1]],m])
def ball(r,m,c=(0,0,0),sg=28,rg=16):
    a=np.linspace(0,2*np.pi,sg+1);b=np.linspace(0,np.pi,rg+1);A,B_=np.meshgrid(a,b,indexing='ij');n=np.stack([np.sin(B_)*np.cos(A),np.sin(B_)*np.sin(A),np.cos(B_)],2).reshape(-1,3);i,j=np.meshgrid(np.arange(sg),np.arange(rg),indexing='ij');k=(i*(rg+1)+j).ravel();w=rg+1;return orient([n*r+np.array(c),n,np.r_[np.c_[k,k+w,k+1],np.c_[k+1,k+w,k+w+1]],m])
def box(c,sz,m=PAD,bev=.02,rx=0,k=2):
    """yuvarlatilmis kutu"""
    h=np.array(sz,float)/2;b=min(bev,h.min()*.9);u=np.concatenate([-np.cos(np.linspace(0,np.pi/2,k+1))[:],np.cos(np.linspace(np.pi/2,0,k+1))]);sgn=np.r_[-np.ones(k+1),np.ones(k+1)];n_=len(u);P=[];Nn=[];T=[];o=0
    tn=np.tan(np.linspace(-np.pi/4,0,k+1));w=np.r_[tn,-tn[::-1]]
    for ax in range(3):
        for s in(1,-1):
            a1,a2=(ax+1)%3,(ax+2)%3;A,B_=np.meshgrid(np.arange(n_),np.arange(n_),indexing='ij');q=np.zeros((n_,n_,3));q[...,ax]=s;q[...,a1]=w[A];q[...,a2]=w[B_];n=q/np.linalg.norm(q,axis=2,keepdims=True);co=np.zeros_like(q);co[...,ax]=s*(h[ax]-b);co[...,a1]=sgn[A]*(h[a1]-b);co[...,a2]=sgn[B_]*(h[a2]-b)
            P.append((co+n*b).reshape(-1,3));Nn.append(n.reshape(-1,3));i,j=np.meshgrid(np.arange(n_-1),np.arange(n_-1),indexing='ij');e=(i*n_+j).ravel()+o;T+=[np.c_[e,e+n_,e+1],np.c_[e+1,e+n_,e+n_+1]];o+=n_*n_
    return tr(orient([np.concatenate(P),np.concatenate(Nn),np.concatenate(T),m]),Rx(rx),c)
def align(d):
    """x eksenini d yonune ceviren donme"""
    d=N(d);u=np.array([0,0,1.]) if abs(d[2])<.95 else np.array([0,1.,0]);y=N(np.cross(u,d));return np.stack([d,y,np.cross(d,y)],1)
def rod(p,q,r=.02,m=FRM,seg=16):
    p,q=np.asarray(p,float),np.asarray(q,float);return tr(cyl(r,np.linalg.norm(q-p),m,0,.002,seg),align(q-p),(p+q)/2)
def barbell(half=.67,r=.223):
    o=[cyl(.014,2*half,STEEL,0)]
    for s in(1,-1):o+=[cyl(.025,.17,STEEL,s*(half+.07),seg=18),cyl(.036,.014,STEEL,s*(half-.01),.003,18),cyl(r,.044,RUB,s*(half+.03),.009,44),cyl(.05,.047,HUB,s*(half+.03),.003,24),ring(r*.76,.0045,BLUE,s*(half+.0525),44),ring(r*.76,.0045,BLUE,s*(half+.0075),44),cyl(.034,.022,RUB,s*(half+.068),.004,18)]
    return o
def dumbbell(k=1):
    o=[cyl(.0145,.16,STEEL,0,seg=16)]
    for s in(1,-1):o+=[cyl(.052*k,.062*k,RUB,s*(.070+.030*k),.010),cyl(.030*k,.064*k,HUB,s*(.071+.030*k),.003,20),ring(.0475*k,.0024,BLUE,s*(.071+.061*k),28)]
    return o
def legs4(y0,y1,z):
    o=[]
    for y in(y0,y1):o+=[box((0,y,FL+.02),(.46,.06,.04),DRK,.01),rod((0,y,FL+.03),(0,y,z),.028)]
    return o+[rod((0,y0,z-.02),(0,y1,z-.02),.028)]
def bench(y0=-.16,y1=1.02,w=.28):return [box((0,(y0+y1)/2,BT-.035),(w,y1-y0,.07))]+legs4(y0+.15,y1-.15,BT-.06)
def backpad(a,l=.80,y=.10,w=.28):
    r=np.radians(a);c=np.array([0,y+np.sin(r)*l/2,BT+np.cos(r)*l/2]);n=np.array([0,np.cos(r),-np.sin(r)]);return [box(c+n*.03,(w,.065,l),PAD,.02,-a),rod((0,.25,BT-.08),c+n*.06,.024)]
def seat(y=-.02,l=.36):return [box((0,y,BT-.035),(.34,l,.07))]+legs4(y-.10,.42,BT-.06)
def tower(x,y,h=2.15):
    o=[rod((x+d,y,FL),(x+d,y,h),.022,FRM) for d in(-.14,.14)]+[box((x,y,h),(.36,.10,.07),DRK,.015),box((x,y,FL+.03),(.42,.42,.06),DRK,.015)]
    return o+[box((x,y,.16+i*.062),(.23,.10,.056),RUB if i%9 else BLUE,.006,k=1) for i in range(9)]
def legsx(x,y=.56):return [rod((x,y,FL),(x,y,BT-.06),.026),box((x,y,FL+.02),(.06,.40,.04),DRK,.01)]
def static(nm):
    o=[]
    if nm in('bench','rack'):o+=bench()
    if nm=='bench_row':o+=bench(-.66,.70)
    if nm=='bench_ht':o+=[box((0,.56,BT-.035),(1.15,.30,.07))]+legsx(-.42)+legsx(.42)
    if nm=='bench_b':o+=[box((0,.68,BT-.035),(.95,.30,.07))]+legsx(-.34,.68)+legsx(.34,.68)
    if nm=='incline':o+=seat(-.03,.34)+backpad(38,.86,.11)
    if nm=='upright':o+=seat(-.05,.36)+backpad(8,.80,.13)
    if nm=='lowback':o+=seat(-.05,.36)+backpad(4,.36,.125)
    if nm=='towers':o+=tower(1.02,.20)+tower(-1.02,.20)
    if nm=='tower':o+=tower(0,-.74)
    if nm=='tower2':o+=tower(0,-1.27)
    if nm=='dipbars':
        for s in(1,-1):
            o.append(rod((s*.27,-.30,1.22),(s*.27,.34,1.22),.018,STEEL))
            for y in(-.27,.31):o+=[rod((s*.27,y,FL),(s*.27,y,1.22),.024),box((s*.27,y,FL+.02),(.30,.07,.04),DRK,.01)]
    if nm=='pbar':
        o.append(rod((-.72,0,2.28),(.72,0,2.28),.016,STEEL))
        for s in(1,-1):o+=[rod((s*.72,0,FL),(s*.72,0,2.34),.032),box((s*.72,0,FL+.025),(.10,.90,.05),DRK,.012)]
    if nm=='pulldown':o+=tower(0,-.92,2.28)+[rod((0,-.92,2.28),(0,-.27,2.28),.026),box((0,.02,.475),(.34,.34,.07)),rod((0,.02,FL),(0,.02,.45),.03),box((0,-.27,.70),(.46,.10,.10),PAD,.04),rod((0,-.90,.30),(0,.02,.30),.026),rod((0,-.27,.30),(0,-.27,.68),.022)]
    if nm=='rowm':
        o+=[box((0,.05,.29),(.34,.40,.07)),rod((0,.18,FL),(0,.18,.27),.03),rod((0,.15,.16),(0,-1.20,.16),.03)]+tower(0,-1.30,1.5)
        for s in(1,-1):o+=[box((s*.12,-.825,.345),(.15,.03,.28),DRK,.01,28),rod((s*.05,-.84,.16),(s*.12,-.84,.30),.016)]
    if nm=='chair':
        o+=[box((0,-.16,.47),(.42,.44,.08)),box((0,.155,.80),(.40,.08,.60),PAD,.03,-12),rod((0,.12,FL),(0,.12,.45),.03),rod((0,-.28,FL),(0,-.28,.45),.03),box((0,-.08,FL+.02),(.55,.62,.04),DRK,.01)]
        for s in(1,-1):o+=[rod((s*.27,-.14,.55),(s*.27,.10,.55),.016,STEEL),rod((s*.27,.10,.55),(s*.20,.10,.45),.016,STEEL)]
    if nm=='curlbench':o+=[box((0,-.16,BT-.035),(.40,1.14,.07))]+legs4(-.58,.28,BT-.06)+[rod((s*.25,-.62,BT-.18),(s*.25,-.62,BT-.02),.015,STEEL) for s in(1,-1)]
    if nm=='legpress':
        o+=[box((0,.33,.66),(.44,.09,.86),PAD,.03,-48),box((0,-.02,.33),(.44,.36,.08),PAD,.03,12)];d=N((0,-.72,.70))
        for s in(1,-1):o+=[rod((s*.33,-.16,.20),np.array([s*.33,-.16,.20])+d*1.25,.026),rod((s*.33,-.16,.20),(s*.33,.60,FL+.02),.024),rod((s*.33,-1.04,1.06),(s*.33,-1.04,FL),.026),rod((s*.33,.60,FL+.02),(s*.33,-1.04,FL+.02),.026),rod((s*.33,.10,.40),(s*.33,-.12,.40),.015,STEEL)]
    if nm=='step':o.append(box((0,-.235,.10/2+FL/2-.005),(.62,.27,.10),DRK,.015))
    if nm=='mat':o.append(box((0,.16,FL+.001),(.74,2.0,.010),MATB,.004))
    if nm=='treadmill':
        o+=[box((0,-.05,FL-.055),(.66,1.75,.10),DRK,.02),box((0,-.05,FL-.006),(.50,1.66,.008),RUB,.002)]
        for s in(1,-1):o+=[rod((s*.34,-.74,FL-.04),(s*.34,-.90,1.12),.026),rod((s*.34,-.90,1.02),(s*.34,-.42,.98),.020),box((s*.315,-.05,FL),(.05,1.66,.02),FRM,.006)]
        o+=[box((0,-.92,1.16),(.70,.06,.26),DRK,.02,-18),box((0,-.886,1.165),(.34,.02,.14),BLUE,.005,-18)]
    return o
LINE=dict(cab=(.0055,DRK),cabL=(.0055,DRK),cabR=(.0055,DRK),ropL=(.013,RUB),ropR=(.013,RUB),lev=(.022,FRM))
ROPE_R=.97
def dyn(nm):
    """hareketli ekipman; iki nokta arasi parcalar (LINE) x boyunca birim uzunluktadir"""
    if nm in LINE:r,m=LINE[nm];return [tr(cyl(r,1.,m,0,0.,12),t=(.5,0,0))]
    if nm=='bar':return barbell()
    if nm=='sbar':return barbell(.42,.13)
    if nm in('dbL','dbR'):return dumbbell()
    if nm=='db1':return dumbbell(1.25)
    if nm in('hdL','hdR'):return [cyl(.016,.13,RUB,0,.004)]
    if nm=='lat':return [cyl(.014,.80,STEEL),cyl(.02,.05,DRK)]+[rod((s*.40,0,0),(s*.52,0,-.07),.014,STEEL) for s in(1,-1)]
    if nm=='vh':return [rod((s*.055,0,-.06),(s*.055,0,.06),.014,RUB) for s in(1,-1)]+[rod((s*.055,0,z),(0,-.10,0),.008,STEEL) for s in(1,-1) for z in(-.06,.06)]
    if nm=='pbar':return [cyl(.014,.46,STEEL)]
    if nm=='sled':return [box((0,-.02,.01),(.66,.04,.50),DRK,.01,-44)]+[tr(cyl(.19,.05,RUB,0,.008,40),t=(s*.46,-.08,-.02)) for s in(1,-1)]+[tr(ring(.145,.0045,BLUE,0,40),t=(s*.4865,-.08,-.02)) for s in(1,-1)]+[tr(cyl(.02,.30,STEEL),t=(s*.44,-.08,-.02)) for s in(1,-1)]
    if nm=='pad':return [cyl(.05,.40,PAD,0,.02)]
    if nm=='plate':Z=Rz(90);return [tr(cyl(.13,.04,RUB,0,.008,40),Z),tr(ring(.10,.004,BLUE,-.021,40),Z),tr(cyl(.035,.044,HUB,0,.003,24),Z)]
    if nm=='kb':return [ball(.105,RUB,(0,0,-.17)),cyl(.016,.15,STEEL),tr(ring(.1055,.0045,BLUE,0,40),Ry(90),(0,0,-.17))]+[rod((s*.075,0,0),(s*.062,0,-.12),.016,STEEL) for s in(1,-1)]
    if nm=='hrope':return [cyl(.013,.13,RUB,0,.004)]
    raise KeyError(nm)
def rope(hw):
    """atlama ipi: eller arasinda sabit yay, x ekseni etrafinda doner. baslangicta one (-y) bakar"""
    n=41;t=np.linspace(0,1,n);rad=ROPE_R*np.sin(np.pi*t)**.62;p=np.c_[(-hw+2*hw*t)*(1+.25*np.sin(np.pi*t)),-rad,np.zeros(n)];T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);b=np.array([0,0,1.]);S=np.cross(T,b);k=6;a=np.linspace(0,2*np.pi,k+1);nn=S[:,None]*np.cos(a)[None,:,None]+b[None,None]*np.sin(a)[None,:,None];P=p[:,None]+nn*.007;i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing='ij');e=(i*(k+1)+j).ravel();w=k+1
    return [orient([P.reshape(-1,3),nn.reshape(-1,3),np.r_[np.c_[e,e+w,e+1],np.c_[e+1,e+w,e+w+1]],BLUE])]
def line(p,q):
    p,q=np.asarray(p,float),np.asarray(q,float);l=np.linalg.norm(q-p);return align(q-p),p,l
