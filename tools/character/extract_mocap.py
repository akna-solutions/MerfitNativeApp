# Microsoft Rocketbox FBX kayitlari -> kare kare kemik matrisleri (.npz). Kullanim: python extract_mocap.py <rocketbox deposu> <cikti klasoru>
import bpy,os,sys,numpy as np
SRC,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
for n in ('m_idle_breathe_01','m_idle_neutral_01','m_idle_neutral_03','m_idle_look_around_01','m_gestic_listen_accept_01','m_claphands_01','m_cheer_03','m_wave_01'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=os.path.join(SRC,'Assets/Animations/all_animations_max_motextr_static',n+'.max.fbx'))
    S=bpy.context.scene;a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];N=int(a.animation_data.action.frame_range[1]);nm=[b.name for b in a.data.bones];M=np.empty((N,len(nm),4,4))
    for k in range(N):
        S.frame_set(k+1)
        for i,b in enumerate(nm):M[k,i]=np.array(a.matrix_world@a.pose.bones[b].matrix)
    np.savez_compressed(os.path.join(OUT,n+'.npz'),names=nm,M=M);print(n,N)
