# sac, kas, sakal: yuzlerce sivri tel kumesi. char.py icinden calisir.
def strand(path,wid,thk,nrm,c0,c1,bone='head',sides=6,ridge=0,seed=0,name='lock',morph=None,root=.8):
    """path (k,3) boyunca sivrilen kume; ridge>0 ise enine oluklar ve renk damarlari"""
    r=np.random.default_rng(seed);path=np.asarray(path,float);K=len(path);tg=np.gradient(path,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-12;P=[];S_=[];C_=[]
    an=2*np.pi*np.arange(sides)/sides;cs,sn=np.cos(an),np.sin(an);ph=r.uniform(0,6.28);tone=r.uniform(-.16,.20)
    gr=np.cos(cs*np.pi*ridge+ph) if ridge else np.zeros(sides);gr2=np.cos(cs*np.pi*ridge*1.7+ph*2) if ridge else gr
    for i in range(K):
        u=nrm[i]-tg[i]*(nrm[i]@tg[i]);u/=np.linalg.norm(u)+1e-9;v=np.cross(tg[i],u);t=i/(K-1)
        rr=1+ (.20*gr+.10*gr2)*(sn>-.1)
        P.append(path[i]+v*(cs*wid[i])[:,None]+u*((sn*rr-.25*cs*cs)*thk[i])[:,None]);S_.append(np.tile(tg[i],(sides,1)))
        k=np.clip(.40+tone+.30*sn+.34*gr*(sn>-.1)+.16*gr2+.22*np.sin(np.pi*t)-.30*(1-t)**3,0,1);C_.append(np.asarray(c0)*(1-k[:,None])+np.asarray(c1)*k[:,None])
    n=sides;T=[]
    for i in range(K-1):
        for q in range(n):a,b=i*n+q,i*n+(q+1)%n;T+=[(a,a+n,b+n),(a,b+n,b)]
    e=(K-1)*n;T+=[(e,e+q,e+q+1) for q in range(1,n-1)]
    P=np.concatenate(P);p=add(name,'hair',P,T,np.concatenate(C_),one(len(P),bone),morph=morph);p.S=np.concatenate(S_);return p
H0,H1=RGB(15,10,9),RGB(86,54,37)
def near(q):
    c_,n_,_,_=htree.find_nearest(Vector(q));return np.array(c_),np.array(n_)
def face_pts(mask,n,seed,mind):
    """yuzeyde maskeye gore yaklasik esit aralikli noktalar: ucgen indisi + barycentric"""
    r=np.random.default_rng(seed);m=mask[HT].mean(1);a=np.linalg.norm(np.cross(HP[HT[:,1]]-HP[HT[:,0]],HP[HT[:,2]]-HP[HT[:,0]]),axis=1)*(m>.35)*m;I=r.choice(len(HT),n*6,p=a/a.sum());B_=r.dirichlet((1,1,1),n*6);Q=(HP[HT[I]]*B_[:,:,None]).sum(1);keep=[]
    from mathutils.kdtree import KDTree
    grid={}
    for k,q in enumerate(Q):
        g=tuple((q/mind).astype(int));ok=True
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                for dz in(-1,0,1):
                    for o in grid.get((g[0]+dx,g[1]+dy,g[2]+dz),()):
                        if np.sum((Q[o]-q)**2)<mind**2:ok=False
        if ok:grid.setdefault(g,[]).append(k);keep.append(k)
        if len(keep)>=n:break
    return Q[keep],I[keep],B_[keep],m[I[keep]]
def surf_strand(q,I,B_,flow,ln,wd,th,lift,K,c0,c1,sides,ridge,seed,name,bend=0):
    """yuzeye yatik kisa tel; ifade sekillerini tasir"""
    p,n_=near(q);f=np.asarray(flow,float);f=N(f-n_*(f@n_));sd_=np.cross(n_,f);path=[p-n_*.0006];nr=[n_];st=ln/(K-1)
    for i in range(1,K):
        t=i/(K-1);z=p+f*ln*t+sd_*bend*t*t*ln;c_,nn=near(z);path.append(c_+nn*(lift*np.sin(t*np.pi*.62)+.0002));nr.append(nn)
    u=np.linspace(0,1,K);pr=np.interp(u,[0,.3,.7,1],[.65,1,.7,.05]);mo={k:None for k in mk}
    m={k:np.tile((HMo[k][HT[I]]*B_[:,None]).sum(0),(K*sides,1)) for k in mk}
    return strand(path,wd*pr,th*pr,np.array(nr),c0,c1,sides=sides,ridge=ridge,seed=seed,name=name,morph=m)
# ---- kaslar: altta ince serit, ustte yone uyan teller
def onface(x,z):
    h=htree.ray_cast(Vector((x,-.30,z)),Vector((0,1,0)));return np.array(h[0]),np.array(h[1]),h[2]
BZ=EL_[2]+er_*1.02+.0078 if (er_:=np.ptp(V[np.unique(F['helper-l-eye'])][:,0])/2) else 0
for sg,s_ in((1,'L'),(-1,'R')):
    t_=np.linspace(0,1,16);xs=np.linspace(.0125,.0560,16);zc=BZ+.0060*np.sin(np.clip(t_/.66,0,1)*np.pi/2)-.0100*sm(t_,.60,1);hw=.0060*np.interp(t_,[0,.10,.42,.78,1],[.70,1,1.,.62,.15])
    q=[onface(x*sg,z) for x,z in zip(xs,zc)];pt=np.array([a+b*.0002 for a,b,_ in q]);nr=np.array([b for a,b,_ in q]);P,T,U=ribbon(pt,hw*.92,hw*.0+.0013,nr,8);I,C=bary(HP,HT,htree,P)
    add('brow'+s_,'hair',P,T,H0*1.15,one(len(P),'head'),morph={k:xfer(HMo[k],HT,I,C) for k in mk})
    for i in range(54):
        r=np.random.default_rng(900+i);t=(i+.5)/54;row=i%3-1;h=np.interp(t,t_,hw);x=np.interp(t,t_,xs);z=np.interp(t,t_,zc)+row*h*.6
        a,b,fi=onface(x*sg,z);up=np.interp(t,[0,.18,.45,1],[1.6,.75,.18,-.45])-row*.30;_,C1=bary(HP,HT,htree,[a])
        surf_strand(a,fi,C1[0],(sg*1.,0,up+r.normal(0,.08)),.0125*np.interp(t,[0,.2,.8,1],[.72,1,1,.75]),.0013,.0011,.0015,5,H0,H1*.72,5,0,i,'browHair')
# ---- sakal
_lx=np.abs(HPR[:,0]);_up=MZ+.0062*np.clip(1-(_lx/.0285)**2,0,1)**.55+.0012;_dn=MZ-.0082*np.clip(1-(_lx/.0285)**2,0,1)**.6
nolip=~((_lx<.031)&(HPR[:,2]<_up+.0042)&(HPR[:,2]>_dn-.0030))
bp,bI,bB,bm_=face_pts(beard*nolip*(~((np.abs(HPR[:,0])>.0775)&(HPR[:,2]>1.578))),1700,5,.0030)
for i,(q,I,B_,m_) in enumerate(zip(bp,bI,bB,bm_)):
    r=np.random.default_rng(2000+i);x=abs(q[0]);ref=(HPR[HT[I]]*B_[:,None]).sum(0);must=ref[2]>MZ+.002 and x<.03
    fl=np.array([np.sign(q[0])*(1.5 if must else .25),-.15,-.35 if must else -1.])+r.normal(0,.16,3);edge=np.clip((m_-.35)/.5,.25,1)
    surf_strand(q,I,B_,fl,(.0050 if must else .0078)*r.uniform(.8,1.2)*(.55+.45*edge),.00115*(.6+.4*edge),.0009,(.0010 if must else .0013)*edge,4,H0,H1*.62,3,0,i,'beardHair',bend=r.normal(0,.25))
# ---- yan ve arka: kisa kesim
sidem=hair_m*(HPR[:,2]<1.672)*(~((np.abs(HPR[:,0])>.0765)&(HPR[:,2]<1.648)&(HPR[:,1]>-.075)&(HPR[:,1]<-.02)))
bp,bI,bB,bm_=face_pts(sidem,1000,6,.0052)
for i,(q,I,B_,m_) in enumerate(zip(bp,bI,bB,bm_)):
    r=np.random.default_rng(4000+i);z=(HPR[HT[I]]*B_[:,None]).sum(0)[2];th=np.degrees(np.arctan2(abs(q[0]),-(q[1]+.045)));g=np.clip((z-1.535)/.12,.12,1)*np.clip(m_*1.2,.3,1)
    fl=np.array([0,.55 if th<120 else .05,-1.])+r.normal(0,.16,3);surf_strand(q,I,B_,fl,.0165*(.45+.75*g)*r.uniform(.8,1.2),.0030*(.55+.5*g),.0019*(.4+.7*g),.0036*g,4,H0,H1*.80,5,1.5,i,'sideHair',bend=r.normal(0,.3))
# ---- ust: dalgali, geriye ve yana akan buyuk kumeler
HC=np.array([0,-.045,1.632]);top=htree.ray_cast(Vector((0,-.04,2)),Vector((0,0,-1)))[0][2]
def scalp(d):
    h=htree.ray_cast(Vector(HC),Vector(d));return np.array(h[0]),np.array(h[1])
def tophair(ax,ay,ln,H,wd,seed,K=14,sides=16,ridge=4.6,root=None,front=0,wave=1.,thk=.44):
    """ax: yanal (-1 sag .. 1 sol), ay: on(0)-arka(1)"""
    r=np.random.default_rng(seed);a=ax*np.radians(64);b=np.radians(np.interp(ay,[0,1],[34,138]))
    d=N(np.array([np.sin(a),-np.cos(a)*np.cos(b),np.cos(a)*np.sin(b)]));p,n_=scalp(d) if root is None else root
    base=N(np.array([.55*ax+.40,1.,0])) # akis: geri + sola
    if front:base=N(np.array([.75*ax+.50,.80,.0]))
    path=[];nr=[];pos=p.copy();st=ln/(K-1);ph=3.2*ay+1.9*ax+r.normal(0,.30);sidev=None
    for i in range(K):
        t=i/(K-1);c_,nn=near(pos);rise=H*(np.sin(np.clip(t*1.55,0,1)*np.pi/2)**.9)*(1-.62*sm(t,.50,1.));f=base+np.array([0,0,-.0]);f=N(f-nn*(f@nn));sidev=np.cross(nn,f);w=wave*.0052*np.sin(ph+t*6.6)*(t**.7)
        path.append(c_+nn*(rise+.0015)+sidev*w);nr.append(nn+f*(-.9*(1-t)**2 if front else -.35*(1-t)**2)+sidev*.35*np.sin(ph+t*6.6));pos=c_+f*st*(.35 if (front and t<.28) else 1)
    path=np.array(path);u=np.linspace(0,1,K);pr=np.interp(u,[0,.18,.55,.85,1],[.62,.95,1,.60,.05]);pr2=np.interp(u,[0,.2,.6,.9,1],[.8,1,.9,.45,.05])
    for _ in range(2):path[1:-1]=.5*path[1:-1]+.25*(path[:-2]+path[2:])
    strand(path,wd*pr,wd*thk*pr2,np.array(nr),H0,H1,sides=sides,ridge=ridge,seed=seed,name='lock')
# sac kabugu: kumelerin arasindan deri gorunmesin
def refz(p):
    c_,_,i,_=htree.find_nearest(Vector(p));t=HT[i];d=1/(np.linalg.norm(HP[t]-p,axis=1)+1e-6);return (HPR[t,2]*d).sum()/d.sum()
ROOT=[]
CP=[];CT=[];n=48
def hl_(a):
    thd=abs((np.degrees(a)+180)%360-180);return np.interp(thd,[0,20,36,48,58,70,84,96,120,180],[1.690,1.688,1.680,1.668,1.662,1.660,1.660,1.660,1.655,1.650])
for a in np.linspace(0,2*np.pi,n+1)[:-1]:
    lo,hi=-.3,1.5;zl=hl_(a)
    for _ in range(18):
        m=(lo+hi)/2;p,_n=scalp((np.sin(a)*np.cos(m),-np.cos(a)*np.cos(m),np.sin(m)));lo,hi=(m,hi) if refz(p)<zl else (lo,m)
    ROOT.append((a,lo))
    for u in np.linspace(0,1,9):
        e=lo+(np.pi/2*.999-lo)*u;p,n_=scalp((np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)));CP.append(p+n_*np.interp(u,[0,.2,.5,1],[.0004,.003,.008,.012]))
for k in range(n):
    for i in range(8):a,b=k*9+i,((k+1)%n)*9+i;CT+=[(a,b,b+1),(a,b+1,a+1)]
add('hairCap','hair',CP,CT,H0*1.1,one(len(CP),'head'))
sd=0
ROWS=[(1.02,7,.050,.010),(.90,9,.060,.014),(.76,9,.068,.019),(.62,9,.074,.023),(.48,9,.078,.027),(.34,9,.082,.031),(.20,9,.086,.034),(.09,9,.086,.031),(.04,10,.086,.030)]
for row,(ay,cnt,ln,H) in enumerate(ROWS):
    for k in range(cnt):
        sd+=1;r=np.random.default_rng(100+sd);ax=-1+2*(k+.5*(row%2)+.25)/cnt+r.uniform(-.05,.05);fr_=ay<.06
        tophair(ax,ay+r.uniform(-.03,.03)+.10*abs(ax)**2,ln*r.uniform(.85,1.18)*(1-.30*abs(ax)**2),H*r.uniform(.82,1.15)*(1-.45*abs(ax)**2.5),.0135*r.uniform(.8,1.2),sd,front=fr_)
RA=np.array([(x if x<np.pi else x-2*np.pi,y) for x,y in ROOT]);RA=RA[np.argsort(RA[:,0])]
for row,(cnt,ln,H,up,wd) in enumerate(((19,.060,.018,.0,.0085),(15,.088,.032,.05,.0135))):   # alin cizgisi: kokler tam sac cizgisinde
    for k in range(cnt):
        sd+=1;r=np.random.default_rng(1500+sd);t=-1+2*(k+.5)/cnt+r.uniform(-.04,.04);a=np.radians(74)*t;e=np.interp(a,RA[:,0],RA[:,1])+up+r.uniform(0,.02);q_=scalp((np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)))
        tophair(np.clip(t,-1,1),0,ln*r.uniform(.85,1.15)*(1-.35*t*t),H*r.uniform(.85,1.12)*(1-.50*abs(t)**2.5),wd*r.uniform(.8,1.2),sd,front=1,root=q_)
for k in range(46):   # ince asi teller
    sd+=1;r=np.random.default_rng(700+sd);ay=r.uniform(0,.9);ax=r.uniform(-.95,.95);tophair(ax,ay,.085*r.uniform(.7,1.15),.036*r.uniform(.9,1.2)*(1-.45*abs(ax)**2.5),.0030*r.uniform(.7,1.4),sd,K=12,sides=4,ridge=0,front=ay<.15,wave=1.5,thk=.7)
