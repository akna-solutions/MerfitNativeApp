# Karakterin Blender'da kurulumu: gövde+kiyafet+ayakkabi+sac, PBR malzemeler, poz ve studyo renderi
import sys,os,pickle,math,time;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
os.environ['CHAR']='1'
import numpy as np,bl,base3 as B,hair3 as HR,skin3 as SK,cloth3 as C3,shoe3 as SH3,logo3 as LG,eyes3 as EY,uvb,bpy,hashlib
from PIL import Image
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bl.reset();st=HR.st;big=B.big
d=pickle.load(open('/tmp/st1.pkl','rb'));V,V0,WM,BN,EV=d['V'],d['V0'],d['WM'],d['BN'],d['EV'];_,F,U,FU=B.load();BI={b:i for i,b in enumerate(BN)}
VB=big(V);VB0=big(V0);mor={k:(big(V0+e)-VB0) for k,e in EV.items()}
one=lambda n,b:np.eye(len(BN))[np.full(n,BI[b])]
def cached(tag,key,fn):
    f=f'/tmp/c3_{tag}_{hashlib.md5(repr(key).encode()).hexdigest()[:10]}.npz'
    if os.path.exists(f):z=np.load(f,allow_pickle=True);return [z[k] for k in sorted(z.files)]
    r=fn();np.savez(f,**{f'a{i:02d}':a for i,a in enumerate(r)});return r
src=lambda *n:hashlib.md5(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),a),'rb').read() for a in n)).hexdigest()
tri=lambda fc:np.array([(f[0],f[i],f[i+1]) for f in fc for i in range(1,len(f)-1)])
tree=lambda P,T:BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in T])
def fine(P,fc,lv=2):
    o=bl.mesh('tmp',P,fc,sub=lv);r=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();a=np.empty(len(r.vertices)*3,np.float32);r.vertices.foreach_get('co',a);T=[]
    for p in r.polygons:v=list(p.vertices);T+=[(v[0],v[i],v[i+1]) for i in range(1,len(v)-1)]
    bpy.data.objects.remove(o);return a.reshape(-1,3).astype(float),np.array(T)
# ---- bas (sac ve kil icin ince yuzey)
hf=[f for f in F['body'] if V0[f][:,2].mean()>1.40 and abs(V0[f][:,0].mean())<.16]
def hair_():
    P,T=fine(VB0,hf);h=HR.Head(P,T);mk=HR.masks(h);G,GN,w,L,g,X=HR.scalp_hair(h,mk);bb=HR.baby(h,mk);be,I1,B1=HR.beard(h,mk);br,I2,B2=HR.brows(h);la=HR.lashes(VB0,F);return [P,T,X,bb,be,I1,B1,br,I2,B2,la,G,GN,w,g,h.N]
HK_=src('hair3.py','base3.py');HPf,HT,Xh,Xb,Xbe,I1,B1,Xbr,I2,B2,Xla,G,GN,Gw,Gg,HNf=cached('hair',HK_,hair_)
mfine={}
def morphfine(k):
    if k not in mfine:mfine[k]=cached('mf'+k,(HK_,k),lambda:[fine(VB0+mor[k],hf)[0]-HPf])[0]
    return mfine[k]
# ---- ten
def skin_(N):
    fc,fu=F['body'],FU['body'];P,T=fine(VB0,fc,1);h=HR.Head(P,T);mk=HR.masks(h)
    o=bl.mesh('tmp',VB0,fc,U,fu,sub=1);r=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();q=np.empty(len(r.loops)*2,np.float32);r.uv_layers[0].data.foreach_get('uv',q);LV=np.empty(len(r.loops),int);r.loops.foreach_get('vertex_index',LV);LT=[]
    for p in r.polygons:a=p.loop_start;LT+=[(a,a+i,a+i+1) for i in range(1,p.loop_total-1)]
    bpy.data.objects.remove(o);mc=np.stack([mk['beard'],mk['scalp'],mk['lip']],1);al,ro,nr,ms,_=SK.build(P[LV],h.N[LV],q.reshape(-1,2),np.array(LT),mc[LV],N);al=uvb.dilate(al.astype(np.float32),ms,6);return [al.astype(np.float32),ro.astype(np.float32),nr.astype(np.float32)]
TN=int(os.environ.get('TEX','2048'));SKT=cached('skin',(HK_,src('skin3.py','uvb.py'),TN),lambda:skin_(TN))
def pbr(name,al,ro,nr,nk=1.,**k):
    m=bl.M(name);t=m.tex(bl.img(np.clip(al,0,1),name+'_albedo'));m.l(t.outputs[0],m.b.inputs['Base Color'])
    if ro is not None:t=m.tex(bl.img(np.repeat(np.clip(ro,0,1)[...,None],3,2),name+'_rough',True));m.l(t.outputs[0],m.b.inputs['Roughness'])
    if nr is not None:t=m.tex(bl.img(nr,name+'_normal',True));q=m.n('ShaderNodeNormalMap');q.inputs['Strength'].default_value=nk;m.l(t.outputs[0],q.inputs['Color']);m.l(q.outputs[0],m.b.inputs['Normal'])
    return m.set(**k)
MAT=dict(skin=pbr('ten',*SKT,Subsurface_Weight=.14,Subsurface_Radius=(.012,.0042,.002),Subsurface_Scale=1.).m)
# ---- kiyafet
def lab_shirt(P,fc):
    import rig as R
    c=np.array([P[f].mean(0) for f in fc]);ua=(R.EL-R.SH)/np.linalg.norm(R.EL-R.SH);q=(c*[1,1,1]);q[:,0]=np.abs(q[:,0]);s=(q-R.SH)@ua;n=np.array([np.cross(P[f[2]]-P[f[0]],P[f[3%len(f)]]-P[f[1]]) for f in fc])
    arm=(s>.005+.25*(R.SH[2]-.03-q[:,2])*(q[:,2]<R.SH[2]-.03))&(q[:,0]>.165);e1=np.cross(ua,[0,1,0]);e1/=np.linalg.norm(e1);r=q-R.SH-np.outer(s,ua);a=np.degrees(np.arctan2(r@e1,-r[:,1]))  # kol cevresi acisi
    side=c[:,1]>-.030+.0*c[:,2];return np.where(arm,np.where(c[:,0]>0,2,4)+(r[:,1]>.0),side.astype(int))
def lab_shorts(P,fc):
    c=np.array([P[f].mean(0) for f in fc]);return (c[:,0]>0)*2+(c[:,1]>-.012)*1
def garments(N):
    out=[];Ds={};info={}
    for nm,L_ in(('shirt',lab_shirt),('shorts',lab_shorts)):
        P,fc,w=d[nm];lab=L_(P,fc)
        for _ in range(4):        # etiket sinirini temizle
            E={};nbf=[[] for _ in fc]
            for i,f in enumerate(fc):
                for k in range(len(f)):
                    e=tuple(sorted((f[k],f[(k+1)%len(f)])))
                    if e in E:nbf[i].append(E[e]);nbf[E[e]].append(i)
                    else:E[e]=i
            lab=np.array([max(set(q:=[lab[j] for j in nbf[i]]+[lab[i]]),key=lambda v:(q.count(v),v==lab[i])) for i in range(len(fc))])
        uv,fuv,seam=C3.unwrap(S,P,fc,lab);D=C3.orient(uv,fuv,fc,P,lab,None);info[nm]=(uv,fuv,seam,lab)
        for l,v in D.items():Ds[(nm,l)]=v
    sc,pos=C3.pack(Ds);print('kumas olcek m',sc)
    for nm in info:
        uv,fuv,seam,lab=info[nm];uv=uv.copy()
        for l in set(lab):ix,q=Ds[(nm,l)];uv[ix]=(q+np.array(pos[(nm,l)]))/sc
        info[nm]=(uv,fuv,seam,lab)
    px=sc/N;AL=np.zeros((N,N,3),np.float32);RO=np.ones((N,N),np.float32)*.8;H=np.zeros((N,N),np.float32);M_=np.zeros((N,N),bool)
    for nm in info:
        P,fc,w=d[nm];uv,fuv,seam,lab=info[nm];T=tri(fuv);Pc=np.concatenate([P[f] for f in fc]);h=HR.Head(P,tri(fc));Nc=np.concatenate([h.N[f] for f in fc]);A,ms=uvb.raster(uv,T,np.c_[Pc,Nc],N)
        cnt={};
        for f in fc:
            for k in range(len(f)):e=tuple(sorted((f[k],f[(k+1)%len(f)])));cnt[e]=cnt.get(e,0)+1
        hem=[e for e,c in cnt.items() if c==1 and not(nm=='shorts' and P[e[0]][2]>.9) and not(nm=='shirt' and P[e[0]][2]>1.36 and abs(P[e[0]][0])<.11)];sP,sA=C3.sample_lines(P,seam);hP,hA=C3.sample_lines(P,hem)
        if nm=='shorts':
            def stripe(Q,n):
                x=np.abs(Q[:,0]);z=Q[:,2];hm=P[[a for e in hem for a in e]];tz=np.interp(x,[.05,.13,.20],[hm[:,2].min()]*3);yy=Q[:,1]+.012;e=.0009;g=lambda v:st(v,-e,e)
                side=g(.0115+.030*st(.80-z,0,.14)-np.abs(yy+.012*st(.80-z,0,.14)))*(x>.085)*g(.985-z);return side,(.020,.145,.80)
            base=(.0165,.0175,.0225)
        else:
            def stripe(Q,n):return np.zeros(len(Q)),(0,0,0)
            base=(.0150,.0160,.0200)
        al,ro,hh=C3.paint(A,ms,px,sP,sA,hP,hA,N,np.array(base)**(1/2.2),(lambda Q,n,f=stripe:(f(Q,n)[0],np.array(f(Q,n)[1])**(1/2.2))));AL[ms]=al[ms];RO[ms]=ro[ms];H[ms]=hh[ms];M_|=ms
    nr=uvb.normal(uvb.blur(H,.6),.00042/px*1.0);AL=uvb.dilate(AL,M_,6);return [AL,RO,nr.astype(np.float32),info['shirt'][0],np.array(info['shirt'][1]+[[0]],dtype=object),info['shorts'][0],np.array(info['shorts'][1]+[[0]],dtype=object),np.array(sc)]
CAL,CRO,CNR,uS,fS,uP,fP,CSC=cached('cloth',(src('cloth3.py','uvb.py'),hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'asm.py')).read().split('def garments')[1].split('CAL,')[0].encode()).hexdigest(),hashlib.md5(open('/tmp/st1.pkl','rb').read()).hexdigest(),TN*2),lambda:garments(TN*2))
MAT['cloth']=pbr('kumas',CAL,CRO,CNR,1.,Sheen_Weight=.18,Sheen_Roughness=.45,Specular_IOR_Level=.35).m
for n,c,r,mt in(('logoW',LG.WHITE,.42,0),('logoB',LG.BLUE,.42,0),('kauBeyaz',(.80,.82,.85),.5,0),('kauSiyah',(.020,.021,.026),.6,0),('bagcik',(.76,.78,.82),.8,0),('corap',(.80,.82,.85),.9,0),('saatKayis',(.014,.015,.018),.55,0),('saatKasa',(.10,.105,.12),.25,1.),('cam',(.004,.005,.008),.05,0),('dis',(.82,.79,.74),.25,0),('agiz',(.22,.05,.05),.4,0)):
    m=bl.M(n);m.set(Base_Color=(*c,1),Roughness=r,Metallic=float(mt));MAT[n]=m.m
al,ro,hh=cached('shoe',src('shoe3.py','uvb.py'),lambda:list(SH3.tex()));MAT['saya']=pbr('saya',al,ro,uvb.normal(uvb.blur(hh.astype(np.float32),.8),1.1)).m
em=bl.M('goz');t=em.tex(bl.img(EY.iris_tex(),'iris'));em.l(t.outputs[0],em.b.inputs['Base Color']);em.set(Roughness=.07,Coat_Weight=1.,Coat_Roughness=.02,Subsurface_Weight=.04,Subsurface_Radius=(.004,.002,.001));MAT['goz']=em.m
MAT['sac']=HR.hairmat(bl,'sac',(.026,.0112,.0054));MAT['sakal']=HR.hairmat(bl,'sakal',(.013,.006,.0034),.62,.7);MAT['kas']=HR.hairmat(bl,'kas',(.0085,.0042,.0027));MAT['kirpik']=HR.hairmat(bl,'kirpik',(.004,.002,.0015))
# ---- parcalar: ad -> (P, yuzler, agirlik, malzeme, uv, fuv, alt bolme)
PT={};hid=d['hid']
kp=[k for k,f in enumerate(F['body']) if not all(hid[i] for i in f) and not (V0[f][:,2].max()<.112)]
PT['Govde']=(VB,[F['body'][k] for k in kp],WM,'skin',U,[FU['body'][k] for k in kp],2)
for nm,uv,fu in(('shirt',uS,fS),('shorts',uP,fP)):P,fc,w=d[nm];PT[nm]=(big(P),fc,w,'cloth',uv,[list(f) for f in fu[:-1]],1)
def rimtube(P,fc,w,pick,r,off,name,mat):
    """yaka biyesi: kenar boyunca yuvarlak serit"""
    c={}
    for f in fc:
        for k in range(len(f)):e=(f[k],f[(k+1)%len(f)]);c[e]=1
    nx={a:b for a,b in c if (b,a) not in c};ls=[]
    while nx:
        a,b=nx.popitem();l=[a]
        while b in nx:l.append(b);b=nx.pop(b)
        ls.append(l)
    for l in ls:
        q=P[l].copy()
        if not pick(q.mean(0),np.ptp(q,0)):continue
        h=HR.Head(P,tri(fc));n=h.N[l]
        for _ in range(14):q=.5*q+.25*np.roll(q,1,0)+.25*np.roll(q,-1,0);n=.5*n+.25*np.roll(n,1,0)+.25*np.roll(n,-1,0)
        n/=np.linalg.norm(n,axis=1,keepdims=True);T=np.roll(q,-1,0)-np.roll(q,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True);s=np.cross(n,T);s*=np.sign((s*(q-P.mean(0))).sum(1).mean())*1.;s/=np.linalg.norm(s,axis=1,keepdims=True);X=[];f=[];m=8;K=len(l)
        for k in range(m):a=2*np.pi*k/m;X.append(q+s*(np.cos(a)*r[0]+off)[...,None] if 0 else q+s*(np.cos(a)*r[0]+off)+n*(np.sin(a)*r[1]))
        for g in range(m):
            for k in range(K):f.append([g*K+k,g*K+(k+1)%K,((g+1)%m)*K+(k+1)%K,((g+1)%m)*K+k])
        PT[name]=(np.concatenate(X),f,np.concatenate([w[l]]*m),mat,None,None,1)
m=bl.M('ribana');m.set(Base_Color=(.018,.019,.024,1),Roughness=.85,Sheen_Weight=.15);MAT['ribana']=m.m
P,fc,w=d['shirt'];rimtube(big(P),fc,w,lambda m,e:m[2]>1.36 and abs(m[0])<.05,(.0085,.0030),-.0010,'Yaka','ribana')
# logolar
sT=tree(big(d['shirt'][0]),tri(d['shirt'][1]));pT=tree(d['shorts'][0],tri(d['shorts'][1]))
def put(nm,shapes,width,proj,gn,tr):
    G={}
    for P,T,n,c in LG.decal(shapes,width,proj,tr):G.setdefault('logoW' if c==LG.WHITE else 'logoB',[]).append((P,T))
    for mt,L_ in G.items():
        o=0;X=[];f=[]
        for P,T in L_:X.append(P);f+=[[int(a)+o for a in t] for t in T];o+=len(P)
        X=np.concatenate(X);gP,gf,gw=d[gn];gT=tri(gf);h=HR.Head(big(gP),gT);h.near(X);w=(gw[gT[h.I]]*h.W[:,:,None]).sum(1);PT[nm+mt[-1]]=(X,f,w,mt,None,None,0)
put('LogoGogus',LG.word(),.150,lambda u,v:((u,-.5,1.318+v),(0,1,0)),'shirt',sT);put('LogoSirt',LG.word(),.120,lambda u,v:((-u,.5,1.375+v),(0,-1,0)),'shirt',sT);put('LogoSort',LG.mono(),.040,lambda u,v:((.125+u,-.5,.735+v),(0,1,0)),'shorts',pT)
# ayakkabi + corap
import rig as RG
SHO=SH3.build(V0);BALL,AN=RG.BALL,RG.AN
def shoew(P):
    w=np.zeros((len(P),len(BN)));a=st(-P[:,1],-BALL[1]-.025,-BALL[1]+.025);k=np.clip((P[:,2]-.085)/.07,0,.5)*(1-a);w[:,BI['toe.L']]=a;w[:,BI['shin.L']]=k;w[:,BI['foot.L']]=1-a-k;return w
SWP=np.arange(len(BN))
for i,b in enumerate(BN):
    if b.endswith('.L'):SWP[i]=BI[b[:-1]+'R'];SWP[BI[b[:-1]+'R']]=i
MI=np.array([-1,1,1.])
def both(nm,P,fc,w,mt,uv=None,fu=None,sub=1):
    PT[nm+'_L']=(P,fc,w,mt,uv,fu,sub);PT[nm+'_R']=(P*MI,[f[::-1] for f in fc],w[:,SWP],mt,uv,[f[::-1] for f in fu] if fu else None,sub)
for n,mt in(('upper','saya'),('midsole','kauBeyaz'),('outsole','kauSiyah'),('collar','ribana'),('tongue','ribana'),('lace','bagcik')):
    v=SHO[n];both('Ayakkabi_'+n,v[0],v[1],shoew(v[0]),mt,v[2] if n=='upper' else None,v[3] if n=='upper' else None,0 if n=='lace' else 1)
SOCK=.158;h=HR.Head(V0,tri(F['body']));K=40;rows=[];a=np.linspace(0,2*np.pi,K,endpoint=False);ctr=lambda z:AN+(RG.KN-AN)*((z-AN[2])/(RG.KN[2]-AN[2]))
for z in np.linspace(.083,SOCK,12):
    c=ctr(z);R=[]
    for b in a:
        v=Vector((math.cos(b),math.sin(b),0));q=h.tree.ray_cast(Vector(c),v,.12);R.append(q[3] if q[0] is not None else .045)
    R=np.array(R);R=(R+np.roll(R,1)+np.roll(R,-1))/3;rib=.0042+.0007*np.cos(b*0+a*20*1.0)*0;rows.append(np.c_[c[0]+np.cos(a)*(R+rib),c[1]+np.sin(a)*(R+rib),np.full(K,z)])
r=rows[-1].copy();r[:,:2]=(r[:,:2]-ctr(SOCK)[:2])*.94+ctr(SOCK)[:2];rows.append(r+[0,0,.0006]);rows.append(r-[0,0,.010]);f=[[g*K+k,g*K+(k+1)%K,(g+1)*K+(k+1)%K,(g+1)*K+k] for g in range(len(rows)-1) for k in range(K)];P=np.concatenate(rows);h.near(P);_t=h.T[h.I];w=(WM[_t]*h.W[:,:,None]).sum(1);both('Corap',P,f,w,'corap')
# saat (sol bilek)
fa=RG.N(RG.WR-RG.EL);wc=RG.WR-fa*.030;e1=RG.N(RG.n0-fa*(RG.n0@fa));e2=np.cross(fa,e1);K=40;rr=[]
for k in range(K):
    a_=2*np.pi*k/K;v=-e1*np.cos(a_)+e2*np.sin(a_);q=h.tree.ray_cast(Vector(wc),Vector(v),.08);rr.append(q[3] if q[0] is not None else .03)
rr=np.array(rr)
for _ in range(4):rr=.5*rr+.25*np.roll(rr,1)+.25*np.roll(rr,-1)
X=[];f=[];pr=[(-.0105,.0004),(-.0112,.0020),(-.0095,.0036),(0,.0040),(.0095,.0036),(.0112,.0020),(.0105,.0004)];m=len(pr)
for k in range(K):a_=2*np.pi*k/K;v=-e1*np.cos(a_)+e2*np.sin(a_);X+=[wc+fa*x+v*(rr[k]+y) for x,y in pr]
for k in range(K):
    for i in range(m):a_,b_=k*m+i,((k+1)%K)*m+i;j=(i+1)%m;f.append([a_,b_,((k+1)%K)*m+j,k*m+j])
WB='lowerarm02.L';PT['SaatKayis']=(np.array(X),f,one(len(X),WB),'saatKayis',None,None,1)
def slab(c,ax,ay,az,hx,hy,lv,rd,nm,mt):
    X=[];f=[];n=32
    for z,o in lv:
        for k in range(n):
            a_=2*np.pi*(k+.5)/n;sx,sy=np.sign(np.cos(a_)),np.sign(np.sin(a_));X.append(c+ax*(sx*(hx-rd)+np.cos(a_)*(rd+o))+ay*(sy*(hy-rd)+np.sin(a_)*(rd+o))+az*z)
    for g in range(len(lv)-1):
        for k in range(n):b=(k+1)%n;f.append([g*n+k,g*n+b,(g+1)*n+b,(g+1)*n+k])
    X.append(c+az*lv[-1][0]);o=(len(lv)-1)*n;f+=[[o+k,o+(k+1)%n,len(X)-1] for k in range(n)];PT[nm]=(np.array(X),f,one(len(X),WB),mt,None,None,0)
up=-e1;tc=wc+up*(rr[0]+.0030);ay=np.cross(up,fa);slab(tc,fa,ay,up,.0165,.0195,[(-.004,-.002),(-.002,0),(.0045,0),(.0062,-.0012),(.0066,-.0030)],.0065,'SaatKasa','saatKasa');slab(tc,fa,ay,up,.0150,.0180,[(.0060,-.0006),(.0070,-.0008),(.0076,-.0016),(.00785,-.0026),(.0079,-.0050)],.0060,'SaatCam','cam')
def halka(r0,r1,a0,a1,nm,mt):
    n=40;X=[];f=[]
    for k in range(n+1):
        b=a0+(a1-a0)*k/n
        for r in(r0,r1):X.append(tc+up*.0081+fa*math.sin(b)*r+ay*math.cos(b)*r)
    f=[[2*k,2*k+1,2*k+3,2*k+2] for k in range(n)];PT[nm]=(np.array(X),f,one(len(X),WB),mt,None,None,0)
halka(.0078,.0098,0,5.2,'SaatHalka1','logoB');halka(.0052,.0068,0,4.1,'SaatHalka2','logoW')
EYE={}
for s_,g in(('L','helper-l-eye'),('R','helper-r-eye')):
    i=np.unique(np.concatenate(F[g]));c=(VB0[i].max(0)+VB0[i].min(0))/2;r=np.ptp(VB0[i][:,0])/2;p,f,u=EY.eye_mesh(c,r*.985);EYE[s_]=c;PT['Goz_'+s_]=(p,f,one(len(p),'eye.'+s_),'goz',u,f,0)
for n,g in(('DisUst','helper-upper-teeth'),('DisAlt','helper-lower-teeth'),('Dil','helper-tongue')):
    if g in F:PT[n]=(VB0,F[g],one(len(VB0),'head'),'dis' if n[0:2]=='Di' and n!='Dil' else 'agiz',None,None,1)
MORPHED={'Govde','DisUst','DisAlt','Dil'}
# ---- poz
def lbs(P,w,X):
    R=np.array([X[b][0] if b in X else X['head'][0] for b in BN]);t=np.array([X[b][1] if b in X else X['head'][1] for b in BN]);return np.einsum('nb,nbi->ni',w,np.einsum('bij,nj->nbi',R,P)+t)
def eyeX(X,eye):
    X=dict(X)
    for s_ in'LR':R=X['head'][0]@RG.Rz(eye[0])@RG.Rx(-eye[1]);X['eye.'+s_]=(R,X['head'][0]@EYE[s_]+X['head'][1]-R@EYE[s_])
    return X
OBJ=[]
def place(X,mo,eye=(0,0),hair=1.):
    for o in OBJ:
        dt=o.data;bpy.data.objects.remove(o)
    OBJ.clear();X=eyeX(X,eye);h0=X['head'];hd=lambda Q:(Q.reshape(-1,3)@h0[0].T+h0[1]).reshape(Q.shape)
    for n,(P,fc,w,mt,uv,fu,sub) in PT.items():
        if n in MORPHED:
            P=P.copy()
            for k,v in mo.items():P+=mor[k]*v
        OBJ.append(bl.mesh(n,lbs(P,w,X),fc,uv,fu,MAT[mt],sub))
    mf=sum(morphfine(k)*v for k,v in mo.items() if v) if any(mo.values()) else np.zeros_like(HPf)
    mv=lambda Xs,I,Bw:Xs+(mf[HT[I]]*Bw[:,:,None]).sum(1)[:,None]
    import scipy.spatial as sp
    _,ni=sp.cKDTree(HPf).query(Xla[:,0]);la=Xla+mf[ni][:,None]
    for n,Q,r0,r1,mt in(('Sac',Xh,.00017,.00005,'sac'),('SacDip',Xb,.00013,.00004,'sac'),('Sakal',mv(Xbe,I1,B1),.00014,.00005,'sakal'),('Kas',mv(Xbr,I2,B2),.00015,.00004,'kas'),('Kirpik',la,.00016,.00003,'kirpik')):OBJ.append(HR.curves(S,n,hd(Q),r0,r1,MAT[mt]))
