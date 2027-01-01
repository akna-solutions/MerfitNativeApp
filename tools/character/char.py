# MBFit karakteri: MakeHuman (CC0) gövde + prosedürel kıyafet/saç/ayakkabı -> parts listesi (numpy)
import os;os.environ['CHAR']='1'
import bpy,bmesh,sys,tempfile,re,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
HERE=os.path.dirname(os.path.abspath(__file__))
import body as B
from rig import *
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
rng=np.random.default_rng(7)
sm=lambda v,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(v,float)-a)/(b-a),0,1))
EXPR=dict(smile={'mouth-corner-puller':1.35,'mouth-upward-retraction':.55,'eye-left-slit':.10,'eye-right-slit':.10},
          open={'mouth-open':.5},blinkL={'eye-left-closure':1.},blinkR={'eye-right-closure':1.},
          brows={k:.8 for k in('eyebrows-left-up','eyebrows-right-up')})
for k in list(EXPR['brows']):
    assert os.path.exists(B.D+f'targets/expression/units/caucasian/{k}.target'),sorted(os.listdir(B.D+'targets/expression/units/caucasian'))
EV={k:B.build(e)[0]-V for k,e in EXPR.items()};VR=B.build(ref=True)[0]
WB={}
for b,l in W.items():
    d=WB.setdefault(bonemap(b),{})
    for i,w in l:d[i]=d.get(i,0)+w
BN=[ 'root']+SP+['neck01','neck02','neck03','head']+[f'{b}.{s}' for s in'LR' for b in ['clavicle','shoulder01','upperarm','lowerarm01','lowerarm02','wrist']+[f'finger{f}-{i}' for f in range(1,6) for i in(1,2,3)]+['thigh','shin','foot','toe']]+['eye.L','eye.R']
BI={b:i for i,b in enumerate(BN)};WB.setdefault('toe.L',{});WB.setdefault('toe.R',{})
WM=np.zeros((len(V),len(BN)))
for b,d in WB.items():
    for i,w in d.items():WM[i,BI[b]]+=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
def one(n,b):
    w=np.zeros((n,len(BN)));w[:,BI[b]]=1;return w
# --- generic mesh with attached weight + morph data carried through bmesh float layers is slow; use barycentric transfer instead
class Part:
    def __init__(s,name,mat,P,T,col,w,morph=None):
        s.name,s.mat,s.P,s.T,s.col,s.w,s.morph=name,mat,np.asarray(P,float),np.asarray(T,int),np.asarray(col,float),np.asarray(w,float),morph or {}
        if s.col.ndim==1:s.col=np.tile(s.col,(len(s.P),1))
PARTS=[]
def add(*a,**k):p=Part(*a,**k);PARTS.append(p);return p
RGB=lambda *c:(np.array(c)/255.)
def sub_quads(Vs,fs,attrs,lv=1):
    """catmull-clark via blender; attrs: list of (n,k) arrays interpolated with the same stencil"""
    ids=np.array(sorted({i for f in fs for i in f}));m=-np.ones(len(Vs),int);m[ids]=range(len(ids));f2=[[int(m[i]) for i in f] for f in fs]
    def run(X):
        me=bpy.data.meshes.new('t');me.from_pydata([tuple(x) for x in X],[],f2);o=bpy.data.objects.new('t',me);S.collection.objects.link(o)
        if lv:md=o.modifiers.new('s','SUBSURF');md.levels=lv
        dg=bpy.context.evaluated_depsgraph_get();r=o.evaluated_get(dg).to_mesh();a=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',a);fc=[list(p.vertices) for p in r.polygons];bpy.data.objects.remove(o);return a.reshape(-1,3),fc
    P,fc=run(Vs[ids]);out=[]
    for A in attrs:
        A=A[ids];k=A.shape[1];pad=np.zeros((len(A),(-k)%3));Q=np.concatenate([A,pad],1);out.append(np.concatenate([run(Q[:,i:i+3])[0] for i in range(0,Q.shape[1],3) if 1],1)[:,:k])
    return P,fc,out
def tri(fc):
    o=[]
    for f in fc:
        for i in range(1,len(f)-1):o.append((f[0],f[i],f[i+1]))
    return np.array(o,int)
def normals(P,T):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def bvh(P,T):return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in T])
def bary(P,T,tree,q):
    """nearest triangle + barycentric coords for query points"""
    I=np.empty(len(q),int);C=np.empty((len(q),3))
    for k,p in enumerate(q):
        c,_,i,_=tree.find_nearest(Vector(p));a,b,d=P[T[i]];I[k]=i;v0,v1,v2=b-a,d-a,np.array(c)-a
        d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;den=max(d00*d11-d01*d01,1e-18);v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;C[k]=(1-v-w,v,w)
    return I,np.clip(C,0,1)
def xfer(A,T,I,C):return (A[T[I]]*C[:,:,None]).sum(1)
cen=lambda f:V[f].mean(0)
# ---------------- skin
EL_=np.mean([V[i] for f in F['helper-l-eye'] for i in f],0);print('eye',EL_)
ER_=np.mean([VR[i] for f in F['helper-l-eye'] for i in f],0)
head_f=[f for f in F['body'] if cen(f)[2]>1.40 and abs(cen(f)[0])<.15]
hs=set(map(tuple,head_f));rest_f=[f for f in F['body'] if tuple(f) not in hs]
mk=list(EV);HP,hf,(HW,*HM_)=sub_quads(V,head_f,[WM]+[EV[k] for k in mk]+[VR],2);HPR=HM_.pop();HMo=dict(zip(mk,HM_));HT=tri(hf);HNn=normals(HP,HT);htree=bvh(HP,HT)
MZ=1.5485
def paint(P,Nn,T):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];n=len(P);skin=RGB(232,171,136);c=np.tile(skin,(n,1))
    mix=lambda c,t,m:c*(1-m[:,None])+np.asarray(t)*m[:,None]
    th=np.degrees(np.arctan2(x,-(y+.045)));head=sm(z,1.47,1.50)
    g=lambda cx,cz,r:np.exp(-((P[:,0]*np.sign(P[:,0])-cx)**2+(z-cz)**2)/r**2)*(y<-.08)
    c=mix(c,RGB(226,122,98),.30*g(.045,1.585,.020)+.35*g(0,1.586,.011)); ear=(x>.079)&(z>1.56)&(z<1.645)&(y>-.07);c=mix(c,RGB(214,128,98),ear*.45)
    c=mix(c,RGB(196,122,96),.16*np.exp(-((x-ER_[0])**2/.022**2+(z-ER_[2])**2/.011**2))*(y<-.09))
    # beard
    from numpy import interp
    top=interp(th,[0,9,16,24,32,42,54,66,78,92],[1.5640,1.5655,1.5625,1.5570,1.5480,1.5450,1.5490,1.566,1.600,1.630]);jit=.0006*np.sin(th*1.9)
    bd=sm(top+jit-z,-.0016,.0040)*(1-sm(th,84,92))*(y<-.02);low=interp(th,[0,30,60,90],[1.492,1.497,1.512,1.530]);bd=bd*sm(z,low-.004,low+.008)*(Nn[:,2]>-1.1)
    under=sm(-Nn[:,2],.75,.98);bd=bd*(1-under*.7)
    lw=np.clip(1-(x/.0285)**2,0,1);up=MZ+.0062*lw**.55*(1-.22*np.exp(-(x/.004)**2))+.0012;dn=MZ-.0082*lw**.6
    lip=sm(z,dn-.0014,dn+.0006)*(1-sm(z,up-.0006,up+.0014))*(x<.0288)*(y<-.10)
    gap=np.exp(-((x-.013)**2/.006**2+(z-1.5325)**2/.003**2));bd=bd*(1-lip)*(1-.75*gap)
    nos=np.exp(-((x-.0)**2/.018**2+(z-1.577)**2/.008**2));bd=bd*(1-sm(nos,.55,.85))*(1-sm(x,.074,.080)*(z<1.60)*(y>-.075))
    c=mix(c,RGB(205,118,98),lip*.62)
    beard=bd;c=mix(c,RGB(50,33,26),beard*.90)
    nost=(Nn[:,2]<-.35)&(x<.014)&(z>1.571)&(z<1.5835)&(y<-.13);c=mix(c,RGB(120,60,48),nost*.6)
    # scalp / fade
    hl=interp(th,[0,20,36,48,58,70,84,96,120,180],[1.689,1.687,1.677,1.664,1.648,1.640,1.618,1.630,1.560,1.528]);hr=sm(z-hl-.0015*np.sin(th*1.3),-.004,.005)*(1-ear)*(z>1.52)
    fade=interp(z,[1.53,1.60,1.67],[.35,.72,.96]);c=mix(c,RGB(38,26,22),hr*np.where(th>45,fade,.95))
    sb=(th>80)&(th<92)&(z>1.59)&(z<1.66)&~ear;c=mix(c,RGB(48,31,25),sb*.0)
    inner=np.zeros(n)
    return c,beard,hr*head,lip
HNR=normals(HPR,HT);hc,beard,hair_m,lip=paint(HPR,HNR,HT);hc0=hc
# inside of the mouth: vertices behind the lips facing inwards
inn=(np.abs(HPR[:,0])<.034)&(np.abs(HPR[:,2]-MZ)<.030)&(HPR[:,1]>-.1445+np.abs(HPR[:,0])*.55)&(HPR[:,1]<-.06)
cov=np.array([htree.ray_cast(Vector(p)+Vector((0,-.0008,0)),Vector((0,-1,0)))[0] is not None for p in HP]);inn&=cov;hc[inn]=RGB(92,30,32)
HPL=HP.copy();V0=V.copy();HP=HP+HNn*(beard*.0006+hair_m*.0008)[:,None]
def ribbon(path,wid,hgt,nrm,sides=7):
    """closed lens tube. path (k,3), wid/hgt (k,), nrm (k,3) up vector"""
    path=np.asarray(path);tg=np.gradient(path,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);P=[];T=[];U=[]
    for i in range(len(path)):
        u=nrm[i]-tg[i]*(nrm[i]@tg[i]);u/=np.linalg.norm(u)+1e-9;v=np.cross(tg[i],u)
        for k in range(sides):
            a=2*np.pi*k/sides;P.append(path[i]+v*np.cos(a)*wid[i]+u*np.sin(a)*hgt[i]);U.append(np.sin(a))
    for i in range(len(path)-1):
        for k in range(sides):
            a,b=i*sides+k,i*sides+(k+1)%sides;T+=[(a,a+sides,b+sides),(a,b+sides,b)]
    T+=[(0,k+1,k) for k in range(1,sides-1)];e=(len(path)-1)*sides;T+=[(e,e+k,e+k+1) for k in range(1,sides-1)]
    return np.array(P),np.array(T),np.array(U)
# ---------------- garments from helper-tights
def garment(faces,cut,sub=1):
    """cut(bm) trims. returns P,T(tri),W,faces"""
    ids=sorted({i for f in faces for i in f});m={i:k for k,i in enumerate(ids)}
    bm=bmesh.new();lay=bm.verts.layers.deform.verify();vs=[bm.verts.new(V[i]) for i in ids]
    for v,i in zip(vs,ids):
        for b in np.nonzero(WM[i])[0]:v[lay][int(b)]=float(WM[i,b])
    for f in faces:bm.faces.new([vs[m[i]] for i in f])
    if sub:
        me=bpy.data.meshes.new('g');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('g',me);S.collection.objects.link(o)
        for b in BN:o.vertex_groups.new(name=b)
        o.modifiers.new('s','SUBSURF').levels=sub;dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new();bm.from_mesh(o.evaluated_get(dg).to_mesh());bpy.data.objects.remove(o)
    cut(bm);bm.verts.ensure_lookup_table();bm.verts.index_update();lay=bm.verts.layers.deform.active
    w=np.zeros((len(bm.verts),len(BN)))
    for v in bm.verts:
        for b,a in v[lay].items():w[v.index,b]=a
    w/=np.maximum(w.sum(1,keepdims=True),1e-9);P=np.array([v.co for v in bm.verts]);fc=[[v.index for v in f.verts] for f in bm.faces];fc_n=np.array([f.normal for f in bm.faces]);bm.free();return P,fc,w
geo=lambda bm,sel=None:(lambda fs:fs+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts}))([f for f in bm.faces if sel is None or sel(f.calc_center_median())])
def bis(bm,co,no,sel=None,outer=True):bmesh.ops.bisect_plane(bm,geom=geo(bm,sel),plane_co=co,plane_no=no,clear_outer=outer,dist=.0004)
def nbrs(n,fc):
    E=np.array([(f[i],f[(i+1)%len(f)]) for f in fc for i in range(len(f))]);E=np.unique(np.sort(E,1),axis=0);return E
def smooth(P,E,it,f,bd=None):
    """bd: boundary verts smoothed only along boundary"""
    n=len(P);deg=np.bincount(E.ravel(),minlength=n)[:,None];f=np.asarray(f,float)*np.ones(n)
    for _ in range(it):
        a=np.zeros_like(P);np.add.at(a,E[:,0],P[E[:,1]]);np.add.at(a,E[:,1],P[E[:,0]]);P=P+(a/np.maximum(deg,1)-P)*f[:,None]
    return P
def boundary(fc):
    from collections import Counter
    c=Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in fc for i in range(len(f)));d=[(f[i],f[(i+1)%len(f)]) for f in fc for i in range(len(f)) if c[tuple(sorted((f[i],f[(i+1)%len(f)])))]==1];return np.array(d)
BP=V;BF=tri(F['body']);BNn=normals(V,BF);btree=bvh(V,BF)
def push(P,fc,d,own=None):
    """keep garment at least d from body"""
    Nn=normals(P,tri(fc))
    for _ in range(3):
        for i,p in enumerate(P):
            c,n,_,_=btree.find_nearest(Vector(p));c=np.array(c);n=np.array(n);s=(p-c)@n
            if s<d[i]:P[i]=p+n*(d[i]-s)
    return P
def rim(P,fc,w,col,th=.007):
    """fold garment edges inwards for visible thickness"""
    E=boundary(fc);Nn=normals(P,tri(fc));vs=np.unique(E);m={v:len(P)+k for k,v in enumerate(vs)}
    P2=np.concatenate([P,P[vs]-Nn[vs]*th]);fc=fc+[[b,a,m[a],m[b]] for a,b in E];return P2,fc,np.concatenate([w,w[vs]]),np.concatenate([col,col[vs]*.55])
ua=N(EL-SH);SL=SH+ua*(Lu*.60)
def cut_shirt(bm):
    for sg in(1,-1):bis(bm,(SL+ua*.03)*[sg,1,1],ua*[sg,1,1],sel=lambda c,sg=sg:c.x*sg>.19)
def final_shirt(bm):
    bis(bm,(0,0,.970),(0,0,-1))
    for sg in(1,-1):bis(bm,SL*[sg,1,1],(ua+np.array([0,.0,.10]))*[sg,1,1],sel=lambda c,sg=sg:c.x*sg>.19)
    g=lambda v:np.hypot(v.co.x/.072,(v.co.y+.030)/.071) if v.co.z>1.38 else 9
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(g(v) for v in f.verts)<1 and sum(g(v)<1 for v in f.verts)>=2],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for v in bm.verts:
        if g(v)<1.35 and any(e.is_boundary for e in v.link_edges):r=g(v);v.co.x/=r;v.co.y=(v.co.y+.030)/r-.030
def recut(P,fc,w,fn):
    bm=bmesh.new();lay=bm.verts.layers.deform.verify();vs=[bm.verts.new(p) for p in P]
    for v,a in zip(vs,w):
        for b in np.nonzero(a)[0]:v[lay][int(b)]=float(a[b])
    for f in fc:bm.faces.new([vs[i] for i in f])
    fn(bm);bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v.is_boundary],dist=.0025);bm.verts.index_update();lay=bm.verts.layers.deform.active;w=np.zeros((len(bm.verts),len(BN)))
    for v in bm.verts:
        for b,a in v[lay].items():w[v.index,b]=a
    w/=np.maximum(w.sum(1,keepdims=True),1e-9);P=np.array([v.co for v in bm.verts]);fc=[[v.index for v in f.verts] for f in bm.faces if len({v.index for v in f.verts})>2];bm.free()
    Eb=boundary(fc);bv=np.zeros(len(P));bv[np.unique(Eb)]=1;P=smooth(P,np.unique(np.sort(Eb,1),axis=0),6,.5*bv);return P,fc,w
tf=[f for f in F['helper-tights'] if cen(f)[2]>.90 and abs(cen(f)[0])<.50]
P,fc,w=garment(tf,cut_shirt);E=nbrs(len(P),fc);print('shirt',len(P))
bd=np.unique(boundary(fc));fz=np.ones(len(P));fz[bd]=0
lowz=1-sm(P[:,2],1.06,1.22);P0=P.copy();P=smooth(P,E,10,.5*fz);P2=smooth(P,E,45,.5*fz);P=P*(1-.75*lowz[:,None])+P2*.75*lowz[:,None]
Nn=normals(P,tri(fc));arm_=sm(np.abs(P[:,0]),.20,.25);off=.0085+.007*lowz+.0030*arm_*sm((np.abs(P)-SH)@ua,.03,.16)
neck=sm(P[:,2],1.40,1.425)*(np.abs(P[:,0])<.14);off=off-.0045*neck
P=P+Nn*off[:,None];P=push(P,fc,off*.8);P=smooth(P,E,5,.5*fz);P=push(P,fc,off*.65)
P,fc,w=recut(P,fc,w,final_shirt)
exec(open(os.path.join(HERE,'cloth.py')).read())
P,fc,w=subdiv_simple(P,fc,w);print('shirt sub',len(P))
def tidy(P,fc,pick,it=40):
    """kenar cizgisini duzlestir, komsulari yumusat"""
    E_=nbrs(len(P),fc)
    for L_ in loops(fc):
        q=P[L_]
        if not pick(q.mean(0)):continue
        q0=q.copy()
        for _ in range(it):q=.5*q+.25*np.roll(q,1,0)+.25*np.roll(q,-1,0)
        q=q.mean(0)+(q-q.mean(0))*(np.linalg.norm(q0-q0.mean(0),axis=1).mean()/np.linalg.norm(q-q.mean(0),axis=1).mean());P[L_]=q
        d=np.linalg.norm(P[:,None]-q[None,::3],axis=2).min(1);f=.5*(1-sm(d,.004,.030));f[L_]=0;P=smooth(P,E_,12,f)
    return P
isneck=lambda m:m[2]>1.36 and abs(m[0])<.05
P=tidy(P,fc,isneck,50);P=tidy(P,fc,lambda m:abs(m[0])>.2,20);P=push(P,fc,np.full(len(P),.004))
pin=(1-sm(np.linalg.norm(P-P[[i for L_ in loops(fc) if isneck(P[L_].mean(0)) for i in L_]].mean(0),axis=1),.085,.13))
ax_=np.abs(P[:,0]);slv=sm(ax_,.17,.23);chest=sm(P[:,2],1.16,1.24)*(1-slv)*(P[:,1]<-.02)
grow=.05+.11*(1-sm(P[:,2],1.05,1.22))*(1-slv)+.08*slv-.040*chest
P=simulate(P,fc,w,pin,grow,frames=32,bend=3,tens=14)
col=np.tile(RGB(42,44,52),(len(P),1));SHIRT=(P.copy(),tri(fc),w.copy())
# yaka: simulasyondan cikan boyun cizgisini izler
_st=bvh(*SHIRT[:2])
for L_ in loops(fc):
    if not isneck(P[L_].mean(0)):continue
    q=P[L_][::2];q=np.concatenate([q,q[:1]]);_nr=np.array([np.array(_st.find_nearest(Vector(a))[1]) for a in q])
    for _ in range(12):_nr[:-1]=(.5*_nr[:-1]+.25*np.roll(_nr[:-1],1,0)+.25*np.roll(_nr[:-1],-1,0));_nr[-1]=_nr[0]
    _nr/=np.linalg.norm(_nr,axis=1,keepdims=True);_p,_t,_u=ribbon(q+np.array(_nr)*.0024,np.full(len(q),.0068),np.full(len(q),.0034),np.array(_nr),8);_I,_C=bary(SHIRT[0],SHIRT[1],_st,_p);add('collar','cloth',_p,_t,RGB(50,53,62),xfer(w,SHIRT[1],_I,_C))
P,fc,w,col=rim(P,fc,w,col);add('shirt','cloth',P,tri(fc),col,w)
# shorts
HEM=.655
def cut_shorts(bm):
    bis(bm,(0,0,1.04),(0,.1,1))
    for sg in(1,-1):
        q=lambda c,sg=sg:c.x*sg>0
        bis(bm,(.13*sg,0,HEM),(.06*sg,0,-1),sel=q)
def final_shorts(bm):
    bis(bm,(0,0,1.03),(0,.1,1))
    for sg in(1,-1):
        q=lambda c,sg=sg:c.x*sg>0
        bis(bm,(.13*sg,0,HEM+.012),(.06*sg,0,-1),sel=q);bis(bm,(.13*sg,0,HEM+.034),(.06*sg,0,-1),sel=q,outer=False)
        for yy,sl in((-.040,.10),(.0,.10)):bis(bm,(.0,yy,.80),(0,1,sl),sel=lambda c,sg=sg:c.x*sg>.085,outer=False)
tf=[f for f in F['helper-tights'] if .58<cen(f)[2]<1.12 and abs(cen(f)[0])<.25 and cen(f)[1]>-.19]
P,fc,w=garment(tf,cut_shorts);E=nbrs(len(P),fc);print('shorts',len(P));R0=P.copy()
bd=np.unique(boundary(fc));fz=np.ones(len(P));fz[bd]=0
P=smooth(P,E,14,.5*fz);Nn=normals(P,tri(fc));dn=sm(-P[:,2],-.93,-HEM)
ax=HIP+np.outer((HIP[2]-P[:,2])/(HIP[2]-KN[2]),KN-HIP);ax[:,0]*=np.sign(P[:,0]);rd=P-ax;rd[:,2]=0;rd/=np.maximum(np.linalg.norm(rd,axis=1,keepdims=True),1e-6)
inner=sm(-rd[:,0]*np.sign(P[:,0]),.35,.9)*(1-.35*dn);Nn=Nn*(1-dn[:,None])+rd*dn[:,None]
off=.006+.022*dn*(1-.55*inner);P=P+Nn*off[:,None]
P[:,0]=np.where((np.abs(P[:,0])<.0035)&(R0[:,2]<.86)&(np.abs(R0[:,0])>.004),.0035*np.sign(R0[:,0]),P[:,0])
fold=.0022*np.sin(np.arctan2(rd[:,0],rd[:,1])*7)*dn;P=P+rd*fold[:,None];P=push(P,fc,np.full(len(P),.0045));P=smooth(P,E,2,.4*fz)
P,fc,w=recut(P,fc,w,final_shorts);P,fc,w=subdiv_simple(P,fc,w);R0=P.copy()
pin=sm(P[:,2],.985,1.010);legd=1-sm(P[:,2],.66,.90);P=simulate(P,fc,w,pin,.03+.090*legd,frames=32,bend=2.5,tens=12,thick=.005)
fcen=np.array([R0[f].mean(0) for f in fc]);base=RGB(36,38,46);blue=RGB(30,98,246)
hemline=HEM+.034+.06*(np.abs(fcen[:,0])-.13);yy=-.10*(fcen[:,2]-.80);isb=(fcen[:,2]<hemline)|((np.abs(fcen[:,0])>.085)&(fcen[:,1]>-.040+yy)&(fcen[:,1]<yy)&(fcen[:,2]<1.02))
def split(P,fc,w,flag):
    A=[f for f,k in zip(fc,flag) if k];Bf=[f for f,k in zip(fc,flag) if not k];return A,Bf
P,fc2,w,_c=rim(P,fc,w,np.tile(base,(len(P),1)));isb=np.concatenate([isb,[fcc[0]<0 for fcc in np.zeros((len(fc2)-len(fc),1))]]);isb[len(fc):]=[R0[f[0]][2]<HEM+.06 for f in fc2[len(fc):]]
SHORTS=(P.copy(),tri(fc2));SHORTSW=w.copy();A,Bf=split(P,fc2,w,isb)
def compact(P,T,*a):
    u,i=np.unique(T,return_inverse=True);return (P[u],i.reshape(T.shape),*[x[u] for x in a])
NS=normals(P,tri(fc2))
for nme,ff,c in(('shortsBlue',A,blue),('shorts',Bf,base)):
    p,t,ww,nn=compact(P,tri(ff),w,NS);q=add(nme,'cloth',p,t,c,ww);q.N=nn
# ---------------- visible skin elsewhere (hide what clothes cover)
ct=[bvh(*SHIRT[:2]),bvh(*SHORTS)];hid=np.zeros(len(V),bool)
used=np.unique([i for f in F['body'] for i in f])
VI=to_idle(V,WM);NI=normals(VI,BF);cti=[bvh(to_idle(SHIRT[0],SHIRT[2]),SHIRT[1]),bvh(to_idle(SHORTS[0],SHORTSW),SHORTS[1])];poke=np.zeros(len(V))
for i in used:
    if V[i][2]<.55 or V[i][2]>1.50 or abs(V[i][0])>.60:continue
    p,n=Vector(VI[i]),Vector(NI[i])
    for t in cti:
        a=t.ray_cast(p-n*.002,n,.07);b_=t.ray_cast(p+n*.002,-n,.045)
        if a[0] is not None:hid[i]=True
        if b_[0] is not None:hid[i]=True;poke[i]=max(poke[i],b_[3]+.002)
HI=to_idle(HP,HW);HNI=normals(HI,HT);hpoke=np.zeros(len(HP));hhid=np.zeros(len(HP),bool)
for i in np.nonzero(HP[:,2]<1.50)[0]:
    p,n=Vector(HI[i]),Vector(HNI[i]);a=cti[0].ray_cast(p-n*.002,n,.07);b_=cti[0].ray_cast(p+n*.002,-n,.045);hhid[i]=a[0] is not None or b_[0] is not None
    if b_[0] is not None:hpoke[i]=b_[3]+.003
def erode(h,it):
    E=nbrs(len(V),F['body'])
    for _ in range(it):
        b=~h;h=h.copy();h[E[b[E[:,1]],0]]=False;h[E[b[E[:,0]],1]]=False
    return h
h0_=hid.copy();hid=erode(hid,2);V=V-BNn*np.where(h0_,np.maximum(poke,.006),0)[:,None];FOOT=V[:,2]<.060
rf=[f for f in rest_f if not all(hid[i] for i in f) and not all(FOOT[i] for i in f)]
p,fc_,(ww,pr_)=sub_quads(V,rf,[WM,VR],0);ww=ww/ww.sum(1,keepdims=True);t=tri(fc_);nn=normals(p,t);c,_,_,_=paint(pr_,nn,t);sock=sm(-p[:,2],-.150,-.1485)
q=add('skinBody','skin',p,t,c,ww);q.N=nn
hk=[f for f in hf if not all(hhid[i] for i in f)];HP=HP-HNn*np.where(hhid,np.maximum(hpoke,.006),0)[:,None]
_Pc,_fc,_=sub_quads(V0,head_f,[WM[:,:3]],1)
from mathutils.kdtree import KDTree
_kd=KDTree(len(HPL))
for _i,_q in enumerate(HPL):_kd.insert(_q,_i)
_kd.balance();_m=np.array([_kd.find(q)[1] for q in _Pc]);assert max(_kd.find(q)[2] for q in _Pc)<2e-4
_hk=set(map(tuple,hk));_fine=[];_co=[]
for _b in range(len(head_f)):
    _q=HPR[np.unique(hf[16*_b:16*_b+16])];_r=_q.mean(0);_on=_r[1]<-.085 and 1.527<_r[2]<1.690 and np.abs(_q[:,0]).max()<.072
    if _on:_fine+=[f for f in hf[16*_b:16*_b+16] if tuple(f) in _hk]
    elif any(tuple(f) in _hk for f in hf[16*_b:16*_b+16]):_co+=[[int(_m[i]) for i in f] for f in _fc[4*_b:4*_b+4]]
_ce={tuple(sorted((f[i],f[(i+1)%4]))) for f in _co for i in range(4)};_nb={}
for _x,_y in boundary(_fine):_nb.setdefault(_x,set()).add(_y);_nb.setdefault(_y,set()).add(_x)
HNf=normals(HP,HT);_sn=0
for _v,_s in _nb.items():
    _s=list(_s)
    if len(_s)==2 and tuple(sorted(_s)) in _ce:
        _sn+=1
        for A in (HP,HW,HNf,hc,*[HMo[k] for k in mk]):A[_v]=(A[_s[0]]+A[_s[1]])/2
print('kafa ince',len(_fine),'kaba',len(_co),'dikis',_sn);hk=_fine+_co
p,t,ww,nn,cc,*mm=compact(HP,tri(hk),HW,HNf,hc,*[HMo[k] for k in mk]);q=add('skinHead','skin',p,t,cc,ww,morph=dict(zip(mk,mm)));q.N=nn
q=PARTS[-2]  # match normals across the head/body seam
k={tuple(np.round(a,6)):b for a,b in zip(p,nn)}
# ---------------- eyes, teeth, lashes
def eyeball(c,r,sd):
    rings=[0,3,7.5,9.5,12,17,22,24.5,27,31,40,55,75,100];cols=[(12,9,9)]*3+[(18,11,9),(74,42,24),(112,66,34),(96,54,28),(44,25,16),(150,140,136),(238,236,234)]+[(244,242,240)]*4
    n=28;P=[c+[0,-r*1.0,0]];C=[cols[0]];T=[]
    for a,cl in zip(rings[1:],cols[1:]):
        for k in range(n):
            q=2*np.pi*k/n;A=np.radians(a);P.append(c+r*np.array([np.sin(A)*np.cos(q),-np.cos(A),np.sin(A)*np.sin(q)]));shade=1-.22*sm(np.sin(q)*np.sin(A),.1,.6);C.append(np.array(cl)*shade)
    for k in range(n):
        T.append((0,1+k,1+(k+1)%n))
        for g in range(len(rings)-2):a=1+g*n;T+=[(a+k,a+n+k,a+n+(k+1)%n),(a+k,a+n+(k+1)%n,a+(k+1)%n)]
    add('eye'+sd,'gloss',P,T,np.array(C)/255,one(len(P),'eye.'+sd))
    H=[c+r*1.004*np.array(d) for d in [N((-.17+.075*np.cos(u),-.97,.20+.075*np.sin(u))) for u in np.linspace(0,2*np.pi,11)[:-1]]];H=[c+r*1.006*N((-.17,-.97,.20))]+H
    add('glint'+sd,'unlit',H,[(0,1+k,1+(k+1)%10) for k in range(10)],(1,1,1),one(11,'eye.'+sd))
er=np.ptp(V[np.unique(F['helper-l-eye'])][:,0])/2;EYE={'L':EL_,'R':EL_*[-1,1,1]};print('eyer',er)
for s_ in'LR':eyeball(EYE[s_],er,s_)
def helper(name,g,mat,colr,lv=0,th=0,disp=None):
    P,fc,(w,*ms)=sub_quads(V,F[g],[WM]+[EV[k] for k in mk],lv);T=tri(fc);w=one(len(P),'head')
    if 'lash' in g:
        c_=EYE['L' if '-l-' in g else 'R'];d_=P-c_;r_=np.linalg.norm(d_,axis=1,keepdims=True);P=c_+d_/r_*np.minimum(r_,er+(r_-er)*.38)
    add(name,mat,P,np.concatenate([T,T[:,::-1]]) if th else T,colr,w,morph=dict(zip(mk,ms)))
print([g for g in F if 'lash' in g or 'teeth' in g])
helper('teethU','helper-upper-teeth','print',RGB(246,244,240));helper('teethL','helper-lower-teeth','print',RGB(236,232,226))
for s_ in'lr':
    for k in(2,):
        if f'helper-{s_}-eyelashes-{k}' in F:helper(f'lash{s_}{k}',f'helper-{s_}-eyelashes-{k}','hair',RGB(22,14,12),0,1)
exec(open(os.path.join(HERE,'hair.py')).read())
# ---------------- logo on chest and shorts (from assets/brand svg)
BRAND=os.path.join(HERE,'..','..','assets','brand','')
SVG=open(BRAND+'mbfit-wordmark.svg').read()
def svgpolys(d):
    tk=re.findall(r'[MLHVCZ]|-?\d+\.?\d*',d);i=0;out=[];cur=None;cmd=None;p=(0,0)
    nx=lambda:float(tk.pop(0))
    while tk:
        if tk[0].isalpha():cmd=tk.pop(0)
        if cmd=='Z':out.append(cur);cur=None;continue
        if cmd=='M':p=(nx(),nx());cur=[p];cmd='L'
        elif cmd=='L':p=(nx(),nx());cur.append(p)
        elif cmd=='H':p=(nx(),p[1]);cur.append(p)
        elif cmd=='V':p=(p[0],nx());cur.append(p)
        elif cmd=='C':
            a,b,c=[(nx(),nx()) for _ in range(3)]
            for t in np.linspace(0,1,7)[1:]:cur.append(tuple(np.array(p)*(1-t)**3+3*np.array(a)*t*(1-t)**2+3*np.array(b)*t*t*(1-t)+np.array(c)*t**3))
            p=c
    return out
def area(p):p=np.array(p);q=np.roll(p,-1,0);return (p[:,0]*q[:,1]-q[:,0]*p[:,1]).sum()/2
def logo(SV,scale,org,proj,surf,tag,white=(1,1,1),maxe=.006):
    PS,TS,WS=surf;tree=bvh(PS,TS);shapes=[]
    for d,c in re.findall(r'<path d="([^"]+)" fill="([^"]+)"',SV):
        pl=svgpolys(d);outer=[p for p in pl if area(p)*area(pl[0])>0];holes=[p for p in pl if area(p)*area(pl[0])<0]
        for o in outer:
            a=np.array(o);hs_=[h for h in holes if a[:,0].min()<h[0][0]<a[:,0].max() and a[:,1].min()<h[0][1]<a[:,1].max()];shapes.append(([o]+hs_,white))
    for x,y,w_,h_ in re.findall(r'<rect x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)"',SV):
        x,y,w_,h_=map(float,(x,y,w_,h_));shapes.append(([[(x,y),(x+w_,y),(x+w_,y+h_),(x,y+h_)]],RGB(37,110,255)))
    al=np.concatenate([np.array(s[0][0]) for s in shapes]);mid=(al.max(0)+al.min(0))/2
    for pls,c in shapes:
        vv=[Vector((x-mid[0],-(y-mid[1]),0))*scale for pl in pls for x,y in pl];tt=tessellate_polygon([[Vector((x-mid[0],-(y-mid[1]),0))*scale for x,y in pl] for pl in pls])
        bm=bmesh.new();bv=[bm.verts.new(v) for v in vv]
        for t_ in tt:
            try:bm.faces.new([bv[i] for i in t_])
            except ValueError:pass
        for _ in range(6):
            le=[e for e in bm.edges if e.calc_length()>maxe]
            if not le:break
            bmesh.ops.subdivide_edges(bm,edges=le,cuts=1);bmesh.ops.triangulate(bm,faces=bm.faces[:])
        bm.verts.index_update();Q=[];NN=[]
        for v in bm.verts:
            o,d=proj(v.co.x,v.co.y);h=tree.ray_cast(Vector(o),Vector(d));
            if h[0] is None:h=tree.find_nearest(Vector(o)+Vector(d)*.3)
            n_=np.array(h[1]);n_=n_ if n_@d<0 else -n_;Q.append(np.array(h[0])+n_*.0011);NN.append(n_)
        Q=np.array(Q);T=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free()
        f=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]);fl=(f*np.array(NN)[T[:,0]]).sum(1)<0;T[fl]=T[fl][:,::-1]
        I,C=bary(PS,TS,tree,Q);add(tag,'print',Q,T,c,xfer(WS,TS,I,C))
logo(SVG,.155/367.4,None,lambda u,v:((u,-.5,1.318+v),(0,1,0)),SHIRT,'logoChest')
MONO=open(BRAND+'mbfit-monogram.svg').read()
WSH=[w for w in[PARTS]][0]
SW=w
logo(MONO,.040/153,None,lambda u,v:((.118+u,-.5,.735+v),(0,1,0)),(SHORTS[0],SHORTS[1],SW),'logoShorts')
logo(MONO,.034/153,None,lambda u,v:((-u,.5,1.375+v),(0,-1,0)),SHIRT,'logoBack')
# ---------------- shoes, socks, watch
def shoe():
    fs=[f for f in F['body'] if cen(f)[2]<.135 and cen(f)[0]>0];ids=sorted({i for f in fs for i in f});m={i:k for k,i in enumerate(ids)}
    bm=bmesh.new();vs=[bm.verts.new(V[i]) for i in ids];[bm.faces.new([vs[m[i]] for i in f]) for f in fs];bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]);bm.normal_update()
    for v in bm.verts:v.co+=v.normal*.010
    me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('s',me);S.collection.objects.link(o)
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.0072;s=o.modifiers.new('m','SMOOTH');s.iterations=16;s.factor=.5
    dg=bpy.context.evaluated_depsgraph_get();r=o.evaluated_get(dg).to_mesh();a=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',a);fc=[list(p.vertices) for p in r.polygons];bpy.data.objects.remove(o);P=a.reshape(-1,3)
    return P,fc
P,fc=shoe();st_=bvh(P,tri(fc))
ya,yb=P[:,1].min(),P[:,1].max();print('shoe y',ya,yb,'x',P[:,0].min(),P[:,0].max())
OPEN=lambda p:p[2]<.088+.22*(p[1]-AN[1]) if p[1]>AN[1]-.07 else True
fk=[f for f in fc if OPEN(P[f].mean(0))];P[:,2]=np.maximum(P[:,2],.006)
E=boundary(fk);Nn=normals(P,tri(fk));tt=np.zeros(len(P));
def shoew(P):
    w=np.zeros((len(P),len(BN)));a=sm(-P[:,1],-BALL[1]-.025,-BALL[1]+.025);k=np.clip((P[:,2]-.07)/.07,0,.5)*(1-a);w[:,BI['toe.L']]=a;w[:,BI['shin.L']]=k;w[:,BI['foot.L']]=1-a-k;return w
x,y,z=P.T;c=np.tile(RGB(236,239,244),(len(P),1));u=(y-ya)/(yb-ya)
mid_=np.interp(u,[0,.2,.5,.8,1],[0,0,0,0,0])
def mixc(c,t,m):return c*(1-m[:,None])+np.asarray(t)*m[:,None]
c=mixc(c,RGB(28,30,36),sm(u,.70,.73)*(z>.03));c=mixc(c,RGB(28,30,36),sm(-u,-.13,-.10))
side=np.abs(Nn[:,0]);
xm=np.interp(u,[0,1],[np.median(x[u<.2]),np.median(x[u>.8])]);ton=sm(.021-np.abs(x-xm),0,.004)*(Nn[:,2]>.35)*(u>.22)*(u<.66);c=mixc(c,RGB(30,32,38),ton)
pp,ff,ww,cc=rim(P,fk,shoew(P),c,.006)
SHOEP=[('shoe','shoe',*((lambda p,t,w_,c_:(p,t,c_,w_))(*compact(pp,tri(ff),ww,cc))))]
SHW=ww
# sole: outline polar around centre, extruded with rounded edge
q=P[P[:,2]<.045];ctr=np.array([(x.min()+x.max())/2*0+np.median(q[:,0]),(ya+yb)/2]);K=52;an=np.linspace(0,2*np.pi,K+1)[:-1];out=[]
from mathutils.geometry import convex_hull_2d
hull=q[convex_hull_2d([Vector(a) for a in q[:,:2]])][:,:2]
def support(d):
    best=1e9;h=hull;o=ctr
    for a,b in zip(h,np.roll(h,-1,0)):
        e=b-a;den=d[0]*e[1]-d[1]*e[0]
        if abs(den)<1e-12:continue
        t=((a[0]-o[0])*e[1]-(a[1]-o[1])*e[0])/den;s=((a[0]-o[0])*d[1]-(a[1]-o[1])*d[0])/den
        if t>0 and -1e-6<=s<=1+1e-6:best=min(best,t)
    return best
rad=np.array([support(np.array([np.cos(a),np.sin(a)])) for a in an]);SP_=[];SC=[];ST=[]
lv=[(-.016,-.010,0),(-.016,.001,0),(-.011,.005,0),(-.0005,.0052,1),(.0,.0050,1),(.012,.0045,1),(.021,.0025,1),(.022,-.006,1)]
for z_,o_,k in lv:
    for a,r_ in zip(an,rad):
        d=np.array([np.cos(a),np.sin(a)]);p=ctr+d*(r_+o_);uu=(p[1]-ya)/(yb-ya);lift=.012*sm(-uu,-.16,.02) if z_<.0 else .006*sm(-uu,-.16,.02);heel=.008*sm(uu,.55,.9)*(z_>.005);SP_.append((p[0],p[1],z_+lift+heel));SC.append(RGB(250,251,253) if k else (blue if uu>.62 else RGB(38,41,48)))
for g in range(len(lv)-1):
    for k in range(K):a,b=g*K+k,g*K+(k+1)%K;ST+=[(a,b,b+K),(a,b+K,a+K)]
n0_=len(SP_);SP_.append((*ctr,-.016));SC.append(RGB(38,41,48));ST+=[(n0_,(k+1)%K,k) for k in range(K)]
SP_=np.array(SP_);SHOEP.append(('sole','shoe',SP_,ST,np.array(SC),shoew(SP_)))
for i,uy in enumerate(np.linspace(.30,.60,6)):      # laces
    yv=ya+uy*(yb-ya);xs=np.linspace(-.019,.019,7);pt=[];nr=[]
    for x_ in xs:
        xc=np.interp(uy,[0,1],[np.median(x[u<.2]),np.median(x[u>.8])]);h=st_.ray_cast(Vector((xc+x_,yv+(.004 if i%2 else -.004)*x_/.019,.2)),Vector((0,0,-1)))
        if h[0] is None:continue
        pt.append(np.array(h[0])+np.array(h[1])*.002);nr.append(np.array(h[1]))
    p,t_,_=ribbon(pt,np.full(len(pt),.0030),np.full(len(pt),.0022),np.array(nr),6);SHOEP.append(('lace','shoe',p,t_,RGB(245,247,250),shoew(p)))
# sock: shin surface offset
sf=[f for f in F['body'] if cen(f)[0]>0 and .06<cen(f)[2]<.172];ids=np.unique([i for f in sf for i in f]);p,t_,ww,nn=compact(V,tri(sf),WM,BNn);p=p+nn*.0042
p[:,2]=np.minimum(p[:,2],.166);fs_=[list(a) for a in t_];c=np.tile(RGB(244,246,249),(len(p),1));p,f_,ww,c=rim(p,fs_,ww,c,.0045);SHOEP.append(('sock','cloth',p,tri(f_),c,ww))
SWP=np.arange(len(BN));
for i,b in enumerate(BN):
    if b.endswith('.L'):SWP[i]=BI[b[:-1]+'R'];SWP[BI[b[:-1]+'R']]=i
STR='<path d="M0 0L14 0L34 40L20 40Z" fill="#"/><path d="M22 0L36 0L56 40L42 40Z" fill="#"/>'
_k=len(PARTS);logo(STR,.052/56,None,lambda u,v:((.5,ya+.50*(yb-ya)+u,.052+v),(-1,0,0)),(pp,tri(ff),SHW),'x',white=blue)
logo(STR,.052/56,None,lambda u,v:((.0,ya+.50*(yb-ya)+u,.052+v),(1,0,0)),(pp,tri(ff),SHW),'x',white=blue)
SHOEP+=[('stripe','print',p.P,p.T,p.col,p.w) for p in PARTS[_k:]];del PARTS[_k:]
for nme,mt,p,t_,c,ww in SHOEP:
    add(nme+'L',mt,p,t_,c,ww);add(nme+'R',mt,np.asarray(p)*[-1,1,1],np.asarray(t_)[:,::-1],c,np.asarray(ww)[:,SWP])
# watch on left forearm
fa=N(WR-EL);wc=WR-fa*.030;e1=N(n0-fa*(n0@fa));e2=np.cross(fa,e1);WP=[];WT=[];K=36
wb=one(1,'lowerarm02.L')[0]
rr=[]
for k in range(K):
    a=2*np.pi*k/K;d=-e1*np.cos(a)+e2*np.sin(a);r_=.03
    h=btree.ray_cast(Vector(wc),Vector(d),.08);r_=(np.array(h[0])-wc)@d if h[0] is not None else r_;rr.append(r_)
rr=np.array(rr);rr=(rr+np.roll(rr,1)+np.roll(rr,-1))/3
for k in range(K):
    a=2*np.pi*k/K;d=-e1*np.cos(a)+e2*np.sin(a)
    for ax_,o_ in((-.010,-.001),(-.010,.0035),(.010,.0035),(.010,-.001)):WP.append(wc+fa*ax_+d*(rr[k]+o_))
for k in range(K):
    for i in range(3):a,b=k*4+i,((k+1)%K)*4+i;WT+=[(a,b,b+1),(a,b+1,a+1)]
WP=np.array(WP);f=np.cross(WP[[t[1] for t in WT]]-WP[[t[0] for t in WT]],WP[[t[2] for t in WT]]-WP[[t[0] for t in WT]])
if (f[0]@(WP[WT[0][0]]-wc))<0 and 0:WT=[t[::-1] for t in WT]
add('watchBand','shoe',WP,[t for t in WT]+[t[::-1] for t in WT],RGB(26,27,32),one(len(WP),'lowerarm02.L'))
def box(c,ax,ay,az,hx,hy,hz,bev,col,mat,nm,bone):
    P=[];T=[];lv=[(-hz,0),(hz-bev,0),(hz,-bev)];M_=8*4
    for z_,o_ in lv:
        for q in range(4):
            sx,sy=[(1,1),(-1,1),(-1,-1),(1,-1)][q]
            for i in range(8):
                a=np.pi/2*q+np.pi/2*i/7;R_=.006;P.append(c+ax*(sx*(hx-R_)+np.cos(a)*(R_+o_))+ay*(sy*(hy-R_)+np.sin(a)*(R_+o_))+az*z_)
    for g in range(2):
        for k in range(M_):a,b=g*M_+k,g*M_+(k+1)%M_;T+=[(a,b,b+M_),(a,b+M_,a+M_)]
    P.append(c+az*hz);T+=[(len(P)-1,2*M_+k,2*M_+(k+1)%M_) for k in range(M_)];add(nm,mat,P,T,col,one(len(P),bone))
up_=-e1;tc=wc+up_*(rr[0]+.006);ex=fa;ey=np.cross(up_,ex)
box(tc,ex,ey,up_,.0165,.0190,.0055,.002,RGB(18,19,23),'gloss','watchCase','lowerarm02.L')
box(tc+up_*.0056,ex,ey,up_,.0120,.0145,.0004,.0002,RGB(40,120,255),'print','watchFace','lowerarm02.L')
# ---------------- AO bake
def orient_ok():pass
allP=np.concatenate([p.P for p in PARTS if p.name[:5] not in('glint',)]);o=0;aT=[]
for p in PARTS:
    if p.name[:5]=='glint':continue
    aT.append(p.T+o);o+=len(p.P)
tree=bvh(allP,np.concatenate(aT));dirs=[N(d) for d in np.random.default_rng(1).normal(size=(40,3))]
for p in PARTS:
    nn=getattr(p,'N',None);nn=normals(p.P,p.T[:len(p.T)//2] if 'Band' in p.name or 'lash' in p.name else p.T) if nn is None else nn;p.N=nn
    if p.mat in('unlit','print'):continue
    R=.05 if p.mat in('hair','gloss') or 'Head' in p.name else .09;occ=np.zeros(len(p.P))
    for i,(a,n_) in enumerate(zip(p.P,nn)):
        v=Vector(a+n_*.0015);s=0;tot=0
        for d in dirs:
            k=d@n_
            if k<0:d=-d;k=-k
            tot+=k;h=tree.ray_cast(v,Vector(d),R)
            if h[0] is not None:s+=k*(1-(h[3]/R)**.7*.9)
        occ[i]=s/max(tot,1e-6)
    if p.name in('shirt','shorts','skinBody'):
        Ec=np.unique(np.sort(np.concatenate([p.T[:,[0,1]],p.T[:,[1,2]],p.T[:,[2,0]]]),1),axis=0);dg_=np.maximum(np.bincount(Ec.ravel(),minlength=len(p.P)),1)[:,None];a_=np.zeros_like(p.P);np.add.at(a_,Ec[:,0],p.P[Ec[:,1]]);np.add.at(a_,Ec[:,1],p.P[Ec[:,0]]);el=np.linalg.norm(p.P[Ec[:,0]]-p.P[Ec[:,1]],axis=1).mean();cv=-((a_/dg_-p.P)*nn).sum(1)/el**2
        for _ in range(3):
            b_=np.zeros(len(cv));np.add.at(b_,Ec[:,0],cv[Ec[:,1]]);np.add.at(b_,Ec[:,1],cv[Ec[:,0]]);cv=.5*cv+.5*b_/dg_[:,0]
        p95=np.percentile(np.abs(cv),92);cv=np.clip(cv/p95,-1,1);p.col=p.col*(1+np.where(cv>0,(.55 if p.mat!='skin' else .05),(.42 if p.mat!='skin' else .12))*cv)[:,None];print(p.name,'curv',p95.round(1))
    p.occ=occ;f=1-np.clip(occ*{'skin':.75,'hair':.9,'gloss':.55}.get(p.mat,.8),0,.8)
    tint=np.array([1,.80,.72]) if p.mat=='skin' else np.array([1,1,1]);p.col=p.col*(f[:,None]**(1/ (.35+.65*tint)) if p.mat=='skin' else f[:,None])
print('tris',sum(len(p.T) for p in PARTS),'verts',sum(len(p.P) for p in PARTS));from collections import Counter
cn=Counter()
for p in PARTS:cn[p.name.rstrip('LR')]+=len(p.T)
print(cn)
import pickle;pickle.dump(dict(parts=[(p.name,p.mat,p.P,p.N,p.T,p.col,p.w,p.morph,getattr(p,'S',None)) for p in PARTS],BN=BN,EYE=EYE),open(os.path.join(tempfile.gettempdir(),'mbfit-char.pkl'),'wb'))
