# asm.py'deki ayni karakterden mobil model: seyreltilmis mesh, sac kartlari, tek dosyada dokular -> /tmp/mob0.pkl + dokular
import sys;from asm import *
import pickle
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
def bake(nm,sub,ratio=1.):
    """Blender'da alt bolme + seyreltme; (P,N,T,uv,w) doner. Dikislerde nokta bolunur"""
    P,fc,w,mt,uv,fu,_=PT[nm];o=bl.mesh('b',P,fc,uv,fu,None,sub);ids=list(o['ids']);ub=np.nonzero(w[ids].max(0)>0)[0]
    for b in ub:
        g=o.vertex_groups.new(name=str(b))
        for k,i in enumerate(ids):
            if w[i,b]>1e-4:g.add([k],float(w[i,b]),'REPLACE')
    if ratio<1:m=o.modifiers.new('d','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True
    r=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();n=len(r.vertices);a=np.empty(n*3,np.float32);r.vertices.foreach_get('co',a);X=a.reshape(-1,3).astype(float);W=np.zeros((n,len(BN)))
    for v in r.vertices:
        for g in v.groups:W[v.index,ub[g.group]]=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-9);a=np.empty(n*3,np.float32);r.vertices.foreach_get('normal',a);Nn=a.reshape(-1,3).astype(float);LV=np.empty(len(r.loops),int);r.loops.foreach_get('vertex_index',LV);T=[]
    for p in r.polygons:s=p.loop_start;T+=[(s,s+i,s+i+1) for i in range(1,p.loop_total-1)]
    T=np.array(T);U_=np.zeros((len(LV),2),np.float32)
    if uv is not None:r.uv_layers[0].data.foreach_get('uv',q:=np.empty(len(LV)*2,np.float32));U_=q.reshape(-1,2)
    key=np.c_[LV,np.round(U_*8192)].astype(int);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();T=inv[T];bpy.data.objects.remove(o);return X[LV[ix]],Nn[LV[ix]],T,U_[ix],W[LV[ix]],LV[ix]
L_=[]   # (ad, malzeme, P,N,T,uv,w,renk,morph,strand)
def add(nm,mt,P,Nn,T,uv,w,col=None,mo=None,sd=None):L_.append([nm,mt,np.asarray(P,float),np.asarray(Nn,float),np.asarray(T,int),np.asarray(uv,float),np.asarray(w,float),np.ones((len(P),3)) if col is None else np.asarray(col,float)*np.ones((len(P),3)),mo or {},sd])
P,Nn,T,uv,w,src_=bake('Govde',1)
fcB=PT['Govde'][1];MO={}
for k in mor:
    pt=list(PT['Govde']);pt[0]=VB+mor[k];PT['_m']=tuple(pt);o=bl.mesh('b',pt[0],fcB,sub=1);r=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();a=np.empty(len(r.vertices)*3,np.float32);r.vertices.foreach_get('co',a);MO[k]=a.reshape(-1,3).astype(float)[src_]-P;bpy.data.objects.remove(o)
# yuz disinda kucuk sapmalari at
for k in MO:MO[k]=np.where(np.linalg.norm(MO[k],axis=1,keepdims=True)>4e-5,MO[k],0)
add('Ten','skin',P,Nn,T,uv,w,mo=MO)
for nm,mt,sub,ra in(('shirt','cloth',0,.42),('shorts','cloth',0,.55)):X=bake(nm,sub,ra);add(nm,mt,X[0],X[1],X[2],X[3],X[4]);print(nm,len(X[2]))
SOLID=dict(kauBeyaz=((.80,.82,.85),'solid'),kauSiyah=((.020,.021,.026),'solid'),bagcik=((.76,.78,.82),'solid'),corap=((.80,.82,.85),'solid'),ribana=((.018,.019,.024),'solid'),saatKayis=((.014,.015,.018),'solid'),saatKasa=((.10,.105,.12),'gloss'),cam=((.004,.005,.008),'gloss'),dis=((.82,.79,.74),'gloss'),agiz=((.22,.05,.05),'solid'),logoW=(LG.WHITE,'solid'),logoB=(LG.BLUE,'solid'))
RAT={'midsole':.25,'outsole':.25,'collar':.3,'tongue':.2,'lace':.22,'upper':.28,'Corap':.3,'Yaka':.4,'SaatKayis':.4}
for nm in list(PT):
    if nm in('Govde','shirt','shorts','_m'):continue
    mt=PT[nm][3];ra=next((v for k,v in RAT.items() if k in nm),1.);sub=1 if PT[nm][6] and ra<1 else 0
    if 'upper' in nm:          # izgara duzenli seyrelir, doku kaymaz
        P,fc,w,m_,uv,fu,_=PT[nm];K0,R0=96,34;ks=list(range(0,96,2))+[96];rs=[0,2,4,7,10,13,16,19,22,25,28,31,33];f2=[];fu2=[]
        for a,b in zip(rs[:-1],rs[1:]):
            for c,e in zip(ks[:-1],ks[1:]):
                q=[(a,c),(a,e),(b,e),(b,c)];q=q if nm.endswith('_L') else q[::-1];f2.append([g*96+k%96 for g,k in q]);fu2.append([g*97+k for g,k in q])
        PT['_u']=(P,f2,w,m_,uv,fu2,0);X=bake('_u',0,1.)
    else:X=bake(nm,sub,ra)
    if mt=='goz':add(nm,'eye',*X[:5]);continue
    if mt=='saya':add(nm,'shoe',*X[:5]);continue
    c,g=SOLID[mt];mo_={}
    if nm in MORPHED:mo_={k:mor[k][np.array(sorted({i for f in PT[nm][1] for i in f}))][X[5]] for k in mor}
    add(nm,g,*X[:5],col=c,mo=mo_)
# ---- sac kartlari
def cards(G,GN,wd,K,col,roll=0.,arch=.35,seed=0,lift=0.):
    r=np.random.default_rng(seed);n=len(G);t=np.linspace(0,G.shape[1]-1,K);i=np.minimum(t.astype(int),G.shape[1]-2);f=(t-i)[None,:,None];Q=G[:,i]*(1-f)+G[:,i+1]*f;M=GN[:,i]*(1-f)+GN[:,i+1]*f;M/=np.linalg.norm(M,axis=2,keepdims=True);T=np.gradient(Q,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-12;S_=np.cross(M,T);S_/=np.linalg.norm(S_,axis=2,keepdims=True)+1e-12;U_=np.cross(T,S_)
    a=roll*np.ones((n,1,1));S2=S_*np.cos(a)+U_*np.sin(a);U2=U_*np.cos(a)-S_*np.sin(a);u=np.linspace(0,1,K);pr=np.interp(u,[0,.12,.6,1],[.75,1.,.90,.30])[None,:,None];P=[];Nn=[];UV=[];Sd=[];C=[];cv=r.integers(0,4,n)
    for v in(-1,0,1):
        P.append(Q+S2*(v*wd[:,None,None]*pr)+U2*((-arch*abs(v))*wd[:,None,None]*pr)+M*lift);q=M*1.+S2*.55*v;Nn.append(q/np.linalg.norm(q,axis=2,keepdims=True));UV.append(np.stack([np.repeat(((cv+.5+.47*v)/4)[:,None],K,1),np.tile(1-u,(n,1))],2));Sd.append(T);C.append(np.tile(u,(n,1)))
    st_=lambda X:np.stack(X,2).reshape(-1,X[0].shape[2] if X[0].ndim==3 else 1);o=np.arange(n)[:,None]*K*3;F_=[]
    for k in range(K-1):
        for v in(0,1):a_=k*3+v;F_+=[(a_,a_+1,a_+4),(a_,a_+4,a_+3)]
    F_=np.array(F_);T_=(o[:,:,None]+F_[None]).reshape(-1,3);tt=st_(C);P_=st_(P);nn=st_(Nn)
    ff=np.cross(P_[T_[:,1]]-P_[T_[:,0]],P_[T_[:,2]]-P_[T_[:,0]]);b=(ff*nn[T_[:,0]]).sum(1)<0;T_[b]=T_[b][:,::-1]
    tone=np.repeat(r.uniform(.78,1.22,n),K*3)[:,None];sh=(.62+.38*st(tt,.0,.45))*tone;return P_,nn,T_,st_(UV),np.clip(sh*np.ones(3),0,1.3)*col,st_(Sd)
CO=np.array([1,1,1.])
wd=.0052+.0030*Gw;
A=cards(G,GN,wd*1.25,9,CO,0,.30,1);add('Sac','hair',A[0],A[1],A[2],A[3],one(len(A[0]),'head'),A[4],sd=A[5])
q=Gw>.25;B_=cards(G[q]+0,GN[q],wd[q]*.95,9,CO*.92,.85,.2,2,-.0012);add('Sac2','hair',B_[0],B_[1],B_[2],B_[3],one(len(B_[0]),'head'),B_[4],sd=B_[5])
# ---- kisa teller: ince uclu seritler
def fur(nm,X,K,wid,col,I=None,Bw=None,seed=0,var=.35):
    r=np.random.default_rng(seed);n=len(X);t=np.linspace(0,X.shape[1]-1,K).round().astype(int);Q=X[:,t];T=np.gradient(Q,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-12;_,ni=sp.cKDTree(HPf).query(Q[:,0]);M=HNf[ni][:,None];S_=np.cross(M,T);S_/=np.linalg.norm(S_,axis=2,keepdims=True)+1e-12;pr=np.linspace(1,.15,K)[None,:,None]*wid
    P=np.stack([Q-S_*pr,Q+S_*pr],2).reshape(-1,3);nn=(M*.9+np.cross(T,S_)*-.0+T*.25);nn=np.repeat((nn/np.linalg.norm(nn,axis=2,keepdims=True))[:,:,None],2,2).reshape(-1,3);f=[]
    for k in range(K-1):a=2*k;f+=[(a,a+1,a+3),(a,a+3,a+2)]
    T_=(np.arange(n)[:,None,None]*2*K+np.array(f)[None]).reshape(-1,3);ff=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]);b=(ff*nn[T_[:,0]]).sum(1)<0;T_[b]=T_[b][:,::-1]
    c=np.array(col)*np.repeat(r.uniform(1-var,1+var*1.6,n),2*K)[:,None]*np.tile(np.repeat(np.linspace(.75,1.25,K),2),n)[:,None];mo_={}
    for k in mor:
        m=morphfine(k);dl=(m[HT[I]]*Bw[:,:,None]).sum(1) if I is not None else m[ni];mo_[k]=np.repeat(dl,2*K,0)
    add(nm,'fur',P,nn,T_,np.zeros((len(P),2)),one(len(P),'head'),c,mo_,np.repeat(T[:,:,None],2,2).reshape(-1,3))
import scipy.spatial as sp
r=np.random.default_rng(5);k=r.permutation(len(Xbe))[:3400];fur('Sakal',Xbe[k],3,.00036,(.020,.0100,.0060),I1[k],B1[k],1);fur('Kas',Xbr,3,.00024,(.0105,.0055,.0036),I2,B2,2);fur('Kirpik',Xla,4,.00020,(.004,.002,.0015),None,None,3)
k=r.permutation(len(Xb))[:2200];fur('SacDip',Xb[k],3,.00042,(.030,.0135,.0068),None,None,4)
# ---- ortam golgesi (nokta rengi)
AP=[];AT=[];o=0
for l in L_:
    if l[1]=='fur':continue
    AP.append(l[2]);AT.append(l[4]+o);o+=len(l[2])
tr=tree(np.concatenate(AP),np.concatenate(AT));D_=np.random.default_rng(1).normal(size=(22,3));D_/=np.linalg.norm(D_,axis=1,keepdims=True)
for l in L_:
    if l[1] in('fur','gloss') or l[0].startswith('Logo'):continue
    R=.055 if l[1]!='hair' else .030;occ=np.zeros(len(l[2]));dd=l[3]@D_.T;s=np.sign(dd)
    for i,(p,n) in enumerate(zip(l[2],l[3])):
        v=Vector(p+n*.0022);a=b=0.
        for j in range(len(D_)):
            k=dd[i,j]*s[i,j];b+=k;h=tr.ray_cast(v,Vector(D_[j]*s[i,j]),R)
            if h[0] is not None:a+=k*(1-h[3]/R*.85)
        occ[i]=a/b
    f=1-np.clip(occ*{'skin':.75,'hair':.95}.get(l[1],.8),0,.75);l[7]=l[7]*(f[:,None]**(np.array([.75,1.05,1.15]) if l[1]=='skin' else 1))
# ---- dokular
def save(a,n,q=88,size=None):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8));im=im.resize(size,Image.LANCZOS) if size else im
    im.save(f'{OUT}/{n}',**(dict(quality=q,subsampling=0) if n.endswith('jpg') else dict(optimize=True)))
for l in L_:
    if l[0].startswith('SaatHalka'):l[3]=-l[3];l[4]=l[4][:,::-1];l[2]=l[2]+l[3]*.0003   # yuzu disa bakar, camdan ayrilir
    if l[0]=='SaatKayis':l[2]=l[2]+l[3]*.0014   # seyreltilmis deri kayistan tasmasin
save(SKT[0],'skin.jpg',90,(2048,2048) if TN>=2048 else None);save(SKT[2],'skin_normal.jpg',88,(1024,1024));save(np.clip(CAL*1.0,0,1)**.86,'cloth.jpg',90,(1024,1024));save(CNR,'cloth_normal.jpg',88,(1024,1024));save(al,'shoe.jpg',90,(2048,256));save(uvb.normal(uvb.blur(hh.astype(np.float32),.8),1.1),'shoe_normal.jpg',86,(2048,256));save(EY.iris_tex(),'eye.jpg',90,(512,512))
W_,H_=1024,1024;r=np.random.default_rng(11);im=np.zeros((H_,W_,4),np.float32);y=np.linspace(0,1,H_);cw=W_//4;xx=np.arange(cw)
lum=np.zeros((H_,W_));alp=np.zeros((H_,W_))
for c in range(4):
    for s in range(95):
        x0=r.uniform(.05,.95);x1=.5+(x0-.5)*r.uniform(.15,.75)+r.normal(0,.05);L=r.uniform(.70,1.) if abs(x0-.5)<.3 else r.uniform(.5,.92);wb=r.uniform(.006,.013);br=r.uniform(.45,1.);ph=r.uniform(0,6.28);am=r.uniform(0,.018)
        t=np.clip(y/L,0,1);cx=(x0+(x1-x0)*st(t,.05,1.)+am*np.sin(t*7+ph))*cw;ww=wb*cw*(1-.75*t**2);d=np.abs(xx[None]-cx[:,None]);a=np.clip(ww[:,None]-d+.5,0,1)*(y<L)[:,None];sh=br*(1-.35*(d/np.maximum(ww[:,None],.1))**2);S_=slice(c*cw,(c+1)*cw);lum[:,S_]=lum[:,S_]*(1-a)+sh*a;alp[:,S_]=np.maximum(alp[:,S_],a)
base=np.array([.088,.042,.022]);col=np.clip(base*(.35+1.25*lum[...,None]),0,1)**(1/2.2);cov=alp[...,None]>.02;col=uvb.dilate(col.astype(np.float32),cov[...,0],40);col[~(col.sum(2)>0)]=(base*.6)**(1/2.2)
save(np.concatenate([col,alp[...,None]],2),'hair.png',size=(512,512))
pickle.dump(dict(parts=L_,BN=BN,EYE=EYE),open('/tmp/mob0.pkl','wb'));from collections import Counter;c=Counter()
for l in L_:c[l[1]]+=len(l[4])
print(c,'ucgen',sum(c.values()));print({f:os.path.getsize(OUT+'/'+f)//1024 for f in os.listdir(OUT)})
