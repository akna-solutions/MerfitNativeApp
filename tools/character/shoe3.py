# Spor ayakkabi: taban hatti (ayak izinden) + agiz egrisi arasinda egrisel saya; ara taban, dis taban, dil, bagcik, yaka
import numpy as np
from mathutils import Vector
from mathutils.geometry import convex_hull_2d
st=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
N=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
HEEL,TOE=.052,-.222
def outline(V,K):
    """sol ayak izi; ac=0 burun, saat yonu tersine. merkez cizgisi ve yaricaplar"""
    q=V[(V[:,2]<.05)&(V[:,0]>0)];h=q[convex_hull_2d([Vector(a) for a in q[:,:2]])][:,:2];y=h[:,1];s=(TOE-HEEL)
    # istasyon boyunca orta cizgi ve yarim genislik
    ys=np.linspace(q[:,1].min()+.012,q[:,1].max()-.010,24);lo=[];hi=[]
    P=np.concatenate([h,h[:1]])
    for a in ys:
        xs=[]
        for p,r in zip(P[:-1],P[1:]):
            if (p[1]-a)*(r[1]-a)<=0 and p[1]!=r[1]:t=(a-p[1])/(r[1]-p[1]);xs.append(p[0]+(r[0]-p[0])*t)
        lo.append(min(xs));hi.append(max(xs))
    lo,hi=np.array(lo),np.array(hi);v=(HEEL-ys)/(HEEL-TOE);lo=lo+.0085*np.exp(-((v-.43)/.14)**2);hi=hi-.0045*np.exp(-((v-.36)/.15)**2)
    m=(lo+hi)/2;k=.97;lo,hi=m+(lo-m)*k,m+(hi-m)*k
    for _ in range(5):lo[1:-1]=.5*lo[1:-1]+.25*(lo[:-2]+lo[2:]);hi[1:-1]=.5*hi[1:-1]+.25*(hi[:-2]+hi[2:])
    return ys,lo,hi
def build(V,K=96,R=34):
    V=V[:13380]
    ys,lo,hi=outline(V,0);ym=(HEEL+TOE)/2;cx=lambda y:np.interp(y,ys,(lo+hi)/2);hw=lambda y:np.interp(y,ys,(hi-lo)/2)
    # kapali taban egrisi: superelips, yerel genislikle
    a=np.linspace(0,2*np.pi,K,endpoint=False);c,s=np.cos(a),np.sin(a)     # a=0: burun (-y)
    y=ym-(HEEL-TOE)/2*np.sign(c)*np.abs(c)**.86;n_=np.abs(s)**.66
    def base(off):
        yy=ym+(y-ym)*(1+off/.137);w=(np.interp(np.clip(y,ys[0]+.02,ys[-1]-.018),ys,(hi-lo)/2)*.965+off)*n_*np.sign(s);b=np.stack([cx(np.clip(y,ys[0]+.01,ys[-1]-.01))+w,yy],1)
        for _ in range(9):b=.5*b+.25*np.roll(b,1,0)+.25*np.roll(b,-1,0)
        return b
    u=(HEEL-y)/(HEEL-TOE)                                          # 0 topuk, 1 burun
    spring=lambda u:.016*st(u,.78,1.02)+.004*st(.10-u,0,.10)
    P=[];fc=[];out={}
    def grid(rows,close=True):
        rows=[np.asarray(r) for r in rows];n=len(rows[0]);X=np.concatenate(rows);f=[];uv=[]
        for g in range(len(rows)-1):
            for k in range(n if close else n-1):b=(k+1)%n;f.append([g*n+k,g*n+b,(g+1)*n+b,(g+1)*n+k])
        L=np.concatenate([[0],np.cumsum([np.linalg.norm(rows[i+1]-rows[i],axis=1).mean() for i in range(len(rows)-1)])]);return X,f,L
    # ---- ara taban (yuksek, topukta kalin) ve dis taban
    top=lambda u:.0185+.0085*st(.55-u,0,.45)+.0035*np.exp(-((u-.02)/.10)**2)-.002*st(u,.6,.95)
    lev=[(-.016,-.004),(-.0135,.0015),(-.010,.0030)];rows=[]
    for z,o in lev:rows.append(np.c_[base(o+.0055),z+spring(u)])
    X,f,L=grid(rows);ctr=len(X);X=np.r_[X,[[cx(ym),ym,-.0155]]];f+=[[ctr,(k+1)%K,k] for k in range(K)];out['outsole']=(X,f)
    rows=[]
    for t,o in((0,.0085),(.10,.0098),(.25,.0096),(.34,.0078),(.42,.0078),(.52,.0092),(.72,.0080),(.90,.0055),(.98,.0030),(1.,.0005),(.97,-.006)):
        zz=-.0105+spring(u)+t*(top(u)+.0105);flare=.0035*st(.25-u,0,.25)*(1-t);rows.append(np.c_[base(o+flare),zz])
    X,f,L=grid(rows);out['midsole']=(X,f)
    # ---- agiz egrisi: bilek + bagcik yarigi
    yo=np.interp(c,[-1,-.55,-.1,.25,.6,1],[.040,.020,-.022,-.052,-.095,-.128]);
    wo=np.interp(yo,[-.128,-.118,-.070,-.052,-.025,.010,.030,.040],[.0,.0095,.0125,.020,.0315,.0325,.022,.0])*np.sign(s)
    yc=np.clip(yo,ys[0]+.01,ys[-1]-.01);zo=np.interp(yo,[-.128,-.10,-.065,-.045,-.012,.020,.040],[.0595,.0705,.0880,.0945,.0850,.0930,.1060])
    f0=V[(V[:,0]>0)&(np.abs(V[:,2]-.088)<.012)&(V[:,1]>-.075)];ax,ay0,ay1,ar=(f0[:,0].min()+f0[:,0].max())/2,f0[:,1].min(),f0[:,1].max(),np.ptp(f0[:,0])/2
    global CXO;k_=st(-yo,.062,.118);CXO=lambda y:ax*(1-st(-np.asarray(y),.062,.118))+(cx(np.clip(y,ys[0]+.01,9))*.9+.1*cx(0))*st(-np.asarray(y),.062,.118)
    sc_=(ar+.0065)/.0325;wo=wo*(sc_*(1-k_)+k_);yo=np.where(yo>-.03,(yo+.03)/.07*(ay1+.0075+.03)-.03,yo)
    rim=np.c_[CXO(yo)+wo,yo,zo];print('bilek',ax,ay0,ay1,ar,'cx',cx(0))
    for _ in range(5):rim=.5*rim+.25*np.roll(rim,1,0)+.25*np.roll(rim,-1,0)
    B0=np.c_[base(.0015),top(u)-.004];tt=np.linspace(0,1,R)
    dirn=np.c_[base(.01)-base(0),np.zeros(K)];dirn=N(dirn);zt=(rim[:,2]-B0[:,2])
    P1=B0+np.c_[np.zeros((K,2)),zt*np.interp(u,[0,.2,.5,.75,1],[.42,.45,.66,.78,.95])]+dirn*np.interp(u,[0,.1,.5,.8,1],[.003,.002,.007,.008,.008])[:,None]
    inw=rim-B0;inw[:,2]=0;P2=rim-N(inw)*np.interp(u,[0,.15,.4,.7,1],[.0,.0,.012,.030,.050])[:,None]+np.c_[np.zeros((K,2)),np.interp(u,[0,.2,.45,.7,1],[-.030,-.026,-.010,-.002,.001])]
    rows=[B0*(1-t)**3+3*P1*t*(1-t)**2+3*P2*t*t*(1-t)+rim*t**3 for t in tt];X=np.concatenate(rows);uv=np.stack(np.meshgrid(np.arange(K+1)/K,tt),2)
    f=[];fu=[];n=K
    for g in range(R-1):
        for k in range(K):b=(k+1)%K;f.append([g*K+k,g*K+b,(g+1)*K+b,(g+1)*K+k]);fu.append([g*(K+1)+k,g*(K+1)+k+1,(g+1)*(K+1)+k+1,(g+1)*(K+1)+k])
    U=uv.reshape(-1,2);A=np.repeat(a[None],R,0).ravel();TT=np.repeat(tt,K);YY=X[:,1]
    # ---- kaplama parcalari: kabartma + renk kimligi (0 file, 1 siyah, 2 mavi, 3 beyaz deri)
    nr=np.zeros_like(X)
    for q in f:
        d=np.cross(X[q[2]]-X[q[0]],X[q[3]]-X[q[1]]);nr[q]+=d
    nr=N(nr);nr*=np.sign((nr*(X-np.array([cx(ym),ym,.03]))).sum(1))[:,None]
    out['upper']=(X,f,U,fu,nr,K,R,rim)
    # ---- yaka dolgusu: agiz cevresinde tup (yalniz bilek bolumu kalin)
    th=np.interp(yo,[-.128,-.075,-.050,-.02,.04],[.0016,.0018,.0036,.0050,.0056]);ring=[]
    T=N(np.roll(rim,-1,0)-np.roll(rim,1,0));up=np.array([0,0,1.]);O=N(np.cross(T,up));O*=np.sign((O*(rim-np.array([cx(0),-.03,0]))*[1,1,0]).sum(1))[:,None];Un=N(np.cross(O,T));Un*=np.sign(Un[:,2:3])
    for q in np.linspace(0,2*np.pi,11)[:-1]:ring.append(rim+O*((np.cos(q)*th)-th*.7)[:,None]+Un*(np.sin(q)*th*.9)[:,None])
    ring.append(ring[0]);Xr=np.concatenate(ring[:-1]);m=10;f=[[g*K+k,g*K+(k+1)%K,((g+1)%m)*K+(k+1)%K,((g+1)%m)*K+k] for g in range(m) for k in range(K)];out['collar']=(Xr,f)
    # ---- dil: yariktan yukari cikan dolgun parca
    ty=np.linspace(-.130,-.040,16);tz=np.interp(ty,[-.130,-.10,-.065,-.045,-.040],[.0560,.0685,.0870,.1030,.1120]);tw=np.interp(ty,[-.130,-.11,-.06,-.04],[.010,.017,.024,.0255]);Q=[];
    for lay,sg in((1,1),(-1,-1)):
        for i in range(16):
            for v in np.linspace(-1,1,11):Q.append([CXO(ty[i])+v*tw[i],ty[i]-.0,tz[i]-.0085*v*v*(.4+tw[i]*40)+sg*.0026*np.sqrt(max(0,1-v**4))])
    f=[]
    for l in(0,1):
        o=l*176
        for i in range(15):
            for k in range(10):q=[o+i*11+k,o+i*11+k+1,o+(i+1)*11+k+1,o+(i+1)*11+k];f.append(q if l==0 else q[::-1])
    for i in range(15):
        for k,rv in((0,0),(10,1)):q=[i*11+k,(i+1)*11+k,176+(i+1)*11+k,176+i*11+k];f.append(q if not rv else q[::-1])
    o=15*11;f+=[[o+k,o+k+1,176+o+k+1,176+o+k] for k in range(10)];out['tongue']=(np.array(Q),f)
    # ---- bagcik: yassi serit, alternatif capraz
    LA=[];lf=[];tong=lambda y_,v:np.array([CXO(y_)+v,y_,np.interp(y_,ty,tz)+.0040-.0085*(v/np.interp(y_,ty,tw))**2*(.4+np.interp(y_,ty,tw)*40)])
    def rib(pts,w=.0031,t=.0013):
        pts=np.array(pts);T=N(np.gradient(pts,axis=0));o=sum(len(q) for q in LA);up=np.array([0,-.55,1.]);S_=N(np.cross(T,up));n_=np.cross(S_,T);n_*=np.sign(n_[:,2:3]);m=8;q=[]
        for i in range(len(pts)):
            for k in range(m):b=2*np.pi*k/m;q.append(pts[i]+S_[i]*np.cos(b)*w+n_[i]*np.sin(b)*t)
        LA.append(np.array(q))
        for i in range(len(pts)-1):
            for k in range(m):lf.append([o+i*m+k,o+i*m+(k+1)%m,o+(i+1)*m+(k+1)%m,o+(i+1)*m+k])
    yl=np.linspace(-.116,-.056,6);wl=np.interp(yl,[-.128,-.118,-.070,-.052],[.006,.0165,.0195,.0265])
    for i in range(6):
        for sg in(1,-1):
            if i==0:
                if sg==1:rib([tong(yl[0],v)+[0,0,.0012-.0045*abs(v/wl[0])**4] for v in np.linspace(-wl[0],wl[0],11)])
                continue
            v=np.linspace(-1,1,13);rib([tong(yl[i-1]+(yl[i]-yl[i-1])*(q+1)/2,sg*q*(wl[i-1]+(wl[i]-wl[i-1])*(q+1)/2))+[0,0,.0012+(.0011 if sg>0 else 0)*(1-q*q)-.0045*q**4] for q in v])
    # fiyonk
    k0=tong(-.054,0)+[0,-.002,.004];
    for sg in(1,-1):
        q=np.linspace(0,1,17);rib([k0+np.array([sg*(.030*np.sin(np.pi*b)**.9*(1 if 1 else 0)+.004*b),-.016*np.sin(2*np.pi*b)*.7-.006*np.sin(np.pi*b),.004*np.sin(np.pi*b)-.011*np.sin(np.pi*b)**2]) for b in q],.0027)
        rib([k0+np.array([sg*(.004+.019*b),-.022*b-.008*b*b,-.002-.006*b-.010*b*b]) for b in np.linspace(0,1,9)],.0027)
    b=np.linspace(-1,1,7);rib([k0+[.0045*q,0,.0026*(1-q*q)] for q in b],.0045,.0030);out['lace']=(np.concatenate(LA),lf)
    return out
def tex(H=1024,W=2048):
    """saya dokusu (u: cevre, v: taban->agiz): albedo, purtukluluk, yukseklik"""
    import uvb
    v,x=np.mgrid[0:H,0:W];t=1-(v+.5)/H;a=(x+.5)/W*2*np.pi;c=np.cos(a);u=.5+.5*np.sign(c)*np.abs(c)**.86
    mix=lambda A,B,m:A*(1-m[...,None])+np.array(B)*m[...,None]
    e=.006;on=lambda d:st(d,-e,e)
    wob=.012*np.sin(t*5)
    toe=on(.15*st(u,.52,.68)+.28*st(u,.74,1.0)-.008-t)*on(u-.50);heel=on(.235-.10*np.sin(t*2.2)-u+.02)*on(.93-t);eye=on(t-(.80-.03*np.sin(u*9)))*on(u-.44);tab=on(.050-u)*on(t-.28)
    q=u+.17*t+wob;band=on(q-.405)*on(.515-q)*on(.80-t);band2=on(q-.545)*on(.566-q)*on(.80-t)
    # file orgusu
    X=x/W*560;Y=v/H*130;cell=np.cos(X*np.pi)*np.cos(Y*np.pi+np.pi*0)+0;hol=st(np.abs(np.cos(X*np.pi)*np.cos(Y*np.pi)),.72,.98)
    al=np.ones((H,W,3))*np.array([.80,.82,.85])*(1-.42*hol[...,None]);h=-.55*hol;ro=np.full((H,W),.82)
    def put(m,col,r,lift=1.):
        nonlocal al,h,ro
        al=mix(al,col,m);ed=uvb.blur(m.astype(np.float32),2.2);h=h*(1-m)+m*lift*1.;ro=ro*(1-m)+r*m
        # kenardan iceri cift dikis
        d=uvb.blur(m.astype(np.float32),9);s=np.exp(-((d-.90)/.045)**2)*(m>.9);dash=(np.sin(X*3.1+Y*6.2)>-.35);al=al*(1-(s*dash*.35)[...,None])+np.array([.55,.58,.64])*(s*dash*.35)[...,None];h=h-.25*s+.30*s*dash
    put(toe,(.60,.63,.68),.50);put(band2,(.115,.37,.95),.38,.8);put(band,(.07,.28,.93),.38,1.2);put(heel,(.055,.06,.075),.46);put(eye,(.055,.06,.075),.46);put(tab,(.07,.28,.93),.40,1.5)
    return np.clip(al,0,1),ro,h
