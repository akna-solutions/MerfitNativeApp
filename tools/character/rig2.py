# general (asymmetric) pose builder on top of rig.py. Right side is solved in mirrored space.
from rig import *
from rig import leg as _leg, arm as _arm
FL=-.016;AZ=AN[2]
BAR=(62,92,62);TH=(35,45,45);FLAT=(-22,-8,-4);RELAX=(18,22,14);FIST=(75,95,65)
L=lambda a,b,s:a+(b-a)*s
ss=lambda s:s*s*(3-2*s)
def key(s,pts):
    """piecewise smooth keys [(t,v),...]"""
    for (a,x),(b,y) in zip(pts,pts[1:]):
        if s<=b:return np.asarray(x,float)+(np.asarray(y,float)-np.asarray(x,float))*ss(np.clip((s-a)/(b-a),0,1))
    return np.asarray(pts[-1][1],float)
mir=lambda X:(M@X[0]@M,M@X[1])
mv=lambda p:np.asarray(p,float)*[-1,1,1]
class Pose:
    def __init__(s,pel,pitch=0,flex=0,twist=0,head=0,yaw=0,roll=0,clav=(0,0),clavR=None):
        R=Rz(yaw)@Ry(roll)@Rx(pitch);D={};D['root']=about(R,HM,np.asarray(pel,float));p=D['root']
        for b in SP:
            R=R@Rz(twist/5)@Rx(flex/5);D[b]=about(R,j(b),at(p,j(b)));p=D[b]
        q=p;R2=R
        for b in['neck01','neck02','neck03','head']:
            R2=R2@Rx(head/4);D[b]=about(R2,j(b),at(q,j(b)));q=D[b]
        s.T=D;s.chest=D['spine01'];s.err=[]
        s.S={};
        for sd,c in(('L',clav),('R',clavR or clav)):
            X=dict(D) if sd=='L' else {k:mir(v) for k,v in D.items()};p=X['spine01']
            C=p[0]@Ry(-c[0])@Rz(c[1]);X['clavicle.L']=about(C,j('clavicle.L'),at(p,j('clavicle.L')));s.S[sd]=X
    def sh(s,sd='L'):return at(s.S[sd]['clavicle.L'],SH)      # in side space
    def hip(s,sd='L'):return at(s.S[sd]['root'],HIP)
    def c(s,v):return s.chest[0]@np.asarray(v,float)          # chest-relative direction
    def cp(s,p):return at(s.chest,np.asarray(p,float))         # rest point carried by chest
    def leg(s,ankle,foot=None,pole=(.15,-1,0),toe=0,sd='LR'):
        for d in sd:
            X=s.S[d];a=np.asarray(ankle,float);h=at(X['root'],HIP);e=np.linalg.norm(a-h)-(Lt+Ls)
            if e>.004:s.err.append(f'leg{d} {e:.3f}')
            _leg(X,a,Rz(10) if foot is None else foot,pole,toe)
        return s
    def legfk(s,th,kn,ab=4,foot=0,sd='LR',toe=0,rot=None):
        """thigh flexion th (deg fwd from torso-down), knee flexion kn, abduction; foot plantarflexion"""
        for d in sd:
            X=s.S[d];R=X['root'][0] if rot is None else rot
            t=R@Ry(-ab)@Rx(-th)@np.array([0,0,-1.]);sh=R@Ry(-ab)@Rx(-th+kn)@np.array([0,0,-1.]);h=at(X['root'],HIP)
            a=h+t*Lt+sh*Ls;pole=R@Ry(-ab)@Rx(-th+kn/2)@np.array([0,-1.,0])
            _leg(X,h+(a-h)*.9995,R@Ry(-ab)@Rx(-th+kn+foot),pole,toe)
        return s
    def arm(s,grip,h,k,pole,curl=BAR,thumb=TH,sd='LR',shr=.35,wrist=False):
        for d in sd:
            X=s.S[d];RH=handR(h,k);w=np.asarray(grip,float) if wrist else wrist_for(grip,RH);e=np.linalg.norm(w-at(X['clavicle.L'],SH))-(Lu+Lf)
            if e>.004:s.err.append(f'arm{d} {e:.3f}')
            _arm(X,w,pole,RH,curl,thumb,shr)
        return s
    def armfk(s,u,f,k,curl=BAR,thumb=TH,sd='LR',h=None,shr=.35):
        """explicit world directions (side space) for upper arm and forearm"""
        for d in sd:
            X=s.S[d];u_,f_=N(u),N(f);sh=at(X['clavicle.L'],SH);w=sh+u_*Lu+f_*Lf;p=sh+u_*Lu-(sh+w)/2
            if np.linalg.norm(p)<.02:p=np.cross(f_,np.asarray(k,float))
            _arm(X,sh+(w-sh)*.9995,p,handR(f_ if h is None else h,k),curl,thumb,shr)
        return s
    def grip(s,sd='L'):
        X=s.S[sd]['wrist.L'];p=at(X,GRIP);return p if sd=='L' else mv(p)
    def hand(s,sd='L'):
        """4x4-ish frame of bar in the hand: origin, x axis = bar axis"""
        X=s.S[sd]['wrist.L'];o,k,n=at(X,GRIP),X[0]@k0,X[0]@n0
        if sd=='R':o,k,n=mv(o),-mv(k),mv(n)
        return np.stack([k,n,np.cross(k,n)],1),o
    def out(s):
        o={k:v for k,v in s.T.items()}
        for d in'LR':
            for k,v in s.S[d].items():
                if k.endswith('.L'):o[k[:-1]+d]=v if d=='L' else mir(v)
        return o
I3=np.eye(3)
