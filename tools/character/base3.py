# MBFit v3 govde/yuz tabani. MakeHuman (CC0) -> sekil. Blender uzayi: x sol, -y on, z yukari, metre
import os, numpy as np, json
D=os.path.join(os.environ.get('MAKEHUMAN','makehuman'),'makehuman','data','');SYS=os.path.join(os.environ.get('MAKEHUMAN_ASSETS','makehuman-assets'),'')
st=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def load():
    V=[];F={};U=[];FU={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '):U.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):
            t=[q.split('/') for q in l.split()[1:]];F.setdefault(g,[]).append([int(q[0])-1 for q in t]);FU.setdefault(g,[]).append([int(q[1])-1 for q in t])
    return np.array(V),F,np.array(U),FU
_c={}
def tgt(V,p,w):
    if p not in _c:
        a=[l.split() for l in open(D+'targets/'+p+'.target') if l.strip() and not l.startswith('#')];_c[p]=(np.array([int(q[0]) for q in a]),np.array([[float(x) for x in q[1:4]] for q in a]))
    i,d=_c[p]
    if len(i):V[i]+=w*d
    else:print('BOS',p)
HEAD={'head/head-oval':.55,'head/head-age-decr':.55,'head/head-fat-decr':.35,'head/head-scale-depth-incr':.25,'head/head-square':.20,
 'chin/chin-width-incr':.45,'chin/chin-prominent-incr':.35,'chin/chin-bones-incr':.8,'chin/chin-cleft-incr':.2,'chin/chin-height-decr':.0,
 'nose/nose-scale-horiz-decr':.15,'nose/nose-scale-vert-incr':.15,'nose/nose-width1-decr':.6,'nose/nose-width2-decr':.3,'nose/nose-greek-incr':.25,'nose/nose-scale-depth-incr':.25,'nose/nose-hump-decr':.35,'nose/nose-point-up':.25,'nose/nose-width3-decr':.25,'nose/nose-nostrils-width-decr':.25,
 'mouth/mouth-scale-horiz-incr':.25,'mouth/mouth-lowerlip-volume-incr':.05,'mouth/mouth-upperlip-volume-decr':.15,'nose/nose-base-down':.15,'mouth/mouth-angles-up':.35,'forehead/forehead-temple-incr':.15,
 'eyebrows/eyebrows-trans-forward':.25,'neck/neck-scale-horiz-incr':.45,'neck/neck-scale-depth-incr':.35,'neck/neck-scale-vert-decr':.55}
EYES={'eye-scale-incr':.9,'eye-height2-incr':.55,'eye-bag-decr':.7,'eye-corner2-up':.25}
SIDE={'cheek/{}-cheek-bones-incr':.6,'cheek/{}-cheek-volume-decr':.08,'ears/{}-ear-wing-decr':.45,'ears/{}-ear-scale-decr':.15}
BODY={'torso/torso-muscle-dorsi-incr':.35,'torso/torso-muscle-pectoral-incr':.5,'torso/torso-vshape-incr':.15,'stomach/stomach-tone-incr':.8}
LIMB={'upperarm-muscle':.85,'upperarm-shoulder-muscle':.6,'lowerarm-muscle':1.0,'upperleg-muscle':.55,'lowerleg-muscle':.9}
EYEK=.36
def build(expr=None,eyek=None):
    V,F,U,FU=load()
    for e in('caucasian','african','asian'):tgt(V,f'macrodetails/{e}-male-young',1/3)
    M='macrodetails/universal-male-young-';tgt(V,M+'maxmuscle-averageweight',.85);tgt(V,M+'averagemuscle-averageweight',.15)
    tgt(V,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions',.7)
    for p,w in{**BODY,**HEAD}.items():tgt(V,p,w)
    for s in'lr':
        for m,w in LIMB.items():tgt(V,f'armslegs/{s}-{m}-incr',w)
        for m,w in EYES.items():tgt(V,f'eyes/{s}-{m}',w)
        for m,w in SIDE.items():tgt(V,m.format(s),w)
    for a,w in(expr or{}).items():tgt(V,'expression/units/caucasian/'+a,w)
    ix={s:np.unique(np.concatenate(F[g])) for s,g in((1,'helper-l-eye'),(-1,'helper-r-eye'))}
    # goz bolgesini yerel olarak buyut (stilizasyon)
    k=EYEK if eyek is None else eyek;dl=np.zeros_like(V)
    for s,m in ix.items():
        c=(V[m].max(0)+V[m].min(0))/2;r=np.linalg.norm((V-c)*[1,1.1,.8],axis=1);f=1-st(r,.17,.60);dl+=(V-c)*(k*f)[:,None]+np.outer(f,[.015*s,.005,0])
    V=V+dl;V=np.stack([V[:,0],-V[:,2],V[:,1]],1)/10;V[:,2]-=V[:13380,2].min()
    return V,F,U,FU
HK=.10   # bas olcegi
def big(p,k=None):
    k=HK if k is None else k;q=np.clip((p[:,2:3]-1.45)/.08,0,1);c=np.array([0,-.035,1.455]);return c+(p-c)*(1+k*q*q*(3-2*q))
def mhclo(path,V):
    """MakeHuman kiyafet/kirpik/goz nesnesini govdeye oturtur"""
    import os
    sc=[1,1,1];vs=[];on=False;obj=None
    for l in open(path):
        a=l.split()
        if not a:continue
        if a[0]=='obj_file':obj=os.path.join(os.path.dirname(path),a[1])
        elif a[0] in('x_scale','y_scale','z_scale'):sc['xyz'.index(a[0][0])]=(int(a[1]),int(a[2]),float(a[3]))
        elif a[0]=='verts':on=True
        elif on and(a[0].lstrip('-').isdigit()):vs.append(a)
        elif on and vs:on=False
    X=np.stack([V[:,0],V[:,2],-V[:,1]],1)*10;s=[abs(X[i,k]-X[j,k])/d if isinstance(q,tuple) else 1 for k,q in enumerate(sc) for i,j,d in[q if isinstance(q,tuple) else(0,0,1)]]
    P=np.array([X[int(a[0])] if len(a)==1 else sum(X[int(a[k])]*float(a[3+k]) for k in range(3))+np.array([float(a[6+k])*s[k] for k in range(3)]) for a in vs])
    P=np.stack([P[:,0],-P[:,2],P[:,1]],1)/10;u=[];f=[];fu=[]
    for l in open(obj):
        if l.startswith('vt '):u.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):t=[q.split('/') for q in l.split()[1:]];f.append([int(q[0])-1 for q in t]);fu.append([int(q[1])-1 for q in t])
    return P,f,np.array(u),fu
