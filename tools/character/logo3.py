# MBFit yazisi: markanin MB harfleri (mbfit-wordmark.svg) + ayni ailedeki "Fit" (Open Sans Bold, OFL). Ayrac cizgisi yok.
import os,re,numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
BR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','brand','')
def polys(d,n=7):
    tk=re.findall(r'[MLHVCZ]|-?\d+\.?\d*',d);out=[];cur=None;cmd=None;p=(0,0);nx=lambda:float(tk.pop(0))
    while tk:
        if tk[0].isalpha():cmd=tk.pop(0)
        if cmd=='Z':out.append(cur);cur=None;continue
        if cmd=='M':p=(nx(),nx());cur=[p];cmd='L'
        elif cmd=='L':p=(nx(),nx());cur.append(p)
        elif cmd=='H':p=(nx(),p[1]);cur.append(p)
        elif cmd=='V':p=(p[0],nx());cur.append(p)
        elif cmd=='C':
            a,b,c=[(nx(),nx()) for _ in range(3)]
            for t in np.linspace(0,1,n)[1:]:cur.append(tuple(np.array(p)*(1-t)**3+3*np.array(a)*t*(1-t)**2+3*np.array(b)*t*t*(1-t)+np.array(c)*t**3))
            p=c
    return out
def glyphs(text,x0,em,base=100.,track=0):
    f=TTFont(os.path.join(os.environ.get('OPEN_SANS','open-sans'),'files','open-sans-latin-700-normal.woff'));gs=f.getGlyphSet();cm=f.getBestCmap();k=em/f['head'].unitsPerEm;out=[];x=x0
    for ch in text:
        pen=DecomposingRecordingPen(gs);g=gs[cm[ord(ch)]];g.draw(pen);cur=None;G=[]
        q=lambda p:(x+p[0]*k,base-p[1]*k)
        for op,a in pen.value:
            if op=='moveTo':cur=[q(a[0])]
            elif op=='lineTo':cur.append(q(a[0]))
            elif op=='qCurveTo':
                a=[q(b) for b in a];p=cur[-1];off=a[:-1];end=a[-1];seg=[]
                for i,c in enumerate(off):e=end if i==len(off)-1 else((c[0]+off[i+1][0])/2,(c[1]+off[i+1][1])/2);seg.append((c,e))
                for c,e in seg:
                    for t in np.linspace(0,1,6)[1:]:cur.append(tuple((1-t)**2*np.array(p)+2*t*(1-t)*np.array(c)+t*t*np.array(e)))
                    p=e
            elif op=='curveTo':
                b0,b1,b2=[q(b) for b in a];p=cur[-1]
                for t in np.linspace(0,1,7)[1:]:cur.append(tuple((1-t)**3*np.array(p)+3*t*(1-t)**2*np.array(b0)+3*t*t*(1-t)*np.array(b1)+t**3*np.array(b2)))
            elif op in('closePath','endPath'):
                if cur and np.hypot(cur[0][0]-cur[-1][0],cur[0][1]-cur[-1][1])<1e-6:cur=cur[:-1]
                G.append(cur)
        out.append(G);x+=g.width*k+track
    return out,x
WHITE,BLUE=(.93,.94,.96),(.040,.235,.93)
def word():
    """[(polygonlar, renk)] ; her oge: dis cevre + delikler"""
    d=re.search(r'<path d="([^"]+)" fill="#FFFFFF"',open(BR+'mbfit-wordmark.svg').read()).group(1);S=split(polys(d),WHITE)
    g,_=glyphs('Fit',164.5,72.75/.714,track=1.0)
    for G in g:S+=split(G,BLUE)
    return S
def mono():
    d=re.search(r'<path d="([^"]+)"',open(BR+'mbfit-monogram.svg').read()).group(1);return split(polys(d),WHITE)+[([[(56.15,116),(108.17,116),(108.17,125),(56.15,125)]],BLUE)]
ar=lambda p:(lambda p,q:(p[:,0]*q[:,1]-q[:,0]*p[:,1]).sum()/2)(np.array(p),np.roll(np.array(p),-1,0))
def split(pl,c):
    big=max(pl,key=lambda p:abs(ar(p)));s=np.sign(ar(big));o=[p for p in pl if ar(p)*s>0];h=[p for p in pl if ar(p)*s<0];r=[]
    for p in o:a=np.array(p);r.append(([p]+[q for q in h if a[:,0].min()<q[0][0]<a[:,0].max() and a[:,1].min()<q[0][1]<a[:,1].max()],c))
    return r
def decal(shapes,width,proj,tree,maxe=.005,lift=.0009):
    """sekilleri yuzeye yansitir -> [(P,T,N,renk)]"""
    import bmesh
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    al=np.concatenate([np.array(p) for s,_ in shapes for p in s]);mid=(al.max(0)+al.min(0))/2;k=width/np.ptp(al[:,0]);out=[]
    for pls,c in shapes:
        q=[[Vector(((x-mid[0])*k,-(y-mid[1])*k,0)) for x,y in p] for p in pls];tt=tessellate_polygon(q);bm=bmesh.new();bv=[bm.verts.new(v) for p in q for v in p]
        for t in tt:
            try:bm.faces.new([bv[i] for i in t])
            except ValueError:pass
        for _ in range(6):
            le=[e for e in bm.edges if e.calc_length()>maxe]
            if not le:break
            bmesh.ops.subdivide_edges(bm,edges=le,cuts=1);bmesh.ops.triangulate(bm,faces=bm.faces[:])
        bm.verts.index_update();P=[];Nn=[]
        for v in bm.verts:
            o,d=proj(v.co.x,v.co.y);h=tree.ray_cast(Vector(o),Vector(d));h=h if h[0] is not None else tree.find_nearest(Vector(o)+Vector(d)*.35);n=np.array(h[1]);n=n if n@np.array(d)<0 else -n;P.append(np.array(h[0])+n*lift);Nn.append(n)
        P=np.array(P);Nn=np.array(Nn);T=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free();f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);b=(f*Nn[T[:,0]]).sum(1)<0;T[b]=T[b][:,::-1];out.append((P,T,Nn,c))
    return out
if __name__=='__main__':
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(1400,420),(20,21,26));d=ImageDraw.Draw(im)
    for pls,c in word():
        for i,p in enumerate(pls):d.polygon([(x*4.4+40,y*4.4-60) for x,y in p],fill=tuple(int(255*v**(1/2.2)) for v in c) if i==0 else (20,21,26))
    im.save('/tmp/logo.png')
