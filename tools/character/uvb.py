# UV pisirme: her doku pikselinin 3B konumu/degeri
import numpy as np
def raster(uv,T,attrs,N):
    """uv (k,2) kose basina, T (t,3) kose indisleri; attrs (k,c) -> (N,N,c), maske. ust satir v=1"""
    c=attrs.shape[1];out=np.zeros((N,N,c),np.float32);ms=np.zeros((N,N),bool);P=np.stack([uv[:,0]*N-.5,(1-uv[:,1])*N-.5],1);A=P[T]
    lo=np.floor(A.min(1)-.6).astype(int);hi=np.ceil(A.max(1)+.6).astype(int);lo=np.clip(lo,0,N-1);hi=np.clip(hi,0,N-1);at=attrs[T]
    for k in range(len(T)):
        a,b,d=A[k];den=(b[1]-d[1])*(a[0]-d[0])+(d[0]-b[0])*(a[1]-d[1])
        if abs(den)<1e-12:continue
        x=np.arange(lo[k,0],hi[k,0]+1);y=np.arange(lo[k,1],hi[k,1]+1)[:,None];u=((b[1]-d[1])*(x-d[0])+(d[0]-b[0])*(y-d[1]))/den;v=((d[1]-a[1])*(x-d[0])+(a[0]-d[0])*(y-d[1]))/den;w=1-u-v;e=-.02-1.0/max(np.sqrt(abs(den)),1)*.5;m=(u>=e)&(v>=e)&(w>=e)
        if not m.any():continue
        q=u[...,None]*at[k,0]+v[...,None]*at[k,1]+w[...,None]*at[k,2];s=(slice(lo[k,1],hi[k,1]+1),slice(lo[k,0],hi[k,0]+1));out[s][m]=q[m];ms[s]|=m
    return out,ms
def dilate(a,m,it=8):
    a=a.copy();m=m.copy()
    for _ in range(it):
        s=np.zeros_like(a);n=np.zeros(m.shape,np.float32)
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):r=np.roll(m,(dy,dx),(0,1));s+=np.roll(a,(dy,dx),(0,1))*r[...,None];n+=r
        f=(~m)&(n>0);a[f]=s[f]/n[f][:,None];m|=f
    return a
def blur(a,s):
    from PIL import Image,ImageFilter
    a=np.asarray(a,np.float32);b=a if a.ndim==3 else a[...,None];r=int(3*s)+1;k=np.exp(-np.arange(-r,r+1)**2/(2*s*s));k/=k.sum();F=np.fft.rfft(k,n=0) if 0 else None
    for ax in(0,1):
        p=np.pad(b,[(r,r) if i==ax else(0,0) for i in range(3)],'edge');cs=np.zeros_like(b)
        for i,w in enumerate(k):cs+=w*np.take(p,np.arange(i,i+b.shape[ax]),ax)
        b=cs
    return b if a.ndim==3 else b[...,0]
def normal(hm,k):
    """yukseklik -> teget uzayi normal (OpenGL, +Y yukari)"""
    dx=(np.roll(hm,-1,1)-np.roll(hm,1,1))*.5*k;dy=(np.roll(hm,1,0)-np.roll(hm,-1,0))*.5*k;n=np.stack([-dx,-dy,np.ones_like(hm)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);return n*.5+.5
