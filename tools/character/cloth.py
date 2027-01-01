# kumas: bekleme pozunda fizik simulasyonu, sonra dinlenme pozuna geri tasima
import mocap as MC
_S=MC.Src('m_idle_neutral_01',39,180,12);IDLE=MC.Cap(_S.frame(0),_S.nm).out()
LR=np.array([IDLE[b][0] if b in IDLE else IDLE['head'][0] for b in BN]);LT=np.array([IDLE[b][1] if b in IDLE else IDLE['head'][1] for b in BN])
def to_idle(P,w):return np.einsum('nb,nbi->ni',w,np.einsum('bij,nj->nbi',LR,P)+LT)
def to_bind(X,w):
    A=np.einsum('nb,bij->nij',w,LR);return np.linalg.solve(A,(X-w@LT)[:,:,None])[:,:,0]
def subdiv_simple(P,fc,w,lv=1):
    me=bpy.data.meshes.new('t')
    def run(X):
        me=bpy.data.meshes.new('t');me.from_pydata([tuple(x) for x in X],[],fc);o=bpy.data.objects.new('t',me);S.collection.objects.link(o);m=o.modifiers.new('s','SUBSURF');m.levels=lv;m.subdivision_type='SIMPLE'
        r=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();a=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',a);f=[list(p.vertices) for p in r.polygons];bpy.data.objects.remove(o);return a.reshape(-1,3),f
    Q,f=run(P);use=np.nonzero(w.max(0)>0)[0];W_=np.zeros((len(Q),w.shape[1]))
    for i in range(0,len(use),3):
        c=use[i:i+3];a=np.zeros((len(P),3));a[:,:len(c)]=w[:,c];W_[:,c]=run(a)[0][:,:len(c)]
    return Q,f,W_/np.maximum(W_.sum(1,keepdims=True),1e-9)
def body_idle():
    X=to_idle(V,WM);f=[q for q in F['body'] if .45<cen(q)[2]<1.56 and abs(cen(q)[0])<.62];E_=nbrs(len(V),f);ar=np.zeros(len(V));z=V[:,2];ar=sm(z,1.25,1.33)*(np.abs(V[:,0])<.32)*(np.abs(V[:,0])>.09)
    return smooth(X,E_,14,.5*ar+.10),f
BODYI=None
def simulate(P,fc,w,pin,grow,frames=45,bend=.6,tens=18,gap=.004,grav=1.,thick=.006,pre=None,selfc=False):
    """P: dinlenme pozu. pin: 0..1 sabitleme. Sonuc dinlenme pozunda doner."""
    global BODYI
    import hashlib;h_=hashlib.md5(b''.join(np.ascontiguousarray(np.round(np.asarray(a,float),6)).tobytes() for a in(P,w,pin,np.asarray(grow)*np.ones(len(P)),[frames,bend,tens,gap,grav,thick],LR,LT))).hexdigest();cf=os.path.join(tempfile.gettempdir(),f'mbfit-cloth-{h_}.npy')
    if os.path.exists(cf):return np.load(cf)
    if BODYI is None:BODYI=body_idle()
    X=to_idle(P,w);BX,bf=BODYI;bn=normals(BX,tri(bf));bt=bvh(BX,tri(bf));Ec=nbrs(len(P),fc)
    bd_=np.ones(len(P));bd_[np.unique(boundary(fc))]=0;sh_=sm(P[:,2],1.24,1.34)*(np.abs(P[:,0])>.10)*bd_;X=smooth(X,Ec,26,.5*sh_)
    for _ in range(3):
        for i,p in enumerate(X):
            c,n,_,_=bt.find_nearest(Vector(p));c=np.array(c);n=np.array(n);s=(p-c)@n
            if s<thick:X[i]=p+n*(thick-s)
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    S.frame_set(1);S.frame_end=frames+2;S.render.fps=30
    me=bpy.data.meshes.new('b');me.from_pydata([tuple(x) for x in BX],[],bf);b=bpy.data.objects.new('b',me);S.collection.objects.link(b);b.modifiers.new('c','COLLISION');b.collision.thickness_outer=gap;b.collision.cloth_friction=18
    me=bpy.data.meshes.new('k');me.from_pydata([tuple(x) for x in X],[],fc);o=bpy.data.objects.new('k',me);S.collection.objects.link(o);g=o.vertex_groups.new(name='pin');gs=o.vertex_groups.new(name='grow')
    for i,a in enumerate(pin):
        if a>0:g.add([i],float(a),'REPLACE')
    gr=np.asarray(grow)*np.ones(len(P));mx=gr.max()
    for i,a in enumerate(gr):gs.add([i],float(a/mx),'REPLACE')
    m=o.modifiers.new('c','CLOTH');s=m.settings;s.quality=8;s.mass=.18;s.tension_stiffness=s.compression_stiffness=tens;s.shear_stiffness=tens*.4;s.bending_stiffness=bend;s.air_damping=3;s.vertex_group_mass='pin';s.pin_stiffness=3
    s.shrink_min=0;s.shrink_max=-mx;s.vertex_group_shrink='grow';s.effector_weights.gravity=grav
    c=m.collision_settings;c.distance_min=gap;c.collision_quality=4;c.use_self_collision=selfc;c.self_distance_min=.003;m.point_cache.frame_end=frames+2
    for f in range(1,frames+2):S.frame_set(f)
    r=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();a=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',a);Y=a.reshape(-1,3);print('cloth moved',np.abs(Y-X).max().round(3),np.linalg.norm(Y-X,axis=1).mean().round(4))
    for o_ in list(bpy.data.objects):bpy.data.objects.remove(o_)
    Y=smooth(Y,Ec,1,.35*bd_)
    Y=to_bind(Y,w);np.save(cf,Y);return Y
def loops(fc):
    nx={a:b for a,b in boundary(fc)};out=[]
    while nx:
        a,b=nx.popitem();L_=[a];
        while b in nx:L_.append(b);b=nx.pop(b)
        out.append(L_)
    return out
