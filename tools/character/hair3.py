# Sac, sakal, kas, kirpik: tek kilavuz egri kumesi -> Blender telleri (render) ve mobil serit/tel geometrisi
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
st=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
N=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
EYEX=.0363
NOSE,MOUTH,CHIN,BROW,EYEZ=1.5655,1.5443,1.4925,1.645,1.6225
def theta(P):return np.degrees(np.arctan2(np.abs(P[:,0]),-(P[:,1]+.045)))
class Head:
    def __init__(s,P,T):
        s.P=P;s.T=T;s.tree=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in T]);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);s.area=np.linalg.norm(f,axis=1)/2;n=np.zeros_like(P)
        for k in range(3):np.add.at(n,T[:,k],f)
        s.N=N(n)
    def near(s,Q):
        C=np.empty((len(Q),3));M=np.empty((len(Q),3));I=np.empty(len(Q),int)
        for k,q in enumerate(Q):c,_,i,_=s.tree.find_nearest(Vector(q));C[k]=c;I[k]=i
        t=s.T[I];a,b,d=s.P[t[:,0]],s.P[t[:,1]],s.P[t[:,2]];v0,v1,v2=b-a,d-a,C-a;e=lambda x,y:(x*y).sum(1);d00,d01,d11,d20,d21=e(v0,v0),e(v0,v1),e(v1,v1),e(v2,v0),e(v2,v1);de=np.maximum(d00*d11-d01*d01,1e-18);v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;W=np.stack([1-v-w,v,w],1)
        s.I,s.W=I,W;M=N((s.N[t]*W[:,:,None]).sum(1));return C,M
    def sample(s,mask,n,seed):
        r=np.random.default_rng(seed);m=mask[s.T].mean(1)*s.area;I=r.choice(len(s.T),n,p=m/m.sum());B=r.dirichlet((1,1,1),n);t=s.T[I];return (s.P[t]*B[:,:,None]).sum(1),N((s.N[t]*B[:,:,None]).sum(1)),(mask[t]*B).sum(1),I,B
def masks(h):
    P,Nn=h.P,h.N;x=np.abs(P[:,0]);z=P[:,2];th=theta(P);rj=.0010*np.sin(th*1.7)+.0008*np.sin(th*4.1+P[:,0]*90)
    ear=(x>.0765)&(z>1.560)&(z<1.650)&(th>86)&(th<112)&(x>.0735+.0)
    top=np.interp(th,[0,8,16,24,34,46,58,68,76,84,92],[1.5635,1.5650,1.5635,1.5590,1.5560,1.5570,1.5640,1.577,1.597,1.628,1.650]);low=np.interp(th,[0,25,50,75,95],[1.488,1.490,1.498,1.512,1.530])
    bd=st(top+rj-z,-.0015,.0055)*st(z,low-.006,low+.010)*(1-st(th,80,88))*(P[:,1]<.005)
    under=st(-Nn[:,2],.80,.98);bd*=1-under*.55
    lw=np.clip(1-(x/.0300)**2,0,1);up=MOUTH+.0088*lw**.6;dn=MOUTH-.0125*lw**.6;lip=st(z,dn-.002,dn)*(1-st(z,up,up+.002))*(x<.031)*(P[:,1]<-.12)
    bd*=1-lip;bd*=1-.8*np.exp(-((x-.0155)**2/.0055**2+(z-1.5315)**2/.0030**2));bd*=1-.5*np.exp(-(x/.0022)**2)*(z>MOUTH)*(z<NOSE)
    bd*=1-ear;inside=(P[:,1]>-.150)&(x<.030)&(z>1.520)&(z<1.57);bd*=~inside
    hl=np.interp(th,[0,14,28,42,54,64,72,80,86,92,104,120,150,180],[1.6985,1.6990,1.6975,1.6900,1.6740,1.6530,1.6320,1.6100,1.5950,1.5950,1.6000,1.565,1.540,1.533])
    sc=st(z-hl-rj*1.5,-.003,.005)*~ear*(th>0)
    return dict(beard=bd,scalp=sc,lip=lip,ear=ear.astype(float))
def grow(h,p,n,flow,L,lift,K,curl=0,seed=0,drop=0):
    """yuzeye yakin kisa teller"""
    r=np.random.default_rng(seed);f=N(flow-n*(flow*n).sum(1,keepdims=True));s=np.cross(n,f);d=N(f+n*lift[:,None]);out=[p-n*.0006];q=p.copy();a=r.normal(0,1,len(p))*curl
    for i in range(1,K):
        t=i/(K-1);d=N(d-n*(drop*lift/(K-1))[:,None]*1.0+s*(a/(K-1))[:,None]);q=q+d*(L/(K-1))[:,None];out.append(q)
    return np.stack(out,1)
def beard(h,mk,n=38000,seed=1):
    p,nn,m,I,B=h.sample(mk['beard']**1.2,n,seed);r=np.random.default_rng(seed+9);sg=np.sign(p[:,0]);x=np.abs(p[:,0]);must=(p[:,2]>MOUTH+.002)&(x<.034);th=theta(p)
    fl=np.stack([np.where(must,sg*(1.3+10*x),sg*.10-p[:,0]*3*(x<.03)),np.where(must,-.1,np.where(th>45,.35,-.25)),np.where(must,-.75,-1.)],1)+r.normal(0,.20,(n,3))
    L=np.where(must,.0078,.0072+.0035*st(1.525-p[:,2],0,.03)*(1-st(th,30,70)))*r.uniform(.65,1.2,n)*(.35+.65*np.clip(m,0,1));L*=1-.55*st(th,62,88)
    return grow(h,p,nn,fl,L,np.where(must,.35,.50)*r.uniform(.7,1.4,n),6,.55,seed,drop=1.1),I,B
def brows(h,n=520,seed=5):
    out=[];II=[];BB=[]
    for sg in(1,-1):
        r=np.random.default_rng(seed+sg);t=r.beta(1.15,1.15,n);v=r.uniform(-1,1,n);xs=.0115+.0505*t;zc=1.6402+.0066*np.sin(np.clip(t/.68,0,1)*np.pi/2)-.0118*st(t,.58,1.);hw=.0060*np.interp(t,[0,.08,.40,.75,1],[.55,1,1.,.60,.12]);z=zc+v*hw
        Q=[];k=[]
        for i,(a,b) in enumerate(zip(xs,z)):
            c=h.tree.ray_cast(Vector((a*sg,-.35,b)),Vector((0,1,0)))
            Q.append(c[0])
        p,nn=h.near(np.array(Q));II.append(h.I.copy());BB.append(h.W.copy())
        up=np.interp(t,[0,.15,.45,1],[1.5,.70,.20,-.42])-v*.42;fl=np.stack([np.full(n,sg*1.),np.zeros(n),up],1)+r.normal(0,.07,(n,3));L=.0125*np.interp(t,[0,.2,.8,1],[.75,1,.95,.6])*r.uniform(.7,1.15,n);out.append(grow(h,p,nn,fl,L,.22*r.uniform(.6,1.3,n),6,.12,seed,drop=1.3))
    return np.concatenate(out),np.concatenate(II),np.concatenate(BB)
# ---- bas saci
PART=-.058
def guides(h,mk,n,seed,big=None,hk=1.):
    """orta kilavuzlar; big verilirse buyuk kumelere cekilir"""
    K=18;_z=h.P[:,2];_t=theta(h.P);p,nn,m,I,B=h.sample(mk['scalp']**2*(1-(_t<104)*(1-st(_z,1.628,1.642))),n*3,seed);r=np.random.default_rng(seed);keep=[];
    d=np.sqrt(.085/n)*.62;ce={}
    for k,q in enumerate(p):
        g=tuple((q/d).astype(int));
        if all(((p[o]-q)**2).sum()>d*d for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) for o in ce.get((g[0]+a,g[1]+b,g[2]+c),())):ce.setdefault(g,[]).append(k);keep.append(k)
    p,nn,m=p[keep],nn[keep],m[keep];n=len(p);th=theta(p);x,y,z=p.T
    w=st(z,1.668,1.702)*(1-.55*st(y,.02,.085));front=(1-st(y,-.135,-.085))*w;side=np.where(x>PART,1.,-1.)
    L=(.020+.016*st(z,1.60,1.67))*(1-w)+w*(.092+.022*front)*np.where(side>0,1,.72);L*=.30+.70*st(z,1.53,1.625);L*=r.uniform(.86,1.12,n)
    H=.0045*(1-w)+w*(.030+.018*front)*np.where(side>0,1,.8)*(1-.35*st(np.abs(x),.045,.075));H*=r.uniform(.85,1.18,n)*hk
    sf=np.stack([.05*np.sign(x),np.where(th<115,.60,.10),-np.ones(n)],1);tf=np.stack([side*(.75+.15*front),.62-.02*front,np.zeros(n)],1);flow=sf*(1-w[:,None])+tf*w[:,None]*1.2
    gs=lambda f,s:np.sin(p@(np.array(f)*s)+np.array([0]*n));ph=1.5*np.sin(x*30+y*14)+.8*np.sin(y*26-x*11+1.);amp=w*.0056+.0010;wl=.058
    pos=p.copy();path=[p-nn*.001];nr=[nn]
    for i in range(1,K):
        t=i/(K-1);c,q=h.near(pos);f=N(flow+np.array([0,0,-1.1])*(w*st(t,.35,1.))[:,None]-q*((flow+np.array([0,0,-1.1])*(w*st(t,.35,1.))[:,None])*q).sum(1,keepdims=True));s_=np.cross(q,f)
        rise=H*np.sin(np.clip(t*1.7,0,1)*np.pi/2)**.8*(1-.55*st(t,.45,1.));slow=np.where(front>.3,.30+.70*st(t,.05,.45),1)
        pos=c+f*(L/(K-1)*slow)[:,None];c2,q2=h.near(pos);a=ph+t*L/wl*6.28;path.append(c2+q2*(rise+.0012)[:,None]+s_*(amp*np.sin(a)*t**.6)[:,None]+q2*(amp*.55*np.sin(a*.9+1.3)*t)[:,None]);nr.append(q2)
    P=np.stack(path,1);NN=np.stack(nr,1)
    for _ in range(2):P[:,1:-1]=.5*P[:,1:-1]+.25*(P[:,:-2]+P[:,2:])
    return P,NN,w,L
def clump(P,w,nb,seed,a=.78):
    """orta kilavuzlari nb buyuk kumeye cek (uca dogru artar)"""
    r=np.random.default_rng(seed);R=P[:,3];c=[r.integers(len(R))]
    d=((R-R[c[0]])**2).sum(1)
    while len(c)<nb:c.append(int(np.argmax(d*(.25+w))));d=np.minimum(d,((R-R[c[-1]])**2).sum(1))
    g=np.argmin(((R[:,None]-R[c][None])**2).sum(2),1);t=np.linspace(0,1,P.shape[1]);k=(a*st(t,.15,1.)**1.1)[None,:,None]*(.35+.65*w)[:,None,None];C=P[c][g];return P+(C-P)*k*.85,g
def strands(h,G,GN,w,per,seed,wid=.0060):
    """her kilavuz cevresinde teller; dipte yayilir, uca dogru toplanir"""
    r=np.random.default_rng(seed);n,K,_=G.shape;t=np.linspace(0,1,K);T=N(np.gradient(G,axis=1));S_=N(np.cross(GN,T));U=np.cross(T,S_)
    a=r.uniform(0,6.28,(n,per));q=np.sqrt(r.uniform(0,1,(n,per)))*wid;dx,dy=q*np.cos(a),q*np.sin(a)*.55
    sp=(1-.80*st(t,.10,1.)**.9);fz=r.normal(0,1,(n,per,2))*.0011*np.array([1,1]);ln=r.uniform(.72,1.04,(n,per));f=np.sin(t[None,None]*r.uniform(4,11,(n,per))[...,None]+r.uniform(0,6.28,(n,per))[...,None])*.0007*t
    X=G[:,None]+S_[:,None]*((dx[...,None]*sp+f+fz[...,0:1]*t)[...,None])+U[:,None]*((dy[...,None]*sp+f*.6+fz[...,1:2]*t)[...,None])
    # uzunluk farki: egri boyunca yeniden ornekle
    u=np.clip(t[None,None]*ln[...,None],0,1)*(K-1);i=np.minimum(u.astype(int),K-2);fr=(u-i)[...,None];X=np.take_along_axis(X,i[...,None].repeat(3,3),2)*(1-fr)+np.take_along_axis(X,(i+1)[...,None].repeat(3,3),2)*fr
    return X.reshape(-1,K,3)
def baby(h,mk,n=14000,seed=21):
    """dip kisa saclar: sac cizgisi ve fade yumusasin"""
    e=mk['scalp']*(1-.75*st(h.P[:,2],1.700,1.722));p,nn,m,I,B=h.sample(e,n,seed);th=theta(p);r=np.random.default_rng(seed);x=p[:,0];w=st(p[:,2],1.668,1.69)*(th<70)
    fl=np.stack([.05*np.sign(x)*(1-w)+w*.9,np.where(th<115,.6,.1)*(1-w)+w*.7,-(1-w)],1)+r.normal(0,.16,(n,3));L=(.0075+.006*w+.004*st(p[:,2],1.58,1.66))*r.uniform(.6,1.2,n)*(.4+.6*np.clip(m,0,1))
    return grow(h,p,nn,fl,L,(.35+.35*w)*r.uniform(.7,1.3,n),6,.3,seed,drop=1.)
def scalp_hair(h,mk,ng=620,nb=58,per=50,seed=3):
    G,GN,w,L=guides(h,mk,ng,seed);G,g=clump(G,w,nb,seed,.66)
    # alt kat: daha yatik ve kumesiz; tutamlarin arasindan arka plan ve deri gorunmez
    Y=[strands(h,*guides(h,mk,ng,seed+40+i,hk=k)[:3],34,seed+50+i,.0075) for i,k in enumerate((.42,.70))]
    return G,GN,w,L,g,np.concatenate([strands(h,G,GN,w,per,seed+1,.0066)]+Y)
def curves(S,name,X,r0,r1,mat):
    import bpy
    n,K,_=X.shape;c=bpy.data.hair_curves.new(name);c.add_curves([K]*n);c.position_data.foreach_set('vector',X.astype(np.float32).ravel());a=c.attributes.new('radius','FLOAT','POINT');t=np.linspace(0,1,K);a.data.foreach_set('value',np.tile(r0+(r1-r0)*t**1.5,n).astype(np.float32));o=bpy.data.objects.new(name,c);S.collection.objects.link(o);c.materials.append(mat);return o
def hairmat(bl,name,col,rough=.32,rr=.45):
    m=bl.M(name);b=m.n('ShaderNodeBsdfHairPrincipled');b.parametrization='COLOR'
    for k,v in dict(Color=(*col,1)).items():b.inputs[k].default_value=v
    for k,v in {'Roughness':rough,'Radial Roughness':rr,'Coat':.0,'Random Roughness':.15}.items():
        if k in b.inputs:b.inputs[k].default_value=v
    hi=m.n('ShaderNodeHairInfo');hs=m.n('ShaderNodeHueSaturation');mr=m.n('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.6;mr.inputs['To Max'].default_value=1.5;m.l(hi.outputs['Random'],mr.inputs['Value']);hs.inputs['Color'].default_value=(*col,1);m.l(mr.outputs[0],hs.inputs['Value']);m.l(hs.outputs[0],b.inputs['Color']);m.l(b.outputs[0],m.out.inputs[0]);return m.m

def lashes(V,F,seed=8):
    """goz kapagi kenari: MakeHuman kirpik yardimci yuzeyinin dip cizgisinden"""
    out=[]
    for e,sg in(('l',1),('r',-1)):
        for k,(L0,up,per) in((2,(.0082,.95,130)),):
            g=f'helper-{e}-eyelashes-{k}'
            if g not in F:continue
            r=np.random.default_rng(seed+k);i=np.unique(np.concatenate(F[g]));P=V[i];c=P.mean(0)
            # dip: goz kuresine en yakin kenar -> x boyunca parcala
            E=np.unique(np.concatenate(F[f'helper-{e}-eye']));ec=(V[E].max(0)+V[E].min(0))/2;rr=np.ptp(V[E][:,0])/2;d=np.linalg.norm(P-ec,axis=1);xs=np.linspace(P[:,0].min(),P[:,0].max(),14);R=[]
            for a,b in zip(xs[:-1],xs[1:]):
                q=(P[:,0]>=a-1e-6)&(P[:,0]<=b+1e-6)
                if q.any():R.append(P[q][np.argmin(d[q])])
            R=np.array(R);R=R[np.argsort(R[:,0]*sg)]
            t=np.linspace(.20,.98,per)*(len(R)-1);j=np.minimum(t.astype(int),len(R)-2);f=(t-j)[:,None];p=R[j]*(1-f)+R[j+1]*f;u=np.linspace(0,1,per)
            dr=N(p-ec);d0=N(np.stack([sg*(-.35+1.35*u),-np.ones(per),np.full(per,-.25 if k==2 else -.5)],1)+r.normal(0,.07,(per,3)));L=L0*st(u,-.15,.35)*(.55+.45*np.sin(np.pi*np.clip(u*.9+.12,0,1)))*r.uniform(.75,1.1,per);Q=[p];q=p.copy()
            for s_ in range(1,7):d0=N(d0+np.array([0,0,up*.33]));q=q+d0*(L/6)[:,None];Q.append(q)
            out.append(np.stack(Q,1))
    return np.concatenate(out)
