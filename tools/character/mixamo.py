# Ana Blender dosyasi ve Mixamo adlandirmali FBX/GLB. mob.pkl (mobil mesh) + gercek armature
import sys,os,pickle;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))];os.environ['CHAR']='1'
import numpy as np,bpy,bl
from mathutils import Vector,Matrix
import rig as RG;from rig2 import *
from base3 import big
import clips as CL
TD,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
S=bl.reset();d=pickle.load(open('/tmp/mob.pkl','rb'));BN=d['BN'];EYE=d['EYE'];J=lambda p:big(np.atleast_2d(p))[0]
j=RG.j;sdz=lambda p,s:p if s=='Left' else p*np.array([-1,1,1])
# kemik: (ad, ebeveyn, bas, uc, kaynak kemikler, poz kaynagi)
B=[('Hips',None,HM,j('spine05'),['root'],'root'),('Spine','Hips',j('spine05'),j('spine03'),['spine05','spine04'],'spine04'),('Spine1','Spine',j('spine03'),j('spine02'),['spine03'],'spine03'),('Spine2','Spine1',j('spine02'),j('neck01'),['spine02','spine01'],'spine01'),('Neck','Spine2',j('neck01'),j('head'),['neck01','neck02','neck03'],'neck02'),('Head','Neck',j('head'),j('head')+[0,0,.20],['head','eye.L','eye.R'],'head')]
FI={1:'Thumb',2:'Index',3:'Middle',4:'Ring',5:'Pinky'}
for s in('Left','Right'):
    k='.'+s[0];q=lambda p:sdz(np.asarray(p,float),s)
    B+=[(s+'Shoulder','Spine2',q(j('clavicle.L')),q(SH),['clavicle'+k],'clavicle'+k),(s+'Arm',s+'Shoulder',q(SH),q(EL),['shoulder01'+k,'upperarm'+k],'upperarm'+k),(s+'ForeArm',s+'Arm',q(EL),q(WR),['lowerarm01'+k,'lowerarm02'+k],'lowerarm01'+k),(s+'Hand',s+'ForeArm',q(WR),q(j('finger3-1.L')),['wrist'+k],'wrist'+k)]
    for f,n in FI.items():
        for i in(1,2,3):
            h=j(f'finger{f}-{i}.L');t=j(f'finger{f}-{i+1}.L') if i<3 else 2*h-j(f'finger{f}-2.L');B.append((f'{s}Hand{n}{i}',s+'Hand' if i==1 else f'{s}Hand{n}{i-1}',q(h),q(t),[f'finger{f}-{i}{k}'],f'finger{f}-{i}{k}'))
    B+=[(s+'UpLeg','Hips',q(HIP),q(KN),['thigh'+k],'thigh'+k),(s+'Leg',s+'UpLeg',q(KN),q(AN),['shin'+k],'shin'+k),(s+'Foot',s+'Leg',q(AN),q(BALL),['foot'+k],'foot'+k),(s+'ToeBase',s+'Foot',q(BALL),q(BALL+np.array([.01,-.06,0])),['toe'+k],'toe'+k)]
PX='mixamorig:';ar=bpy.data.armatures.new('MBFit');A=bpy.data.objects.new('Armature',ar);S.collection.objects.link(A);bpy.context.view_layer.objects.active=A;bpy.ops.object.mode_set(mode='EDIT')
for n,p,h,t,_,_ in B:
    e=ar.edit_bones.new(PX+n);e.head=J(h);e.tail=J(t)
    if p:e.parent=ar.edit_bones[PX+p]
    e.roll=0
bpy.ops.object.mode_set(mode='OBJECT')
# malzemeler
def tex(m,f,data=False):
    im=bpy.data.images.load(f'{TD}/{f}');im.pack();im.colorspace_settings.name='Non-Color' if data else 'sRGB';return m.tex(im)
MT={}
for n,r in dict(skin=.52,cloth=.82,hair=.45,fur=.55,shoe=.62,eye=.08,solid=.62,gloss=.10).items():
    m=bl.M('MBFit_'+n);m.set(Roughness=r);MT[n]=m.m
    if n in('skin','cloth','shoe','eye','hair'):
        t=tex(m,n+('.png' if n=='hair' else '.jpg'));m.l(t.outputs[0],m.b.inputs['Base Color'])
        if n=='hair':m.l(t.outputs[1],m.b.inputs['Alpha'])
        if os.path.exists(f'{TD}/{n}_normal.jpg'):t=tex(m,n+'_normal.jpg',True);q=m.n('ShaderNodeNormalMap');m.l(t.outputs[0],q.inputs['Color']);m.l(q.outputs[0],m.b.inputs['Normal'])
    else:c=m.n('ShaderNodeVertexColor',layer_name='Color');m.l(c.outputs[0],m.b.inputs['Base Color'])
gr={}
for l in d['parts']:
    key=l[1]
    if l[1] in('solid','gloss','fur'):       # FBX nokta rengini tasimaz: renk basina malzeme
        c=np.percentile(l[7],70,axis=0);key=l[1]+'_'+''.join('%02x'%int(255*min(1,v)**(1/2.2)) for v in np.round(c,2));
        if key not in MT:m=bl.M('MBFit_'+key);m.set(Base_Color=(*map(float,np.clip(c,0,1)),1),Roughness=dict(solid=.62,gloss=.10,fur=.55)[l[1]]);MT[key]=m.m
        l=list(l);l[1]=key
    gr.setdefault('Yuz_'+key if l[8] else key,[]).append(l)
for g,L_ in gr.items():
    o=0;P=[];T=[];U=[];C=[];W=[];MO={}
    for l in L_:P.append(l[2]);T.append(l[4]+o);U.append(l[5]);C.append(l[7]);W.append(l[6]);o+=len(l[2])
    for k in('smile','open','blinkL','blinkR','brows'):MO[k]=np.concatenate([l[8].get(k,np.zeros_like(l[2])) for l in L_])
    P=np.concatenate(P);T=np.concatenate(T);U=np.concatenate(U);C=np.concatenate(C);W=np.concatenate(W);me=bpy.data.meshes.new(g);me.from_pydata([tuple(p) for p in P],[],[tuple(map(int,t)) for t in T]);me.polygons.foreach_set('use_smooth',np.ones(len(T),bool));ob=bpy.data.objects.new('MBFit_'+g,me);S.collection.objects.link(ob)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',U[T.ravel()].astype(np.float32).ravel());ca=me.color_attributes.new('Color','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.c_[np.clip(C,0,1),np.ones(len(C))].astype(np.float32).ravel());me.materials.append(MT[L_[0][1]]);me.normals_split_custom_set_from_vertices([tuple(n) for n in np.concatenate([l[3] for l in L_])])
    for n,_,_,_,src,_ in B:
        w=W[:,[BN.index(b) for b in src]].sum(1);ix=np.nonzero(w>1e-3)[0]
        if len(ix):
            vg=ob.vertex_groups.new(name=PX+n)
            for i in ix:vg.add([int(i)],float(w[i]),'REPLACE')
    if L_[0][8]:
        ob.shape_key_add(name='Basis')
        for k,v in MO.items():
            sk=ob.shape_key_add(name=k,from_mix=False);sk.data.foreach_set('co',(P+v).astype(np.float32).ravel());sk.value=0
    ob.parent=A;ob.modifiers.new('Armature','ARMATURE').object=A
# klipler -> aksiyon (kemik yerel donmeleri)
rest={b.name:np.array(b.matrix_local) for b in ar.bones};par={n:p for n,p,*_ in B};src={n:s for n,_,_,_,_,s in B}
def setpose(X,f):
    M_={n:np.block([[X[src[n]][0],X[src[n]][1][:,None]],[np.zeros((1,3)),np.ones((1,1))]])@rest[PX+n] for n in src}
    for n in src:
        b=A.pose.bones[PX+n];p=par[n];L=np.linalg.inv(M_[p])@M_[n] if p else M_[n];L0=np.linalg.inv(rest[PX+p])@rest[PX+n] if p else rest[PX+n];q=Matrix(np.linalg.inv(L0)@L);b.rotation_mode='QUATERNION';b.rotation_quaternion=q.to_quaternion();b.keyframe_insert('rotation_quaternion',frame=f)
        if p is None:b.location=q.to_translation();b.keyframe_insert('location',frame=f)
faces=[o for o in S.objects if o.type=='MESH' and o.data.shape_keys];S.render.fps=24;A.animation_data_create();err=0
for c in(sys.argv[3].split(',') if len(sys.argv)>3 else CL.CLIPS):
    dur,_,fn=CL.CLIPS[c];a=bpy.data.actions.new(c);a.use_fake_user=True;A.animation_data.action=a;n=int(dur*24)
    for f in range(0,n+1,2):P_,mo,eye=fn(f/n);setpose(P_.out(),f+1)
    tr=A.animation_data.nla_tracks.new();tr.name=c;tr.strips.new(c,1,a);tr.mute=True
A.animation_data.action=None
for b in A.pose.bones:b.rotation_quaternion=(1,0,0,0);b.location=(0,0,0)
S.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=OUT+'/mbfit-karakter.blend',compress=True)
bpy.ops.export_scene.fbx(filepath=OUT+'/mbfit-mixamo.fbx',object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,mesh_smooth_type='FACE',use_armature_deform_only=True)
bpy.ops.export_scene.gltf(filepath=OUT+'/mbfit-mixamo.glb',export_format='GLB',export_animation_mode='NLA_TRACKS',export_morph=True,export_image_format='AUTO')
print('KEMIK',len(ar.bones));print({f:round(os.path.getsize(OUT+'/'+f)/1e6,2) for f in os.listdir(OUT)})
