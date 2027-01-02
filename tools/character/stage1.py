# MBFit karakteri: MakeHuman (CC0) gövde + prosedürel kıyafet/saç/ayakkabı -> parts listesi (numpy)
import os;os.environ['CHAR']='1'
import bpy,bmesh,sys,re,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
import body as B
from rig import *
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
rng=np.random.default_rng(7)
sm=lambda v,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(v,float)-a)/(b-a),0,1))
EXPR=dict(smile={'mouth-corner-puller':.90,'mouth-upward-retraction':.38,'eye-left-slit':.12,'eye-right-slit':.12},
          open={'mouth-open':.5},blinkL={'eye-left-closure':1.},blinkR={'eye-right-closure':1.},
          brows={k:.8 for k in('eyebrows-left-up','eyebrows-right-up')})
for k in list(EXPR['brows']):
    assert os.path.exists(B.D+f'targets/expression/units/caucasian/{k}.target'),sorted(os.listdir(B.D+'targets/expression/units/caucasian'))
EV={k:B.build(e)[0]-V for k,e in EXPR.items()}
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
ua=N(EL-SH);SL=SH+ua*(Lu*.56)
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
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cloth.py')).read())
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
grow=.030+.085*(1-sm(P[:,2],1.05,1.24))*(1-slv)+.050*slv-.030*chest
P=simulate(P,fc,w,pin,grow,frames=32,bend=3,tens=14)
SHIRT=(P.copy(),tri(fc),w.copy());SHIRTQ=(P.copy(),[list(f) for f in fc],w.copy())
# yaka: simulasyondan cikan boyun cizgisini izler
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
# ---------------- govdede kiyafet altinda kalan yerler
ct=[bvh(*SHIRT[:2]),bvh(P,tri(fc))];SHIRTQ_=SHIRTQ;hid=np.zeros(len(V),bool);used=np.unique([i for f in F['body'] for i in f])
VI=to_idle(V,WM);NI=normals(VI,BF);cti=[bvh(to_idle(SHIRT[0],SHIRT[2]),SHIRT[1]),bvh(to_idle(P,w),tri(fc))];poke=np.zeros(len(V))
for i in used:
    if V[i][2]<.55 or V[i][2]>1.50 or abs(V[i][0])>.60:continue
    p_,n_=Vector(VI[i]),Vector(NI[i])
    for t_ in cti:
        a=t_.ray_cast(p_-n_*.002,n_,.07);b_=t_.ray_cast(p_+n_*.002,-n_,.045)
        if a[0] is not None:hid[i]=True
        if b_[0] is not None:hid[i]=True;poke[i]=max(poke[i],b_[3]+.002)
def erode(h,it):
    E=nbrs(len(V),F['body'])
    for _ in range(it):b=~h;h=h.copy();h[E[b[E[:,1]],0]]=False;h[E[b[E[:,0]],1]]=False
    return h
h0_=hid.copy();hid=erode(hid,2);Vp=V-BNn*np.where(h0_,np.maximum(poke,.006),0)[:,None]
import pickle;pickle.dump(dict(V=Vp,V0=V,EV=EV,WM=WM,BN=BN,hid=hid,shirt=SHIRTQ,shorts=(P,fc,w),LR=LR,LT=LT,N=BNn),open('/tmp/st1.pkl','wb'));print('ASAMA1',hid.sum())
