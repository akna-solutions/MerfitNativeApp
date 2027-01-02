# Blender yardimcilari: mesh, malzeme, stüdyo, render
import bpy,numpy as np,math,os
from mathutils import Vector
S=None
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;return S
def mesh(name,P,fc,uv=None,fuv=None,mat=None,sub=0,smooth=True):
    used=sorted({i for f in fc for i in f});m={i:k for k,i in enumerate(used)}
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(P[i]) for i in used],[],[[m[i] for i in f] for f in fc])
    if uv is not None:
        l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.array([uv[i] for f in fuv for i in f],dtype=np.float32).ravel())
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o)
    if mat:me.materials.append(mat)
    if sub:x=o.modifiers.new('sub','SUBSURF');x.levels=x.render_levels=sub
    o['ids']=used;return o
def img(a,name,data=False):
    """numpy (h,w,3|4) 0..1 sRGB degerleri, ust satir ilk"""
    h,w=a.shape[:2];im=bpy.data.images.new(name,w,h,alpha=a.shape[2]==4,is_data=data);q=np.ones((h,w,4),np.float32);q[:,:,:a.shape[2]]=a;im.pixels.foreach_set(q[::-1].ravel());im.update();im.pack();return im
class M:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=s.t.nodes.get('Principled BSDF');s.out=s.t.nodes.get('Material Output')
    def n(s,ty,**k):
        x=s.t.nodes.new(ty)
        for a,v in k.items():
            if a[0]=='_':x.inputs[a[1:].replace('_',' ')].default_value=v
            else:setattr(x,a,v)
        return x
    def l(s,a,b):s.t.links.new(a,b)
    def set(s,**k):
        for a,v in k.items():s.b.inputs[a.replace('_',' ')].default_value=v
        return s
    def tex(s,im,uv=None,data=False):
        x=s.n('ShaderNodeTexImage',image=im)
        if uv is not None:s.l(uv,x.inputs['Vector'])
        return x
def light(name,loc,tgt,size,power,col=(1,1,1),sy=None):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=col;d.size=size;d.shape='RECTANGLE';d.size_y=sy or size;o=bpy.data.objects.new(name,d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(loc,tgt,lens=85):
    d=bpy.data.cameras.new('c');d.lens=lens;d.sensor_width=36;o=bpy.data.objects.new('c',d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.camera=o;return o
def studio(c=(0,0,1.0),bg=(.93,.945,.98),k=1.):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;b=t.nodes['Background'];b.inputs[0].default_value=(.80,.86,1,1);b.inputs[1].default_value=.55*k
    lp=t.nodes.new('ShaderNodeLightPath');b2=t.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(*bg,1);b2.inputs[1].default_value=1;mx=t.nodes.new('ShaderNodeMixShader');o=t.nodes['World Output'];t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(b2.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
    c=np.array(c);light('key',c+[1.7,-2.3,1.5],c,1.0,100*k,(1,.95,.88));FL=light('fill',c+[-2.4,-1.9,.5],c,2.2,13*k,(.86,.92,1));light('rimL',c+[-1.7,1.9,1.5],c,.9,110*k,(.72,.84,1));light('rimR',c+[2.0,1.7,1.1],c,.8,70*k,(1,.97,.93));TP=light('top',c+[0,-.2,2.6],c,1.6,35*k);FL.visible_glossy=False;TP.visible_glossy=False
def rset(w,h,spp=48,view='AgX',look=None,exp=0):
    S.render.engine='CYCLES';cy=S.cycles;cy.samples=spp;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.device='CPU';cy.max_bounces=8;cy.transparent_max_bounces=24;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.sample_clamp_indirect=4
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.view_settings.view_transform=view;S.view_settings.exposure=exp;S.render.use_persistent_data=True
    if look:S.view_settings.look=look
def shot(path):S.render.filepath=path;bpy.ops.render.render(write_still=True)
