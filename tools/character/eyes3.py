import numpy as np
st=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
IR=.535   # iris yaricapi / goz yaricapi
def iris_tex(N=1024,seed=3):
    """goz akı + iris dokusu; merkezden izdusum: uv yaricapi = aci/90 derece"""
    r=np.random.default_rng(seed);y,x=np.mgrid[0:N,0:N];x=(x+.5)/N*2-1;y=-((y+.5)/N*2-1);R=np.hypot(x,y);A=np.arctan2(y,x);ir=np.degrees(np.arcsin(IR))/90
    q=R/ir;scl=np.array([.90,.875,.85])*np.ones((N,N,3));vein=st(R,.55,1.)[...,None];scl=scl*(1-vein*np.array([.03,.16,.17]))
    fib=np.zeros((N,N))
    for k in range(5):
        n=[37,61,97,151,233][k];ph=r.uniform(0,6.28);ph2=r.uniform(0,6.28);fib+=np.sin(A*n+ph+2.2*np.sin(A*7+ph2)+q*(2+k))*[.5,.45,.4,.3,.22][k]
    fib=fib/1.2;t=np.clip((q-.34)/.66,0,1)
    c0=np.array([.20,.085,.030]);c1=np.array([.47,.235,.095]);c2=np.array([.25,.115,.045])
    col=np.where((t<.45)[...,None],c0+(c1-c0)*st(t,0,.35)[...,None],c1+(c2-c1)*st(t,.45,.95)[...,None]);col=col*(1+.34*fib*st(t,0,.15)*(1-st(t,.9,1)))[...,None]
    low=.80+.50*st(-y/ir,-.5,.9);col=col*low[...,None]                       # isik alttan iristen gecer
    limb=st(q,.80,1.)[...,None];col=col*(1-limb*.80);pup=1-st(q,.36,.41);col=col*(1-pup[...,None])+.008*pup[...,None]
    m=st(q,.97,1.06)[...,None];c=col*(1-m)+scl*m;return np.clip(c,0,1)
def eye_mesh(c,r,n=40,bulge=.05):
    """tek parca goz: hafif kornea cikintisi, izdusum uv"""
    a=np.radians(np.concatenate([np.linspace(0,36,13)[1:],np.linspace(42,100,10)]));P=[[0,-1-bulge,0]];U=[[.5,.5]];f=[]
    for t in a:
        b=1+bulge*(1-st(np.degrees(t),16,34))
        for k in range(n):q=2*np.pi*k/n;P.append([b*np.sin(t)*np.cos(q),-b*np.cos(t),b*np.sin(t)*np.sin(q)]);R=np.degrees(t)/90/2;U.append([.5+R*np.cos(q),.5+R*np.sin(q)])
    f=[[0,1+k,1+(k+1)%n] for k in range(n)]
    for g in range(len(a)-1):
        for k in range(n):x=1+g*n;f.append([x+k,x+n+k,x+n+(k+1)%n,x+(k+1)%n])
    return np.array(c)+r*np.array(P),f,np.clip(np.array(U),0,1)
