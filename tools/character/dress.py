# /tmp/mob0.pkl (mobile.py) -> /tmp/mob.pkl (glb3.py) : kiyafet agirliklarini yumusat, kiyafet altinda kalan teni at (egzersizlerdeki genis acilar icin)
import pickle,sys,os,numpy as np,scipy.sparse as ss_,scipy.spatial as sp
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
src='/tmp/mob0.pkl'
d=pickle.load(open(src,'rb'));L=d['parts'];BN=d['BN'];g=lambda n:next(l for l in L if l[0]==n)
def weld(P):_,i,inv=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True,return_inverse=True);return i,inv.ravel()
def graph(T,n):
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);e=e[e[:,0]!=e[:,1]];A=ss_.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();A=((A+A.T)>0).astype(float);return A
ITS=dict(shirt=int(os.environ.get('SI',45)),shorts=int(os.environ.get('HI',45)));hemP=[]
for nm in('shirt','shorts'):
    l=g(nm);P,T,w=l[2],l[4],l[6];i,inv=weld(P);Q=P[i];t=inv[T];n=len(i);A=graph(t,n)
    # acik kenarlar (paca, kol, yaka, bel)
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);b=np.unique(u[c==1]);hemP.append((nm,Q[b]))
    # kenar uzunluguyla agirlikli yumusatma: dikis/seyreltme yogunlugundan bagimsiz
    C=A.tocoo();ln=np.linalg.norm(Q[C.row]-Q[C.col],axis=1);S=ss_.csr_matrix((ln**0,(C.row,C.col)),(n,n));S=ss_.diags(1/np.asarray(S.sum(1)).ravel())@S
    W=w[i].copy();W0=W.copy();isb=np.zeros(n,bool);isb[b]=True
    # kol altinda ust uste binen kumas kivrimlarini ac: kenar kendi boyunca, ic bolge cevresiyle yumusar
    if nm=='shirt':
        bb=u[c==1];Ab=ss_.coo_matrix((np.ones(len(bb)),(bb[:,0],bb[:,1])),(n,n)).tocsr();Ab=((Ab+Ab.T)>0).astype(float);K_=ss_.diags(np.where(isb,0,1))@S+ss_.diags(np.where(isb,1/np.maximum(np.asarray(Ab.sum(1)).ravel(),1),0))@Ab
        ax=np.abs(Q[:,0]);m=np.clip((ax-.155)/.03,0,1)*np.clip((Q[:,2]-1.10)/.04,0,1);print('kol',m.sum(),Q[isb&(ax>.2)].min(0).round(3),Q[isb&(ax>.2)].max(0).round(3));X=Q.copy()
        for _ in range(int(os.environ.get('FI',14))):X=X+.6*(K_@X-X);X=X-.0*(K_@X-X)
        dq=np.linalg.norm(X-Q,axis=1);f=m*np.clip((dq-.004)/.006,0,1)
        for _ in range(4):f=np.maximum(f,.9*(S@f))
        Q=Q*(1-f[:,None])+X*f[:,None];l[2]=l[2]+(Q-P[i])[inv]
        t3=Q[t];fn=np.cross(t3[:,1]-t3[:,0],t3[:,2]-t3[:,0]);nv=np.zeros((n,3));[np.add.at(nv,t[:,k],fn) for k in range(3)];nv/=np.linalg.norm(nv,axis=1,keepdims=True)+1e-12;h=f[inv][:,None];l[3]=l[3]*(1-h)+nv[inv]*h;l[3]/=np.linalg.norm(l[3],axis=1,keepdims=True)
    for _ in range(ITS[nm]):W=.5*W+.5*(S@W)
    z=Q[:,2];k=np.clip((z-1.0)/.06,0,1) if nm=='shirt' else np.clip((.93-z)/.06,0,1);W=W0*(1-k[:,None])+W*k[:,None];W/=W.sum(1,keepdims=True);l[6]=W[inv];print(nm,n,'ort kenar',ln.mean().round(4),'acik',len(b))
sh=g('shirt');tr=sp.cKDTree(sh[2])
print([l[0] for l in L])
for l in L:
    if l[0].startswith(('logo','Logo','LogoW')) :
        for nm in('shirt','shorts'):
            pass
        D=[BVHTree.FromPolygons([Vector(p) for p in g(n)[2]],[tuple(map(int,t)) for t in g(n)[4]]) for n in('shirt','shorts')];N_=[[D[k].find_nearest(Vector(p)) for p in l[2]] for k in(0,1)];k=int(np.mean([q[3] for q in N_[0]])>np.mean([q[3] for q in N_[1]]));G=g(('shirt','shorts')[k]);tt=G[4][[q[2] for q in N_[k]]];p0=np.array([q[0] for q in N_[k]]);A_,B_,C_=(G[2][tt[:,j]] for j in range(3));v0,v1,v2=B_-A_,C_-A_,p0-A_;d00,d01,d11,d20,d21=[(x*y).sum(1) for x,y in((v0,v0),(v0,v1),(v1,v1),(v2,v0),(v2,v1))];dn=d00*d11-d01**2+1e-18;bv_=(d11*d20-d01*d21)/dn;bw=(d00*d21-d01*d20)/dn;l[6]=(1-bv_-bw)[:,None]*G[6][tt[:,0]]+bv_[:,None]*G[6][tt[:,1]]+bw[:,None]*G[6][tt[:,2]];l[2]=l[2]+l[3]*.0022
# ten: disa dogru isin kiyafete carpiyorsa gizlidir; acik kenarlara 3 cm'den yakin olan kalir
s=g('Ten');P,Nn,T=s[2],s[3],s[4];cP=np.concatenate([g('shirt')[2],g('shorts')[2]]);cT=np.concatenate([g('shirt')[4],g('shorts')[4]+len(g('shirt')[2])]);bv=BVHTree.FromPolygons([Vector(p) for p in cP],[tuple(map(int,t)) for t in cT]);hid=np.zeros(len(P),bool);cd,_=sp.cKDTree(cP).query(P)
for i in np.nonzero(cd<.07)[0]:
    for o in(1,-1):
        h=bv.ray_cast(Vector(P[i]-o*0*Nn[i]),Vector(o*Nn[i]),.07 if o>0 else .012)
        if h[0] is not None:hid[i]=True;break
H=np.concatenate([p for n,p in hemP if n=='shirt'][:1]);hz=H[:,2];zb=hz.min()+.05   # gomlek etegi sortun ustunde: orada ten zaten sortla kapali
HS=next(p for n,p in hemP if n=='shorts');vis=np.concatenate([H[H[:,2]>zb],HS[HS[:,2]<np.median(HS[:,2])+.0 if False else HS[:,2]<HS[:,2].max()-.10]])
slv=np.abs(vis[:,0])>.17;slv&=vis[:,2]>1.1;dv,_=sp.cKDTree(vis).query(P);d2,_=sp.cKDTree(vis[~slv]).query(P);kol=s[6][:,[i for i,b in enumerate(BN) if b.startswith(('upperarm','lowerarm'))]].sum(1);dv=np.where(kol<.5,d2,dv);SH_,EL_=np.array(d.get('SH',[.1936,.0,1.40])),None
import os as _o;_o.environ['CHAR']='1'
from rig2 import SH,EL
M_=P*[1,1,1];M_=np.c_[np.abs(P[:,0]),P[:,1:]];ax_=(EL-SH)/np.linalg.norm(EL-SH);pr=(M_-SH)@ax_;V_=vis[slv];hp=np.median((np.c_[np.abs(V_[:,0]),V_[:,1:]]-SH)@ax_);print('kol agzi',hp)
hid|=(cd<.05)&np.where(kol<.5,(P[:,2]>1.0)&(P[:,2]<1.38),(pr<hp-.02)&(P[:,2]>1.1))
rim=np.where((kol<.5)&(P[:,2]>1.3),.022,.011);hid0=hid.copy();hid&=dv>rim;keep=~hid[T].all(1);T=T[keep];u,inv=np.unique(T,return_inverse=True);T=inv.reshape(-1,3);print('ten ucgen',len(s[4]),'->',len(T))
P=P.copy();q=np.clip((dv-.001)/.008,0,1)*hid0*np.where(P[:,2]>1.3,.009,.006);P-=Nn*q[:,None];s[2]=P
for k in(2,3,5,6,7):s[k]=s[k][u]
s[4]=T;s[8]={k:v[u] for k,v in s[8].items()};s[9]=None if s[9] is None else s[9][u]
pickle.dump(d,open('/tmp/mob.pkl','wb'))
