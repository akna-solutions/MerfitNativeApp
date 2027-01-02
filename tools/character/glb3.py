# /tmp/char.pkl + klipler -> mbfit-character.glb (bagimliliksiz yazici)
import pickle,json,struct,sys,numpy as np
import os;os.environ['CHAR']='1'
from rig2 import *
from clips import CLIPS
TD=sys.argv[2];EMB=os.environ.get('EMBED')=='1';from base3 import HK
d=pickle.load(open('/tmp/mob.pkl','rb'));BN=d['BN'];EYE=d['EYE'];OUT=sys.argv[1]
def par(b):
    s=b[-2:] if b[-2:] in('.L','.R') else '';c=b[:-2] if s else b
    if c=='root':return None
    if c=='eye':return 'head'
    ch=['root']+SP+['neck01','neck02','neck03','head']
    if b in ch:return ch[ch.index(b)-1]
    if c=='clavicle':return 'spine01'
    if c in('shoulder01','upperarm'):return 'clavicle'+s
    if c in('lowerarm01','lowerarm02'):return 'upperarm'+s
    if c=='wrist':return 'lowerarm02'+s
    if c.startswith('finger'):return 'wrist'+s if c[-1]=='1' else c[:-1]+str(int(c[-1])-1)+s
    return {'thigh':'root','shin':'thigh'+s,'foot':'shin'+s,'toe':'foot'+s}[c]
def headp(b):
    s=b[-2:];c=b[:-2]
    if b=='root':return HM
    if c=='eye':return EYE[s[1]]
    m={'upperarm':SH,'lowerarm01':EL,'lowerarm02':EL,'wrist':WR,'shoulder01':SH,'thigh':HIP,'shin':KN,'foot':AN,'toe':BALL}
    if c in m:return m[c]*([1,1,1] if s=='.L' else [-1,1,1])
    return j(b)
HD=np.array([headp(b) for b in BN])
def big(p,k=HK):
    q=np.clip((p[:,2:3]-1.45)/.08,0,1);c=np.array([0,-.035,1.455]);return c+(p-c)*(1+k*q*q*(3-2*q))
HD=big(HD);PA=[BN.index(par(b)) if par(b) else -1 for b in BN]
# Blender (x,-y fwd,z up) -> glTF (y up, +z fwd)
C=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
HG=HD@C.T
bufs=[];views=[];acc=[]
def push(a,ct,ty,target=None,norm=False,mm=False):
    b=a.tobytes();o=sum(len(x) for x in bufs);b+=b'\0'*((-len(b))%4);bufs.append(b);v=dict(buffer=0,byteOffset=o,byteLength=a.nbytes)
    if target:v['bufferView']=0;v.pop('bufferView');v['target']=target
    if target==34962 and a.ndim>1 and a.strides[0]%4==0:v['byteStride']=a.strides[0]
    views.append(v);r=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
    if norm:r['normalized']=True
    if mm:r['min'],r['max']=[np.atleast_1d(f(a[:,:3] if a.ndim>1 else a,0)).astype(float).tolist() for f in(np.min,np.max)]
    acc.append(r);return len(acc)-1
def sparse(a):
    """ifade sekli: yalniz oynayan noktalar (seyrek accessor)"""
    i=np.nonzero(np.abs(a).max(1)>1)[0];i=i if len(i) else np.array([0]);push(i.astype('<u4'),5125,'SCALAR');acc.pop();vi=len(views)-1;push(np.ascontiguousarray(a[i]),5122,'VEC3');acc.pop();vv=len(views)-1;b=np.zeros_like(a);b[i]=a[i]
    acc.append(dict(componentType=5122,normalized=True,count=len(a),type='VEC3',min=b.min(0).astype(float).tolist(),max=b.max(0).astype(float).tolist(),sparse=dict(count=len(i),indices=dict(bufferView=vi,componentType=5125),values=dict(bufferView=vv))));return len(acc)-1
MATS=dict(skin=(.52,0),cloth=(.82,0),hair=(.45,0),fur=(.55,0),shoe=(.62,0),eye=(.08,0),solid=(.62,0),gloss=(.10,0));TEX=dict(skin='skin',cloth='cloth',shoe='shoe',eye='eye',hair='hair')
QC=np.array([0,.9,0.]);QS=1.0;QM=np.diag([QS,QS,QS,1.]);QM[:3,3]=QC;groups={}
for nme,mat,P,N_,T,uv,w,col,mo,sd_ in d['parts']:
    g='face' if mo or nme.startswith(('Sakal','Kas','Kirpik')) else 'body';groups.setdefault((g,mat),[]).append((nme,P,N_,T,uv,col,w,mo,sd_))
mk=['smile','open','blinkL','blinkR','brows'];mats=[];mid={};meshes={'face':[],'body':[]};tt=0;vt=0;images=[];textures=[]
def tex(f):
    if not EMB:return None
    b=open(f'{TD}/{f}','rb').read();o=sum(len(x) for x in bufs);bufs.append(b+b'\0'*((-len(b))%4));views.append(dict(buffer=0,byteOffset=o,byteLength=len(b)));images.append(dict(bufferView=len(views)-1,mimeType='image/png' if f.endswith('png') else 'image/jpeg',name=f.split('.')[0],extras=dict(zip(('width','height'),__import__('PIL.Image',fromlist=['x']).open(f'{TD}/{f}').size))));textures.append(dict(source=len(images)-1,sampler=0));return dict(index=len(textures)-1)
for (g,mat),L_ in groups.items():
    if mat not in mid:
        mid[mat]=len(mats);r,m=MATS[mat];M_=dict(name=mat,pbrMetallicRoughness=dict(metallicFactor=m,roughnessFactor=r));n_=TEX.get(mat)
        if n_ and EMB:
            M_['pbrMetallicRoughness']['baseColorTexture']=tex(n_+('.png' if mat=='hair' else '.jpg'))
            if os.path.exists(f'{TD}/{n_}_normal.jpg'):M_['normalTexture']=tex(n_+'_normal.jpg')
        if mat in('hair','fur','cloth'):M_['doubleSided']=True
        if mat=='hair':M_['alphaMode']='MASK';M_['alphaCutoff']=.35
        mats.append(M_)
    o=0;Ps=[];Ns=[];Ts=[];Cs=[];Ws=[];Us=[];Ms={k:[] for k in mk};Ss=[]
    for nme,P,N_,T,uv,col,w,mo,sd_ in L_:
        Ss.append(np.tile([0,0,1.],(len(P),1)) if sd_ is None else sd_);Ps.append(P);Ns.append(N_);Ts.append(T+o);Cs.append(col);Ws.append(w);Us.append(uv);o+=len(P)
        for k in mk:Ms[k].append(mo.get(k,np.zeros_like(P)))
    P=(np.concatenate(Ps)@C.T-QC)/QS;Nn=np.concatenate(Ns)@C.T;T=np.concatenate(Ts);col=np.concatenate(Cs);w=np.concatenate(Ws);uv=np.concatenate(Us)
    ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True);q=np.round(ww*255).astype(int);q[:,0]+=255-q.sum(1);ix=np.where(q>0,ix,0)
    Nn=Nn/np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9)
    pad=lambda a,v,t:np.concatenate([a,np.full((len(a),1),v,t)],1)
    at_=dict(POSITION=push(pad(np.round(P*32767).astype('<i2'),0,'<i2').copy(),5122,'VEC3',34962,True,mm=True),NORMAL=push(pad(np.round(Nn*127).astype('i1'),0,'i1').copy(),5120,'VEC3',34962,True),
      COLOR_0=push(pad(np.round(np.clip(col,0,1)*65535).astype('<u2'),65535,'<u2').copy(),5123,'VEC4',34962,True),JOINTS_0=push(ix.astype('u1').copy(),5121,'VEC4',34962),WEIGHTS_0=push(q.astype('u1').copy(),5121,'VEC4',34962,True))
    if mat in TEX:at_['TEXCOORD_0']=push(np.round(np.c_[uv[:,0],1-uv[:,1]].clip(0,1)*65535).astype('<u2').copy(),5123,'VEC2',34962,True)
    if mat in('hair','fur'):at_['_STRAND']=push(pad(np.round(np.concatenate(Ss)@C.T*127).astype('i1'),0,'i1').copy(),5120,'VEC4',34962,True)
    pr=dict(attributes=at_,indices=push(T.ravel().astype('<u2' if len(P)<65536 else '<u4'),5123 if len(P)<65536 else 5125,'SCALAR',34963),material=mid[mat])
    if g=='face':pr['targets']=[dict(POSITION=sparse(np.round(np.concatenate(Ms[k])@C.T/QS*32767).astype('<i2'))) for k in mk]
    meshes[g].append(pr);tt+=len(T);vt+=len(P);print(g,mat,len(T),len(P))
q4=lambda R:(lambda w:w)(rq(R))
def rq(R):
    t=np.trace(R)
    if t>0:s=np.sqrt(t+1)*2;q=[(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(R)));j_,k=(i+1)%3,(i+2)%3;s=np.sqrt(1+R[i,i]-R[j_,j_]-R[k,k])*2;q=[0]*4;q[i]=s/4;q[j_]=(R[j_,i]+R[i,j_])/s;q[k]=(R[k,i]+R[i,k])/s;q[3]=(R[k,j_]-R[j_,k])/s
    q=np.array(q);return q/np.linalg.norm(q)
nodes=[]
for i,b in enumerate(BN):
    p=PA[i];nodes.append(dict(name=b.replace('.','_'),translation=(HG[i]-(HG[p] if p>=0 else 0)).tolist()))
for i,p in enumerate(PA):
    if p>=0:nodes[p].setdefault('children',[]).append(i)
ibm=np.tile(np.eye(4),(len(BN),1,1));ibm[:,:3,3]=-HG;ibm=ibm@QM;ib=push(np.transpose(ibm,(0,2,1)).reshape(-1,16).astype('<f4').copy(),5126,'MAT4')
nb=len(BN);nodes+=[dict(name='MBFit_Face',mesh=0,skin=0),dict(name='MBFit_Body',mesh=1,skin=0),dict(name='MBFit',children=[0,nb,nb+1])]
def write(path,js):
    bn=b''.join(bufs);js=dict(asset=dict(version='2.0',generator='MBFit character pipeline',copyright='MBFit. Base body mesh and skin photo: MakeHuman (CC0)'),extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[nb+2])],nodes=nodes,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(bn))],**js)
    jb=json.dumps(js,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(jb)+len(bn))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(bn),b'BIN\0')+bn);print(path,round((28+len(jb)+len(bn))/1e6,3),'MB')
os.makedirs(OUT+'/models',exist_ok=True);os.makedirs(OUT+'/animations',exist_ok=True)
write(OUT+'/models/mbfit-character.glb',dict(extensionsUsed=['KHR_mesh_quantization'],**(dict(images=images,textures=textures,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]) if EMB else {}),meshes=[dict(name='Face',primitives=meshes['face'],weights=[0]*len(mk),extras=dict(targetNames=mk)),dict(name='Body',primitives=meshes['body'])],materials=mats,skins=[dict(joints=list(range(nb)),inverseBindMatrices=ib,skeleton=0)]))
print('tris',tt,'verts',vt,'bones',nb,'draws',sum(map(len,meshes.values())))
# klipler: ayni iskelet dugumleri + ifade agirliklarini tasiyan tek ucgenlik "Face" taslagi
nodes[nb]=dict(name='MBFit_Face',mesh=0);nodes[nb+1]=dict(name='MBFit_Body')
FN=dict(idle='idle',thumbsUp='thumbs-up',squat='squat',cheer='cheer',clap='clap',wave='wave')
for nme,(dur,fps,fn) in CLIPS.items():
    if os.environ.get('ONLY') and nme not in os.environ['ONLY']:continue
    bufs=[];views=[];acc=[];anims=[];z3=push(np.array([[0,0,0],[1e-4,0,0],[0,1e-4,0]],'<f4'),5126,'VEC3',34962,mm=True)
    n=int(round(dur*fps))+1;tm=push((np.arange(n)/fps).astype('<f4'),5126,'SCALAR',mm=True);Q=np.zeros((n,nb,4));Tr=np.zeros((n,nb,3));Mo=np.zeros((n,len(mk)));errs=set()
    for f in range(n):
        D_,mo,eye=fn(f/fps/dur);X=D_.out();errs|=set(D_.err);R=np.array([X[b][0] if b in X else np.eye(3) for b in BN]);t=np.array([X[b][1] if b in X else np.zeros(3) for b in BN])
        for s_ in'LR':i=BN.index('eye.'+s_);h=BN.index('head');R[i]=R[h]@Rz(eye[0])@Rx(-eye[1]);t[i]=R[h]@HD[i]+t[h]-R[i]@HD[i]
        W_=np.einsum('bij,bj->bi',R,HD)+t
        for i,p in enumerate(PA):
            RP=R[p] if p>=0 else np.eye(3);l=C@(RP.T@R[i])@C.T;q=rq(l);Q[f,i]=q if f==0 or q@Q[f-1,i]>=0 else -q
            Tr[f,i]=C@((RP.T@(W_[i]-W_[p])) if p>=0 else W_[i])
        Mo[f]=[mo.get(k,0) for k in mk]
    print(nme,n,errs);sm_=[];ch=[]
    def chan(a,ct,ty,node,path,norm=False):
        sm_.append(dict(input=tm,output=push(a,ct,ty,norm=norm),interpolation='LINEAR'));ch.append(dict(sampler=len(sm_)-1,target=dict(node=node,path=path)))
    for i,b in enumerate(BN):
        rest=HG[i]-(HG[PA[i]] if PA[i]>=0 else 0)
        # her kemik her klipte yazilir; capraz geciste hicbir kemik eski pozda kalmaz
        q=Q[:,i];chan(np.round(q*32767).astype('<i2').copy(),5122,'VEC4',i,'rotation',True)
        if b=='root' or np.abs(Tr[:,i]-rest).max()>.0008:
            if b!='root':print('  tr',b,np.abs(Tr[:,i]-rest).max().round(4))
            chan(Tr[:,i].astype('<f4').copy(),5126,'VEC3',i,'translation')
    chan(Mo.ravel().astype('<f4').copy(),5126,'SCALAR',nb,'weights');anims.append(dict(name=nme,samplers=sm_,channels=ch))
    write(f'{OUT}/animations/{FN[nme]}.glb',dict(extensionsUsed=['KHR_mesh_quantization'],meshes=[dict(name='Face',primitives=[dict(attributes=dict(POSITION=z3),targets=[dict(POSITION=z3)]*len(mk))],weights=[0]*len(mk),extras=dict(targetNames=mk))],animations=anims))
