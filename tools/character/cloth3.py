# Kiyafet acilimi ve dokulari: gercek kalip parcalari gibi UV, file orgu, cift dikis, kenar katlama
import bpy,bmesh,numpy as np,uvb,hair3 as HR
from collections import defaultdict
from scipy.spatial import cKDTree
st=HR.st
def unwrap(S,P,fc,lab):
    """lab: yuz etiketi; etiket sinirlari dikistir. -> uv (kose), fuv, dikis kenarlari"""
    me=bpy.data.meshes.new('u');me.from_pydata([tuple(p) for p in P],[],fc);o=bpy.data.objects.new('u',me);S.collection.objects.link(o);E=defaultdict(list)
    for i,p in enumerate(me.polygons):
        for k in p.edge_keys:E[k].append(i)
    seam=[]
    for e in me.edges:
        l=E[e.key]
        if len(l)==2 and lab[l[0]]!=lab[l[1]]:e.use_seam=True;seam.append(e.key)
    me.uv_layers.new(name='UVMap');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.004);bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT');q=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',q);uv=q.reshape(-1,2).astype(float);fuv=[];k=0
    for f in fc:fuv.append(list(range(k,k+len(f))));k+=len(f)
    bpy.data.objects.remove(o);return uv,fuv,seam
def orient(uv,fuv,fc,P,lab,rect):
    """her parcayi dikey (z yukari) cevir, metrik olcekle, rect listesine yerlestir"""
    uv=uv.copy();D={}
    for l in sorted(set(lab)):
        fi=[i for i in range(len(fc)) if lab[i]==l];u=np.concatenate([uv[fuv[i]] for i in fi]);p=np.concatenate([P[fc[i]] for i in fi]);ix=np.concatenate([fuv[i] for i in fi])
        A=np.c_[u-u.mean(0)];g=np.linalg.lstsq(A,p[:,2]-p[:,2].mean(),rcond=None)[0];an=np.arctan2(g[0],g[1]);R=np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]]);q=A@R.T;el=0;a3=0
        for i in fi:
            a,b=P[fc[i][1]]-P[fc[i][0]],P[fc[i][2]]-P[fc[i][0]];a3+=np.linalg.norm(np.cross(a,b))
            a,b=uv[fuv[i][1]]-uv[fuv[i][0]],uv[fuv[i][2]]-uv[fuv[i][0]];el+=abs(a[0]*b[1]-a[1]*b[0])
        q*=np.sqrt(a3/el);D[l]=(ix,q-q.min(0))
    return D
def pack(Ds,pad=.012):
    """raf yerlesimi; Ds: {(nesne,etiket):(ix,q)} -> olcek ve konum"""
    it=sorted(Ds.items(),key=lambda k:-np.ptp(k[1][1][:,1]));best=None
    for W in np.linspace(.6,2.2,60):
        x=y=h=0;pos={};ok=True
        for k,(ix,q) in it:
            w,hh=q.max(0)+pad
            if w>W:ok=False;break
            if x+w>W:x=0;y+=h;h=0
            pos[k]=(x+pad/2,y+pad/2);x+=w;h=max(h,hh)
        if ok and(best is None or max(W,y+h)<best[0]):best=(max(W,y+h),pos)
    return best
def sample_lines(P,keys,step=.0008):
    """kenar listesinden 3B ornek noktalari + yay uzunlugu (zincirlenmis)"""
    nb=defaultdict(list)
    for a,b in keys:nb[a].append(b);nb[b].append(a)
    P=P.copy()
    for _ in range(25):
        Q=P.copy()
        for v,n in nb.items():
            if len(n)==2:Q[v]=.5*P[v]+.25*(P[n[0]]+P[n[1]])
        P=Q
    seen=set();out=[];arc=[];L0=0
    ends=[v for v in nb if len(nb[v])!=2]+list(nb)
    for s in ends:
        for n in nb[s]:
            if (s,n) in seen:continue
            a,b=s,n
            while True:
                seen.add((a,b));seen.add((b,a));d=np.linalg.norm(P[b]-P[a]);m=max(2,int(d/step));t=np.linspace(0,1,m,endpoint=False)[:,None];out.append(P[a]+(P[b]-P[a])*t);arc.append(L0+t[:,0]*d);L0+=d;nx=[c for c in nb[b] if (b,c) not in seen]
                if not nx or len(nb[b])!=2:break
                a,b=b,nx[0]
    return np.concatenate(out),np.concatenate(arc)
def paint(A,ms,px,seamP,seamA,hemP,hemA,N,base,stripe=None):
    """A: piksel konumu+normal; px: metre/piksel -> albedo, purtukluluk, yukseklik"""
    yy,xx=np.nonzero(ms);P=A[yy,xx,:3];h=np.zeros(len(P));al=np.tile(base,(len(P),1)).astype(float);ro=np.full(len(P),.80)
    # performans orgusu: 2.6 mm petek (UV metrik)
    X=xx*px/.0026;Y=yy*px/.0026;cell=.5+.5*np.cos(2*np.pi*X)*np.cos(2*np.pi*Y/1.15);pit=st(cell,.62,.95);h-=.55*pit;al*=(1-.22*pit)[:,None]
    r=np.random.default_rng(3);mel=uvb.blur(r.random((N//4,N//4)).astype(np.float32),1.4);mel=(mel-mel.mean())/mel.std();mel=np.kron(mel,np.ones((4,4)))[yy,xx];al*=(1+.035*mel)[:,None]
    if stripe is not None:m,c=stripe(P,A[yy,xx,3:6]);al=al*(1-m[:,None])+np.array(c)*m[:,None]*(1-.18*pit)[:,None]
    def line(d,a,off,w=.00055,gap=.0034):
        q=np.exp(-((d-off)/w)**2);return q*(np.sin(2*np.pi*a/gap)>-.45),q
    for LP,LA,offs,groove in((seamP,seamA,(.0022,),True),(hemP,hemA,(.0165,.0195),False)):
        if LP is None:continue
        d,i=cKDTree(LP).query(P,distance_upper_bound=.03,workers=4);i=np.minimum(i,len(LP)-1);a=LA[i];ok=np.isfinite(d);d=np.where(ok,d,1)
        if groove:h-=1.6*np.exp(-(d/.0009)**2);al*=(1-.45*np.exp(-(d/.0010)**2))[:,None];h+=.5*np.exp(-((d-.0028)/.0022)**2)
        else:h+=.9*(d<.0205)*1.;al*=(1-.20*np.exp(-((d-.0212)/.0009)**2))[:,None]
        for o in offs:s,q=line(d,a,o);h+=1.5*s-.6*(q-s);al=al*(1-(.55*s)[:,None])+np.array([.16,.17,.20])*(.55*s)[:,None]
    O=lambda v,c=1:(lambda z:(z.__setitem__((yy,xx),v),z)[1])(np.zeros((N,N)+((3,) if np.ndim(v)==2 else ()),np.float32))
    return O(al),O(ro),O(h)
