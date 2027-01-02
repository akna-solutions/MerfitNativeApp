# Left side solved with analytic IK, right side mirrored. Each bone -> world delta (R, t): p' = R p + t
import numpy as np
from body import build
V,F,J,W=build()
j=lambda b,e='head':J[f'{b}____{e}'].copy()
N=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def rot(ax,deg):
    a=np.radians(deg);x,y,z=N(ax);c,s=np.cos(a),np.sin(a);C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
Rx=lambda d:rot((1,0,0),d);Ry=lambda d:rot((0,1,0),d);Rz=lambda d:rot((0,0,1),d)
def frame(d,h):
    d=N(d);h=np.asarray(h,float);h=N(h-d*(h@d));return np.stack([d,h,np.cross(d,h)],1)
def logm(R):
    a=np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
    return (v/np.linalg.norm(v),a) if np.linalg.norm(v)>1e-7 else (np.array([1.,0,0]),0)
def slerp(A,B,t):
    ax,a=logm(A.T@B);return A@rot(ax,a*t)
at=lambda D,p:D[0]@p+D[1]
about=lambda R,rest,new:(R,new-R@rest)
# rest landmarks (left)
HIP,KN,AN=j('upperleg01.L'),j('lowerleg01.L'),j('foot.L')
SH,EL,WR=j('upperarm01.L'),j('lowerarm01.L'),j('wrist.L')
K3,K2,K5=j('finger3-1.L'),j('finger2-1.L'),j('finger5-1.L')
h0=N(K3-WR);k0=K5-K2;k0=N(k0-h0*(k0@h0));n0=np.cross(k0,h0)
u0,f0=N(EL-SH),N(WR-EL);eh0=N(np.cross(u0,f0))
Lu,Lf=np.linalg.norm(EL-SH),np.linalg.norm(WR-EL);Lt,Ls=np.linalg.norm(KN-HIP),np.linalg.norm(AN-KN)
BALL=j('toe3-1.L');HM=np.array([0,HIP[1],HIP[2]])
GRIP=WR+h0*.082+n0*.034       # bar centre in closed fist
SP=['spine05','spine04','spine03','spine02','spine01']
def ik(a,c,l1,l2,pole):
    d=c-a;L=min(np.linalg.norm(d),(l1+l2)*.9995);d=N(d);p=np.asarray(pole,float);p=N(p-d*(p@d))
    x=(l1*l1-l2*l2+L*L)/(2*L);y=np.sqrt(max(l1*l1-x*x,0));return a+d*x+p*y,a+d*L,N(np.cross(p,d))
def torso(pel,pitch,flex=0,headpitch=0,clav=(0,0)):
    """pel: world hip-midpoint, pitch deg fwd lean, flex: total spine flexion, headpitch: absolute"""
    D={};R=Rx(pitch);D['root']=about(R,HM,np.asarray(pel,float));p=D['root']
    for b in SP:
        R=R@Rx(flex/5);D[b]=about(R,j(b),at(p,j(b)));p=D[b]
    cur=pitch+flex;q=p
    for i,b in enumerate(['neck01','neck02','neck03','head']):
        R2=Rx(cur+(headpitch-cur)*(i+1)/4);D[b]=about(R2,j(b),at(q,j(b)));q=D[b]
    C=p[0]@Ry(-clav[0])@Rz(clav[1]);D['clavicle.L']=about(C,j('clavicle.L'),at(p,j('clavicle.L')))
    return D
def handR(h,k):
    h=N(h);k=N(np.asarray(k,float)-h*(np.asarray(k)@h));return np.stack([h,k,np.cross(k,h)],1)@np.stack([h0,k0,n0],1).T
def arm(D,wrist,pole,RH,curl,thumb=(0,0,0),shr=.35):
    C=D['clavicle.L'];s=at(C,SH);e,w,hg=ik(s,wrist,Lu,Lf,pole)
    Ru=frame(e-s,hg)@frame(u0,eh0).T;Rf=frame(w-e,hg)@frame(f0,eh0).T
    D['shoulder01.L']=about(slerp(C[0],Ru,shr),SH,s);D['upperarm.L']=about(Ru,SH,s)
    rel=Rf.T@RH;ax=np.array([rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]])
    tau=np.degrees(2*np.arctan2(ax@f0/ (2*np.sqrt(max(1+np.trace(rel),1e-6))),np.sqrt(max(1+np.trace(rel),1e-6))/2))
    D['lowerarm01.L']=about(Rf@rot(f0,tau*.25),EL,e);D['lowerarm02.L']=about(Rf@rot(f0,tau*.7),EL,e)
    H=about(RH,WR,w);D['wrist.L']=H
    hx=np.cross(h0,n0)
    for f in range(2,6):
        d=j(f'finger{f}-2.L')-j(f'finger{f}-1.L');A=rot(n0,np.degrees(np.arctan2(d@k0,d@h0))*.9*np.clip(curl[0]/70,0,1));R=RH;p=H
        for i in range(3):
            b=f'finger{f}-{i+1}.L';R=R@rot(hx,curl[i]);D[b]=about(R@A,j(b),at(p,j(b)));p=D[b]
    R=RH;p=H
    for i in range(3):
        b=f'finger1-{i+1}.L';R=R@rot(h0,thumb[0] if i==0 else 0)@rot(N(np.cross(j('finger1-2.L')-j('finger1-1.L'),n0)),thumb[i] if i else thumb[1]*.5);D[b]=about(R,j(b),at(p,j(b)));p=D[b]
    D['_e'],D['_w'],D['_s']=e,w,s
def leg(D,ankle,RF,pole,toe=0):
    h=at(D['root'],HIP);k,a,hg=ik(h,ankle,Lt,Ls,pole);t0,s0=N(KN-HIP),N(AN-KN)
    X=np.array([1.,0,0]);RT=frame(k-h,hg)@frame(t0,X).T;RS=frame(a-k,hg)@frame(s0,X).T
    D['thigh.L']=about(RT,HIP,h);D['shin.L']=about(RS,KN,k);FT=about(RF,AN,a);D['foot.L']=FT
    D['toe.L']=about(RF@Rx(toe),BALL,at(FT,BALL));D['_k'],D['_h'],D['_a']=k,h,a
def wrist_for(grip,RH):return np.asarray(grip,float)-RH@(GRIP-WR)
M=np.diag([-1.,1,1])
def full(D):
    o={k:v for k,v in D.items() if k[0]!='_'}
    for k,(R,t) in list(o.items()):
        if k.endswith('.L'):o[k[:-1]+'R']=(M@R@M,M@t)
    return o
def bonemap(b):
    s=b[-2:] if b[-2:] in('.L','.R') else '';c=b[:-2] if s else b
    if c in('root','pelvis'):return 'root'
    if c=='breast':return 'spine02'
    if c.startswith('spine') or c.startswith('neck'):return c
    if c=='clavicle' or c=='shoulder01' or c.startswith('lowerarm') or c=='wrist' or c.startswith('finger'):return c+s
    if c.startswith('upperarm'):return 'upperarm'+s
    if c.startswith('metacarpal'):return 'wrist'+s
    if c.startswith('upperleg'):return 'thigh'+s
    if c.startswith('lowerleg'):return 'shin'+s
    if c=='foot':return 'foot'+s
    if c.startswith('toe'):return 'toe'+s
    return 'head'
