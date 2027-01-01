# MakeHuman (CC0) -> athletic body, rest pose. Blender coords: x left, -y forward, z up, metres
import numpy as np, json, os
D=os.path.join(os.environ.get('MAKEHUMAN','makehuman'),'makehuman','data','')
assert os.path.isdir(D),'MAKEHUMAN ortam degiskeni MakeHuman deposunu gostermeli (bkz. README)'
def load():
    V=[];F={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): F.setdefault(g,[]).append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    return np.array(V),F
def tgt(V,p,w):
    for l in open(D+'targets/'+p+'.target'):
        if l.startswith('#') or not l.strip(): continue
        a=l.split(); V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
def char(V,expr,ref=False):
    T=lambda p,w:tgt(V,p,w)
    for a,w in dict(scale_horiz_incr=.2,scale_vert_incr=.25,scale_depth_incr=.45,rectangular=.12,oval=.4).items():T('head/head-'+a.replace('_','-'),w)
    for s in'lr':
        for a,w in {'eye-scale-incr':.9,'eye-height2-incr':.65,'eye-bag-decr':.5,'eye-corner2-up':.15}.items():T(f'eyes/{s}-{a}',w)
        T(f'cheek/{s}-cheek-bones-incr',.25);T(f'cheek/{s}-cheek-volume-incr',.15);T(f'ears/{s}-ear-wing-decr',.5)
    for a,w in {'chin/chin-width-incr':.25,'chin/chin-prominent-incr':.35,'chin/chin-bones-incr':.3,'nose/nose-scale-horiz-decr':.25,'nose/nose-scale-vert-decr':.15,'nose/nose-point-up':.25,'nose/nose-hump-decr':.3,'mouth/mouth-scale-horiz-incr':.35,'mouth/mouth-angles-up':.35,'mouth/mouth-lowerlip-volume-incr':.3,'forehead/forehead-temple-incr':.2,'head/head-age-decr':.4,'eyebrows/eyebrows-trans-forward':.2}.items():T(a,w)
    for a,w in (expr or {}).items():T('expression/units/caucasian/'+a,w)
def char2(V,expr):
    """stilize yuz: buyuk goz, kisa burun, guclu cene, genis gulus"""
    T=lambda p,w:tgt(V,p,w)
    for a,w in dict(scale_horiz_incr=.0,scale_vert_incr=.12,scale_depth_incr=.40,oval=.50,age_decr=1.,fat_decr=.35).items():T('head/head-'+a.replace('_','-'),w)
    for s in'lr':
        for a,w in {'eye-scale-incr':.9,'eye-height2-incr':1.,'eye-height1-incr':.45,'eye-height3-incr':.5,'eye-bag-decr':1.5,'eye-corner2-up':.3,'eye-eyefold-up':.9,'eye-eyefold-concave':.4}.items():T(f'eyes/{s}-{a}',w)
        T(f'cheek/{s}-cheek-bones-incr',.35);T(f'ears/{s}-ear-wing-decr',.45);T(f'ears/{s}-ear-scale-decr',.2)
    for a,w in {'chin/chin-width-incr':.25,'chin/chin-prominent-incr':.4,'chin/chin-bones-incr':.4,'nose/nose-scale-horiz-decr':.5,'nose/nose-scale-vert-decr':.25,'nose/nose-point-up':.3,'nose/nose-hump-decr':.4,'nose/nose-volume-decr':.2,'mouth/mouth-scale-horiz-incr':.5,'mouth/mouth-angles-up':.45,'mouth/mouth-lowerlip-volume-incr':.3,'forehead/forehead-temple-incr':.2,'eyebrows/eyebrows-trans-forward':.2}.items():T(a,w)
    for a,w in (expr or {}).items():T('expression/units/caucasian/'+a,w)
def warp(V):
    """goz bolgesini duzgun olcekle buyut, yanagi ve ceneyi asagi dogru incelt (ham birim: desimetre, y yukari, z ileri)"""
    st=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1));c0=np.array([.305,0,0]);E=[]
    for s in(1,-1):
        m=EYEIX[s];c=(V[m].max(0)+V[m].min(0))/2;r=np.linalg.norm((V-c)*[1,1,.8],axis=1);f=1-st(r,.18,.62);E.append((c,f))
    D=np.zeros_like(V)
    for c,f in E:D+=(V-c)*(.24*f)[:,None]+np.outer(f,[.02*np.sign(c[0]),.015,0])
    V=V+D;top=V[:13380,1].max();h=(top-V[:,1])   # tepeden asagi
    k=st(h,1.15,2.1)*(1-st(h,2.45,2.9))*st(V[:,2],-.35,.35);V[:,0]*=1-.11*k
    return V
def build(expr=None,ref=False):
    V,F=load()
    for e in ('caucasian','african','asian'): tgt(V,f'macrodetails/{e}-male-young',1/3)
    M='macrodetails/universal-male-young-'
    tgt(V,M+'maxmuscle-averageweight',.85); tgt(V,M+'averagemuscle-averageweight',.15)
    tgt(V,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions',.7)
    tgt(V,'torso/torso-muscle-dorsi-incr',.35); tgt(V,'torso/torso-muscle-pectoral-incr',.35)
    tgt(V,'torso/torso-vshape-incr',.18);tgt(V,'neck/neck-scale-horiz-incr',.25);tgt(V,'neck/neck-scale-depth-incr',.2); tgt(V,'stomach/stomach-tone-incr',.8)
    for s in 'lr':
        for m in () if 0 else ('upperarm-muscle','upperarm-shoulder-muscle','lowerarm-muscle','upperleg-muscle','lowerleg-muscle'): tgt(V,f'armslegs/{s}-{m}-incr',-.0 if 'shoulder' in m else .4)
    if os.environ.get('CHAR'):char(V,expr) if ref else char2(V,expr)
    if os.environ.get('CHAR') and not ref:
        global EYEIX;EYEIX={s:np.unique([i for f in F[g] for i in f]) for s,g in((1,'helper-l-eye'),(-1,'helper-r-eye'))};V=warp(V)
    V=np.stack([V[:,0],-V[:,2],V[:,1]],1)/10
    V[:,2]-=V[:13380,2].min()
    r=json.load(open(D+'rigs/default.mhskel')); J={k:V[v].mean(0) for k,v in r['joints'].items()}
    W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    return V,F,J,W
if __name__=='__main__':
    V,F,J,W=build(); print('height',V[:13380,2].max())
    for b in ['root','pelvis.L','upperleg01.L','upperleg02.L','lowerleg01.L','lowerleg02.L','foot.L','toe1-1.L','toe3-1.L','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','clavicle.L','shoulder01.L','upperarm01.L','upperarm02.L','lowerarm01.L','lowerarm02.L','wrist.L','metacarpal1.L','finger1-1.L','finger1-2.L','finger2-1.L','finger3-1.L','finger3-2.L','finger5-1.L']: print(b,J[b+'____head'].round(3),J[b+'____tail'].round(3))
