# sunum renderlari. sheet.py genislik yukseklik spp ad...
import sys;from asm import *
import clips as CL
from clips import *
W,H,spp=map(int,sys.argv[1:4]);OUT=os.environ.get('SOUT','/tmp/sh3');os.makedirs(OUT,exist_ok=True)
def neutral():
    R=Pose((0,-.006,.918),pitch=0,flex=-2,head=2,clav=(1,0))
    for sd in'LR':R.leg(np.array([.115,0,AZ]),RG.Rz(12),(.25,-1,0),sd=sd)
    R.armfk((.20,.05,-1),(.07,-.20,-1),(-.45,1,0),RELAX,(10,14,10));return R.out()
N_=dict(smile=.55,brows=.12)
def clip(c,t):d_,f,fn=CL.CLIPS[c];P_,m,e=fn(t/d_);return P_.out(),m,e
SH={'on':(neutral,0,.895,2.0),'yan':(neutral,90,.895,2.0),'arka':(neutral,180,.895,2.0),'ucceyrek':(neutral,40,.895,2.0),'basparmak':(lambda:clip('thumbsUp',1.05),8,1.27,1.16),'bekleme':(lambda:clip('idle',.1),-22,.895,2.0),'yuz':(neutral,24,1.60,.46),'eller':(neutral,55,.93,.42)}
# sonsuz fon
bl.studio((0,0,1.15),k=float(os.environ.get('K','1.0')));m=bl.M('fon');m.set(Base_Color=(.66,.69,.74,1),Roughness=.9,Specular_IOR_Level=.1)
for n in sys.argv[4:]:
    fn,a,z,fr=SH[n];q=fn();X,mo,eye=q if isinstance(q,tuple) else (q,N_,(0,0));place(X,mo,eye)
    r=math.radians(a);e=math.radians(3.);D_=fr*85/24;dr=np.array([math.sin(r),-math.cos(r),0]);sd=np.array([math.cos(r),math.sin(r),0]);x0=.38*math.sin(r)*0;c=np.array([0,-.04,z]);cam=c+dr*D_*math.cos(e)+np.array([0,0,D_*math.sin(e)])
    if n=='basparmak':o_=sd*-.07;c=c+o_;cam=cam+o_
    if n=='eller':c=c+np.array([.36,-.05,-.05]);cam=cam+np.array([.36,-.05,-.05])
    pr=[(D_+2,-.0165),(-1.2,-.0165)]+[(-1.2-1.6*math.sin(t),-.0165+1.6*(1-math.cos(t))) for t in np.linspace(0,math.pi/2,14)[1:]]+[(-2.8,9)];P=[];f=[]
    for d_,h_ in pr:
        for s_ in(-14,14):P.append(dr*d_+sd*s_+np.array([0,0,h_]))
    f=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(len(pr)-1)];bd=bl.mesh('fon',np.array(P),f,mat=m.m);OBJ.append(bd)
    if S.camera:bpy.data.objects.remove(S.camera)
    bl.cam(cam,c,85);S.camera.data.sensor_fit='VERTICAL';S.camera.data.sensor_height=24
    # isiklar kamerayla doner: her acida ayni studyo
    for o in S.objects:
        if o.type=='LIGHT':
            b=o.get('b') or list(o.location);o['b']=list(b);v=np.array(b)-[0,0,1.15];R_=np.array([[math.cos(r),-math.sin(r),0],[math.sin(r),math.cos(r),0],[0,0,1]]);o.location=R_@v+[0,0,1.15];o.rotation_euler=(Vector((0,0,1.15))-o.location).to_track_quat('-Z','Y').to_euler()
    bl.rset(W,H,spp,view='Khronos PBR Neutral',exp=float(os.environ.get('EXP','.12')));bl.shot(f'{OUT}/{n}.png')
