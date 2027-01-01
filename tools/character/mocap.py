# Rocketbox (MIT, Microsoft) hareket kaydi -> MBFit iskeleti. Kaynak ve hedef: x sol, -y on, z yukari.
import os,numpy as np
from rig2 import *
DIR=os.path.join(os.environ.get('MOCAP','mocap'),'')
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def fr(d,h):
    """(...,3) -> cerceveler (...,3,3), sutunlar d,h,dxh"""
    d=nrm(d);h=nrm(h-d*(h*d).sum(-1,keepdims=True));return np.stack([d,h,np.cross(d,h)],-1)
def qm(R):
    """matris -> dortlu (xyzw)"""
    return rq_(R)
def rq_(R):
    K=np.array([[R[0,0]-R[1,1]-R[2,2],0,0,0],[R[0,1]+R[1,0],R[1,1]-R[0,0]-R[2,2],0,0],[R[0,2]+R[2,0],R[1,2]+R[2,1],R[2,2]-R[0,0]-R[1,1],0],[R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],R.trace()]])
    w,v=np.linalg.eigh(K);return v[:,-1]
def nl(Rs,ws):
    """agirlikli donme ortalamasi"""
    M_=sum(w*R for w,R in zip(ws,Rs));U,_,Vt=np.linalg.svd(M_);return U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt
pw=lambda R,t:(lambda a:rot(a[0],a[1]*t) if abs(a[1])>1e-4 else np.eye(3))(logm(R))
MX=np.diag([-1.,1,1])
class Src:
    """bir kaydin kare basina anatomik verisi; dongu icin bas-son karistirmali ornekleme"""
    _ref=None
    def __init__(s,name,a=0,b=None,loop=0,fps=30):
        d=np.load(DIR+name+'.npz');s.nm=[str(x)[6:] for x in d['names']];m=d['M'][a:b].copy();m[...,:3,:3]/=np.linalg.norm(m[...,:3,:3],axis=-2,keepdims=True);s.m=m;s.loop=loop;s.n=len(m)-loop;s.fps=fps
        if Src._ref is None:
            r=np.load(DIR+'m_idle_breathe_01.npz')['M'][0].copy();r[...,:3,:3]/=np.linalg.norm(r[...,:3,:3],axis=-2,keepdims=True);Src._ref=r
    def dur(s):return s.n/s.fps if s.loop else (s.n-1)/s.fps
    def frame(s,t):
        x=t*s.fps
        if s.loop:x%=s.n
        x=min(max(x,0),len(s.m)-1.001);i=int(x);A=s.mix(s.m[i],s.m[i+1],x-i)
        if s.loop and x<s.loop:                       # bastaki loop karesi, kaydin sonundan devralir
            y=x+s.n;j_=min(int(y),len(s.m)-2);B=s.mix(s.m[j_],s.m[j_+1],y-j_);A=s.mix(B,A,ss(x/s.loop))
        return A
    @staticmethod
    def mix(A,B,t):
        o=A+(B-A)*t;U,_,Vt=np.linalg.svd(o[:,:3,:3]);o[:,:3,:3]=U@Vt;return o
def tgt():
    """hedef dinlenme cerceveleri (sol)"""
    return dict(ua=frame(u0,eh0),fa=frame(f0,eh0),h=frame(h0,k0))
TF=tgt();HX=np.cross(h0,n0)
class Cap:
    """Pose ile ayni arayuz: out()"""
    def __init__(s,F,nm,out=6,lean=0,spread=1.,armk=None,stance=.035,sp=1.,headk=1.):
        r=Src._ref;I={n:i for i,n in enumerate(nm)};g=lambda n,M_=F:M_[I[n]];s.err=[];s.I=I
        d=lambda n:F[I[n],:3,:3]@r[I[n],:3,:3].T
        al=lambda n:F[I[n],:3,3]
        an0=(r[I['L Foot'],2,3]+r[I['R Foot'],2,3])/2;lg=np.linalg.norm(r[I['L Thigh'],:3,3]-r[I['L Calf'],:3,3])+np.linalg.norm(r[I['L Calf'],:3,3]-r[I['L Foot'],:3,3]);k=(Lt+Ls)/lg;s.k=k
        hp=(al('L Thigh')+al('R Thigh'))/2;P0=np.array([hp[0]*k,hp[1]*k,AZ+(hp[2]-an0)*k-.006])
        D={};Rp=d('Pelvis')@Rx(lean);D['root']=about(Rp,HM,P0);p=D['root']
        seq=[pw(Rp@d(a).T,0) for a in['Spine']];S1,S2,S3=d('Spine')@Rx(lean),d('Spine1')@Rx(lean),d('Spine2')@Rx(lean)
        for b,(A,B,t) in zip(SP,((Rp,S1,.6),(S1,S2,.3),(S1,S2,.9),(S2,S3,.5),(S2,S3,1))):
            R=slerp(A,B,t);D[b]=about(R,j(b),at(p,j(b)));p=D[b]
        q=p;Nk=slerp(S3,d('Neck'),sp);Hd=slerp(S3,d('Head'),headk)
        for i,b in enumerate(['neck01','neck02','neck03','head']):
            R=slerp(S3,Nk,(i+1)/2) if i<2 else slerp(Nk,Hd,(i-1)/2);D[b]=about(R,j(b),at(q,j(b)));q=D[b]
        s.T=D;s.chest=D['spine01'];s.S={}
        for sd in'LR':
            X=dict(D) if sd=='L' else {a:mir(v) for a,v in D.items()};m=(lambda v:v) if sd=='L' else mv
            R_=(lambda n:F[I[f'{sd} {n}'],:3,:3]) ;pos=lambda n:m(F[I[f'{sd} {n}'],:3,3]);ax=lambda n,c:m(R_(n)[:,c])
            p=X['spine01'];dc=d(f'{sd} Clavicle');dc=dc if sd=='L' else MX@dc@MX;S3m=S3 if sd=='L' else MX@S3@MX
            C=slerp(p[0],dc@S3m.T@p[0] if 0 else dc,.75);X['clavicle.L']=about(C,j('clavicle.L'),at(p,j('clavicle.L')))
            # kol: yon + dirsek mentesesi
            O=p[0]@Ry(-out)@p[0].T;u=O@nrm(pos('Forearm')-pos('UpperArm'));f=O@nrm(pos('Hand')-pos('Forearm'));hg=O@(-ax('UpperArm',2) if sd=='L' else ax('UpperArm',2))
            h=O@nrm(pos('Finger2')-pos('Hand'));kk=O@nrm(pos('Finger4')-pos('Finger1'))
            s.S[sd]=X;s.limb(X,u,f,hg,h,kk)
            n_=np.cross(nrm(kk-h*(kk@h)),h)
            # parmaklar: her bogum kendi yonu + avuc normali
            sgn=None;q=X['wrist.L']
            for fi in range(2,6):
                q=X['wrist.L']
                for i in range(3):
                    b=f'finger{fi}-{i+1}.L';sn='Finger'+str(fi-1)+('' if i==0 else str(i));dr=O@ax(sn,0);ny=O@ax(sn,1)
                    if i==0:sg=1 if (ny@n_)>0 else -1
                    dt=N((j(f'finger{fi}-{i+2}.L') if i<2 else 2*j(b)-j(f'finger{fi}-2.L'))-j(b));R=fr(dr,ny*sg)@frame(dt,n0).T;X[b]=about(R,j(b),at(q,j(b)));q=X[b]
            # basparmak: ele gore bagil donme
            fh=lambda M_:(lambda a,c:fr(a,c))(m(M_[I[f'{sd} Finger2'],:3,3]-M_[I[f'{sd} Hand'],:3,3]),m(M_[I[f'{sd} Finger4'],:3,3]-M_[I[f'{sd} Finger1'],:3,3]))
            HF,HR=fh(F),fh(r);W=X['wrist.L'];q=W
            for i in range(3):
                sn=f'{sd} Finger0'+('' if i==0 else str(i));A,B=F[I[sn],:3,:3],r[I[sn],:3,:3]
                if sd=='R':A,B=MX@A@MX,MX@B@MX
                rel=(HF.T@A)@(HR.T@B).T;b=f'finger1-{i+1}.L';X[b]=about(W[0]@TF['h']@rel@TF['h'].T,j(b),at(q,j(b)));q=X[b]
            # bacak: bilek hedefi + diz yonu, ayak tabani duz kalir
            a=pos('Foot');a=np.array([a[0]*k+stance,a[1]*k,AZ+max(0,a[2]-an0-.004)*k]);h=at(X['root'],HIP);kn=pos('Calf')
            fw=ax('Foot',1);fw=fw if fw[1]<0 else -fw;up=-ax('Foot',0)
            yw=np.degrees(np.arctan2(fw[0],-fw[1]));pt=np.degrees(np.arcsin(np.clip(fw[2],-1,1)));pt=0 if abs(pt)<5 else pt-5*np.sign(pt)
            e=np.linalg.norm(a-h)-(Lt+Ls)
            if e>.004:s.err.append(f'leg{sd} {e:.3f}')
            pole=nrm(kn-(pos('Thigh')+pos('Foot'))/2)*.5+np.array([.10,-1,0]);leg(X,a,Rz(yw+3)@Rx(-pt),pole)
    @staticmethod
    def limb(X,u,f,hg,h,kk,shr=.35):
        C=X['clavicle.L'];sh=at(C,SH);e=sh+u*Lu;w=e+f*Lf;c=np.cross(u,f);w_=np.clip((np.linalg.norm(c)-.12)/.25,0,1);hg=nrm(hg)*(1-w_)+nrm(c)*w_
        Ru=frame(u,hg)@TF['ua'].T;Rf=frame(f,hg)@TF['fa'].T;RH=frame(h,kk)@TF['h'].T
        X['shoulder01.L']=about(slerp(C[0],Ru,shr),SH,sh);X['upperarm.L']=about(Ru,SH,sh)
        rel=Rf.T@RH;v=np.array([rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]]);z=np.sqrt(max(1+np.trace(rel),1e-6));tau=np.degrees(2*np.arctan2(v@f0/(2*z),z/2));tau=(tau+180)%360-180
        X['lowerarm01.L']=about(Rf@rot(f0,tau*.25),EL,e);X['lowerarm02.L']=about(Rf@rot(f0,tau*.7),EL,e);X['wrist.L']=about(RH,WR,w)
    def out(s):return Pose.out(s)
def best_loop(name,lo,hi,blend=12):
    """en dikissiz dongu araligi (kare)"""
    d=np.load(DIR+name+'.npz');m=d['M'];nm=[str(x)[6:] for x in d['names']];ix=[nm.index(b) for b in['Pelvis','Spine2','Head','L Forearm','L Hand','R Forearm','R Hand','L Calf','R Calf','L Foot','R Foot']];P=m[:,ix,:3,3].reshape(len(m),-1);best=(9,0,0)
    for a in range(0,len(m)-lo-blend,3):
        for L_ in range(lo,min(hi,len(m)-a-blend),3):
            e=np.abs(P[a:a+blend:4]-P[a+L_:a+L_+blend:4]).max()
            if e<best[0]:best=(e,a,a+L_)
    return best
if __name__=='__main__':
    for n,lo,hi in(('m_idle_neutral_01',120,300),('m_idle_neutral_03',180,330),('m_idle_look_around_01',90,130),('m_cheer_01',60,160),('m_claphands_01',40,120)):print(n,best_loop(n,lo,hi))
