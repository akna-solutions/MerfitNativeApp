# Ten dokusu: MakeHuman CC0 foto dokusu + stilize boya (allik, sakal/sac alti golge, dudak) -> albedo, purtukluluk, normal
import numpy as np,hair3 as HR,base3 as B,uvb
from PIL import Image
st=HR.st
LUM=np.array([.3,.59,.11])
def build(Pc,Nc,UVc,T,mkc,N=2048):
    """Pc/Nc/UVc kose basina konum, normal, uv; mkc: maskeler (k,3): beard, scalp, lip"""
    src=np.asarray(Image.open(B.SYS+'skins/young_caucasian_male/young_lightskinned_male_diffuse.png').convert('RGB').resize((N,N),3),np.float32)/255
    A,ms=uvb.raster(UVc,T,np.concatenate([Pc,Nc,mkc],1),N);A=uvb.dilate(A,ms,6);P,Nn,bd,sc,lip=A[...,:3],A[...,3:6],A[...,6],A[...,7],A[...,8]
    x=np.abs(P[...,0]);y=P[...,1];z=P[...,2];hd=st(z,1.44,1.50)
    low=uvb.blur(src,N/90);det=(src-low)                                  # gozenek ve damar ayrintisi
    tone=np.array([.800,.575,.455]);mean=src[ms].mean(0);lowc=(low/mean)
    c=tone*(1+(lowc-1)*.80)+det*.80
    sm=uvb.blur(c,N/500);bt=(hd*sc)[...,None];
    # foto dokudaki sakal/sac izini yumusat
    c=c*(1-bt)+(tone*.97+det*.3)*bt
    g=lambda cx,cz,rx,rz:np.exp(-((x-cx)**2/rx**2+(z-cz)**2/rz**2))*(y<-.06)*hd
    mix=lambda c,t,m:c*(1-m[...,None])+np.asarray(t)*m[...,None]
    c=mix(c,(.83,.42,.33),.30*g(.050,1.592,.022,.015));c=mix(c,(.84,.43,.35),.32*g(0,1.580,.014,.011));c=mix(c,(.80,.45,.36),.10*g(0,1.69,.05,.02))
    c=mix(c,(.58,.33,.25),.10*g(HR.EYEX,1.6225,.022,.013))
    c=mix(c,(.73,.415,.340),lip*.42)
    ear=np.exp(-((x-.088)**2/.012**2))*(z>1.55)*(z<1.65)*hd;c=mix(c,(.80,.42,.33),.30*ear)
    r=np.random.default_rng(4);ns=uvb.blur(r.random((N,N)).astype(np.float32),1.1);ns=(ns-ns.mean())/ns.std()
    bm=np.clip(bd*(1+.20*ns),0,1)*.84;c=mix(c,(.120,.075,.056),bm)
    sm_=np.clip(sc*(1+.18*ns),0,1)*.88;c=mix(c,(.085,.052,.038),sm_)
    hg=uvb.blur(det@LUM,.8);hg=hg/hg[ms].std();pore=uvb.blur(r.random((N,N)).astype(np.float32),1.5);pore=(pore-pore.mean())/pore.std()
    hh=np.clip(hg,-3,3)*.55+np.clip(pore,-3,3)*.35*(.35+.65*hd);nrm=uvb.normal(uvb.blur(hh,.7),.11)
    oil=g(0,1.675,.05,.03)+g(0,1.60,.014,.03);ro=.52-.09*np.clip(oil,0,1)-.14*lip+.04*np.clip(pore,-2,2)*.5+.12*bm
    return np.clip(c,0,1),np.clip(ro,0.2,1),nrm,ms,A
