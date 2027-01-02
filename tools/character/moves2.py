# every move: f(s)->(Pose, props{name:(R,t)|(p,q) for cables}); meta below
from rig2 import *
X1=(1,0,0);UP=(0,0,1);DN=(0,0,-1);FW=(0,-1,0);BK=(0,1,0)
std=lambda p,w=.13,y=0:p.leg((w,y,AZ),Rz(12))
def db(p):return {'dbL':p.hand('L'),'dbR':p.hand('R')}
BT=.44   # bench top
SUP=BT+.088  # hip centre height lying supine
def supine(flex=-6,clav=(-2,-10),head=6):
    p=Pose((0,0,SUP),-90,flex,0,head,clav=clav);return p.leg((.27,-.44,AZ),Rz(14),(.25,-.6,1))
def bench_press(s):
    p=supine(-10);sy=p.sh()[1];g=np.array([.37,L(sy-.01,sy-.135,s),L(p.sh()[2]+.535,p.cp((0,-.135,1.30))[2]+.022,s)])
    p.arm(g,(0,.06,1),X1,(.9,-.55,-.7));return p,{'bar':(I3,np.array([0,g[1],g[2]]))}
def incline(s):
    a=-52;p=Pose((0,0,BT+.115),a,-6,0,6,clav=(-2,-10));p.leg((.27,-.42,AZ),Rz(14),(.3,-.7,1))
    sh=p.sh();t=sh+np.array([-.02,-.03,.575]);b=sh+np.array([.155,-.115,.115]);g=L(t,b,s);g[0]+=.05*np.sin(np.pi*s)
    p.arm(g,(0,.02,1),X1,(.9,-.45,-.7));return p,db(p)
def fly(s):
    p=supine(-8);a=np.radians(L(8,78,s));b=np.radians(L(14,30,s));u=(np.sin(a),-.12,np.cos(a));f=(np.sin(a-b),-.10,np.cos(a-b))
    p.armfk(u,f,(0,-1,0));return p,db(p)
def crossover(s):
    p=Pose((0,.02,.91),L(8,14,s),4,0,-8,clav=(0,L(-8,16,s)));p.leg((.12,-.16,AZ),Rz(8),sd='L');p.leg((.12,.26,AZ+.03),Rz(8)@Rx(14),sd='R',toe=-14)
    a=np.radians(L(82,16,s));u=N((np.sin(a),L(.10,-.62,s),-np.cos(a)*.9+L(.25,0,s)));f=N(L(np.array([.90,-.30,.02]),np.array([-.16,-.62,-.72]),s))
    p.armfk(u,f,np.cross(f,(-1,0,0)) if 0 else (0,.9,-.5),curl=BAR)
    gl,gr=p.grip('L'),p.grip('R');return p,{'cabL':(np.array([1.02,.12,1.98]),gl),'cabR':(np.array([-1.02,.12,1.98]),gr),'hdL':p.hand('L'),'hdR':p.hand('R')}
def dips(s):
    bz=1.22;le=L(8,26,s);p=Pose((0,0,1),le,4,0,-4,clav=(L(-6,4,s),0));sh=p.sh();tz=L(bz+.575,bz+.265,s);ty=L(.0,-.12,s)
    p=Pose((0,ty-sh[1],1+tz-sh[2]),le,4,0,-4,clav=(L(-6,4,s),0));p.arm((.27,0,bz+.02),DN,(0,1,0),(.35,1,.1))
    p.legfk(L(8,14,s),L(75,85,s),3,foot=28);return p,{}
def row_bb(s):
    p=Pose((0,.20,.80),52,2,0,-22,clav=(0,L(8,-16,s)));p.leg((.13,0,AZ),Rz(10),(.18,-1,0));sh=p.sh()
    g=L(np.array([.30,sh[1]+.02,sh[2]-.59]),np.array([.30,sh[1]+.20,sh[2]-.245]),s);p.arm(g,(.0,L(.05,.15,s),-1),X1,(.35,1,.5))
    return p,{'bar':(I3,np.array([0,g[1],g[2]]))}
def pulldown(s):
    p=Pose((0,0,.60),L(-6,-16,s),-4,0,L(-4,4,s),clav=(L(18,-6,s),L(0,-10,s)));p.leg((.17,-.40,AZ),Rz(8),(.1,-.3,1));sh=p.sh()
    g=L(np.array([.40,sh[1]-.10,sh[2]+.50]),np.array([.40,sh[1]-.16,sh[2]+.02]),s);p.arm(g,(.06,0,1),X1,(.55,.5,-1))
    return p,{'lat':(I3,np.array([0,g[1],g[2]])),'cab':(np.array([0,-.30,2.28]),np.array([0,g[1],g[2]+.05]))}
def cable_row(s):
    p=Pose((0,0,.390),L(12,-5,s),L(5,-3,s),0,L(-10,0,s),clav=(0,L(16,-16,s)));p.leg((.10,-.72,.33),Rx(-62),(.15,-.1,1));sh=p.sh()
    g=L(np.array([.055,sh[1]-.55,.72]),np.array([.055,-.245,.70]),s);p.arm(g,(0,-1,L(-.3,.15,s)),(0,-.25,-1),(.35,.3,-1))
    c=g*[0,1,1];return p,{'vh':(I3,c),'cab':(np.array([0,-1.22,.62]),c+[0,-.10,0])}
def pullup(s):
    bz=2.28;gx=.34;p0=lambda z:Pose((0,.02,z),L(0,-10,s),L(0,-5,s),0,L(-8,-6,s),clav=(L(20,-6,s),L(0,-8,s)))
    sh=p0(1).sh();tz=L(bz-.565,bz-.215,s);p=p0(1+tz-sh[2]);p.arm((gx,0,bz),(.05,0,1),X1,(.6,.5,-1));p.legfk(L(-4,4,s),L(48,62,s),3,foot=25);return p,{}
def row_db(s):
    # right arm works, left hand + left knee on bench
    p=Pose((0,.12,.80),74,-4,L(0,8,s),-16,clav=(4,6),clavR=(0,L(12,-14,s)));p.leg((.115,.60,BT+.075),Rx(80),(0,-.6,-1),toe=0,sd='L');p.leg((.34,.16,AZ),Rz(12),(.3,-1,0),sd='R')
    p.arm((.17,-.44,BT+.035),(0,-1,0),X1,(.3,1,.2),FLAT,(0,0,0),sd='L',wrist=True)
    sh=p.sh('R');g=L(sh+np.array([.02,.0,-.60]),sh+np.array([.05,.26,-.20]),s);p.arm(g,(0,L(0,.12,s),-1),(0,1,0),(.15,1,.6),sd='R');return p,{'dbR':p.hand('R')}
def front_squat(s):
    hz=L(.915,.455,s);le=L(3,24,s);FR=np.array([0,-.128,1.425])
    T=lambda y:Pose((0,y,hz),le,L(0,2,s),0,L(0,-16,s),clav=(8,14))
    y=-.065-T(0).cp(FR)[1];p=T(y);b=p.cp(FR);p.leg((.185,0,AZ),Rz(20),(.45,-1,0));p.arm(b+[.245,-.004,.004],p.c((-.05,.75,.62)),X1,p.c((.35,-1,-.15)),(48,60,40));return p,{'bar':(I3,b)}
def rdl(s):
    le=L(0,62,s);kn=L(176,153,s);d=np.sqrt(Lt**2+Ls**2-2*Lt*Ls*np.cos(np.radians(kn)));by=L(-.135,-.105,s)
    T=lambda y,z:Pose((0,y,z),le,0,0,L(0,-20,s),clav=(0,L(0,6,s)))
    off=L(.115,.0,s);y=by+off-T(0,0).sh()[1];z=AZ+np.sqrt(d*d-y*y-.017**2);p=T(y,z);p.leg((.125,0,AZ),Rz(8),(.12,-1,0));sh=p.sh();gx=.255
    zb=sh[2]-.6
    for _ in range(25):
        h=N((gx-sh[0],by-sh[1],zb-sh[2]));w=wrist_for((gx,by,zb),handR((h[0]*.5,h[1],h[2]),X1));zb-=((Lu+Lf)*.996-np.linalg.norm(w-sh))*.9
    p.arm((gx,by,zb),(h[0]*.5,h[1],h[2]),X1,(.5,1,0));return p,{'bar':(I3,np.array([0,by,zb]))}
LPH=np.array([0,0,.44])
def leg_press(s):
    p=Pose(LPH,-48,8,0,14,clav=(-2,0));d=N((0,-.72,.70));e=L(.845,.50,s);a=p.hip()+d*e;a[0]=.17;off=np.array([0,.06,-.05]);p.leg(a+off*s,Rx(-134)@Rz(10),(.35,.9,.7))
    p.arm((.30,-.02,.40),(0,-.5,-.85),(0,1,-.4),(.5,1,.2));c=a+off*s-Rx(-134)@np.array([0,0,AZ-FL]);return p,{'sled':(I3,c*[0,1,1])}
def lunge(s):
    # s in [-1,1]: sign picks the leading leg
    sd,ot=('L','R') if s>=0 else ('R','L');q=abs(s);st=min(q/.5,1);st=ss(st);dn=ss(max((q-.35)/.65,0))
    p=Pose((0,L(0,-.30,st),L(.915,.50,dn)-.02*st),L(1,7,dn),0,0,-2);p.leg((.10,L(0,-.60,st),AZ+.10*np.sin(np.pi*st)),Rz(6),(.08,-1,0),sd=sd)
    ba=key(dn,[(0,0),(1,48)]);B=np.array([.10,BALL[1]-AN[1]+AN[1],.02]);R=Rx(ba*max(st,0)+12*st*(1-dn));ank=np.array([.10,-.14,.028])-R@(BALL-AN);p.leg(ank,R,(.05,-1,-.1),sd=ot,toe=-(ba*st+12*st*(1-dn)))
    p.armfk((.20,.06,-1),(.12,-.12,-1),(0,1,0));return p,db(p)
def legext(s):
    p=Pose((0,0,.60),-12,0,0,8);h=p.hip();k=h+np.array([.03,-.415,-.015]);an=np.radians(L(-2,80,s));a=k+np.array([0,-np.cos(np.radians(L(88,4,s))),-np.sin(np.radians(L(88,4,s)))])*Ls
    p.leg(a,Rx(-L(0,78,s)),(.0,-.5,1));p.arm((.27,.02,.55),(0,-.1,-1),(0,1,0),(.4,1,0));sh=a+(k-a)*.14;d=N(a-k);nn=np.array([0,d[2],-d[1]]);pad=sh*[0,1,1]-np.array([0,-nn[1],-nn[2]])*.0+np.cross((1,0,0),d)*-.085
    return p,{'pad':(I3,pad*[0,1,1]),'lev':(k*[0,1,1]+[.0,0,0],pad*[0,1,1])}
def legcurl(s):
    p=Pose((0,0,BT+.125),90,-4,0,-14,clav=(10,0));h=p.hip();k=h+np.array([0,.40,-.055]);k=h+N(k-h)*Lt;t=np.radians(L(4,112,s));a=k+np.array([0,np.cos(t),np.sin(t)])*Ls
    p.leg(a,Rx(90+L(4,112,s)*1-12),(0,0,-1) if s<.15 else (0,-.4,-1));p.arm((.25,-.62,BT-.10),(-.1,-.3,-1),(0,1,-.1),(.8,.6,0));d=N(a-k);pad=(a-d*.05)+np.cross((1,0,0),d)*.085;return p,{'pad':(I3,pad*[0,1,1]),'lev':(k*[0,1,1],pad*[0,1,1])}
def bulgarian(s):
    p=Pose((0,L(-.10,-.02,s),L(.885,.52,s)),L(6,20,s),0,0,L(-2,-10,s));p.leg((.10,-.22,AZ),Rz(6),(.1,-1,0),sd='L');p.leg((.11,.60,L(BT+.145,BT+.052,s)),Rx(L(128,166,s)),(.05,-.6,-1),sd='R')
    p.armfk((.20,.02,-1),(.10,-.06,-1),(0,1,0));return p,db(p)
def calf(s):
    b=.10;r=L(-16,38,s);R=Rx(r);B=np.array([.10,-.155,b+.035]);a=B-R@(BALL-AN);a[0]=.10;z=a[2]+.858
    p=Pose((0,a[1]+.0,z),1,0,0,0);p.leg(a,R,(0,-1,0),toe=-r);p.armfk((.20,.04,-1),(.08,-.08,-1),(0,1,0));return p,db(p)
def press(s):
    p=Pose((0,0,BT+.105),-8,-3,0,2,clav=(L(2,16,s),0));p.leg((.24,-.42,AZ),Rz(14),(.25,-.5,1));sh=p.sh();g=L(sh+np.array([.155,-.055,.13]),sh+np.array([.02,-.02,.585]),s);g[0]+=.05*np.sin(np.pi*s)
    p.arm(g,(0,0,1),X1,(1,-.25,-.9));return p,db(p)
def arnold(s):
    p=Pose((0,0,BT+.105),-8,-3,0,2,clav=(L(2,16,s),L(10,0,s)));p.leg((.24,-.42,AZ),Rz(14),(.25,-.5,1));sh=p.sh();g=key(s,[(0,sh+np.array([-.05,-.225,.06])),(.5,sh+np.array([.14,-.08,.20])),(1,sh+np.array([.02,-.02,.585]))])
    a=np.radians(180*(1-ss(min(s/.62,1))));k=(np.cos(a),-np.sin(a),0);p.arm(g,(0,0,1),k,key(s,[(0,(.15,-1,-1)),(.5,(1,-.3,-.9)),(1,(1,-.2,-.5))]));return p,db(p)
def lateral(s):
    p=std(Pose((0,0,.918),L(3,5,s),0,0,-3,clav=(L(-2,8,s),0)));a=np.radians(L(10,88,s));u=(np.sin(a),-.16,-np.cos(a));b=a+np.radians(-L(2,7,s));f=(np.sin(b),-.34,-np.cos(b));p.armfk(u,f,(0,1,L(0,.12,s)));return p,db(p)
def frontraise(s):
    p=std(Pose((0,.01,.918),L(2,-3,s),0,0,0));a=np.radians(L(6,90,s));u=(.10,-np.sin(a),-np.cos(a));b=a+np.radians(8);f=(.02,-np.sin(b),-np.cos(b));p.armfk(u,f,(1,0,0));return p,db(p)
def rearfly(s):
    p=Pose((0,.22,.80),66,0,0,-24,clav=(0,L(12,-16,s)));p.leg((.13,0,AZ),Rz(8),(.15,-1,0));a=np.radians(L(4,84,s));u=(np.sin(a),-.05,-np.cos(a));b=a-np.radians(18);f=(np.sin(b),-.10,-np.cos(b));p.armfk(u,f,(0,1,0));return p,db(p)
def bbcurl(s):
    p=std(Pose((0,.005,.918),L(0,-2,s),0,0,2));sh=p.sh();e=N((.16,L(.06,-.15,s),-1));t=np.radians(L(24,136,s));f=(L(.06,-.02,s),-np.sin(t),-np.cos(t));p.armfk(e,f,(-1,0,0));g=p.grip();return p,{'sbar':(I3,g*[0,1,1])}
def hammer(s):
    p=std(Pose((0,.005,.918),L(0,-1.5,s),0,0,2));e=N((.16,L(.07,-.12,s),-1));t=np.radians(L(12,134,s));f=(.05,-np.sin(t),-np.cos(t));p.armfk(e,f,(-.05,np.cos(t),-np.sin(t)));return p,db(p)
def pushdown(s):
    p=std(Pose((0,.06,.905),14,0,0,-6));e=N((.14,L(-.20,-.10,s),-1));t=np.radians(L(118,16,s));f=(-.06,-np.sin(t),-np.cos(t));p.armfk(e,f,(1,0,0));g=p.grip()*[0,1,1];return p,{'pbar':(I3,g),'cab':(np.array([0,-.62,2.05]),g)}
def skull(s):
    p=supine(-6,clav=(0,8));sh=p.sh();e=N((-.02,L(.02,.20,s),1));t=np.radians(L(0,112,s));f=(L(-.02,-.04,s),np.sin(t),np.cos(t));p.armfk(e,f,(1,0,0));g=p.grip()*[0,1,1];return p,{'sbar':(I3,g)}
def ohext(s):
    p=Pose((0,0,BT+.105),-4,-3,0,4,clav=(22,4));p.leg((.24,-.42,AZ),Rz(14),(.25,-.5,1));e=N((-.10,L(-.05,-.18,s),1));t=np.radians(L(8,124,s));f=(L(-.24,-.27,s),np.sin(t),np.cos(t))
    p.armfk(e,f,(.95,L(.0,-.0,s),.3),curl=(40,40,25));g=(p.grip('L')+p.grip('R'))/2;fd=N(np.array(f)*[0,1,1]);R=np.stack([fd,(1,0,0),np.cross(fd,(1,0,0))],1);return p,{'db1':(R,g+fd*.03)}
def plank(s):
    br=np.sin(2*np.pi*s);ank=np.array([.09,.80,.155]);h=.262;ph=5.5
    r=np.radians(ph);Lb=HIP[2]-AN[2];RF=Rx(74);ball=np.array([.09,.80,.022]);ank=ball-RF@(BALL-AN);p=Pose((0,ank[1]-Lb*np.cos(r),ank[2]+Lb*np.sin(r)+.045+.004*br),90-ph+1,4+1.2*br,0,-10,clav=(0,8+2*br))
    p.leg(ank,RF,(0,-.2,-1),toe=-68);sh=p.sh();e=np.array([.19,sh[1]+.02,.03+FL+.012]);ey=sh+N(e-sh)*Lu;f=np.array([-.22,-1,-.02]);w=ey+N(f)*Lf
    p.arm(w,(-.1,-1,0),(.1,0,-1),(.1,.9,-.9),FIST,TH,wrist=True);return p,{}
def crunch(s):
    p=Pose((0,0,.085+FL),-90,L(2,46,s),0,L(8,20,s));p.leg((.13,-.40,AZ),Rz(6),(.1,-.3,1));hd=at(p.T['head'],(0,.0,1.62));R=p.T['head'][0]
    p.arm(hd+R@np.array([.085,.045,.0]),R@np.array([-.75,.5,.35]),R@np.array([-.3,-.1,1])*-1,R@np.array([1,-.15,.25]),(25,35,20),(0,0,0),wrist=True);return p,{}
def twist(s):
    a=L(-38,38,s);p=Pose((0,0,.10+FL),-44,20,a,10);p.legfk(88,78,5,foot=12,rot=Rx(-44));c=p.cp((0,-.40,1.22));c=c+np.array([0,0,-.02]);R=p.chest[0]
    for sd,sg in(('L',1),('R',-1)):
        w=c+R@np.array([.118*sg,.045,0]);hh=R@np.array([.10*sg,-1,0]);kk=R@np.array([0,-.05,-1.]);po=R@np.array([.7*sg,.2,-.6])
        if sg<0:w,hh,kk,po=mv(w),mv(hh),mv(kk),mv(po)
        p.arm(w,hh,kk,po,(50,50,35),sd=sd)
    return p,{'plate':(R,c-R@np.array([0,.0,0]))}
def hlr(s):
    bz=2.28;p0=lambda z:Pose((0,L(0,-.03,s),z),L(0,-16,s),L(0,22,s),0,L(0,-6,s),clav=(18,0));sh=p0(1).sh();p=p0(1+bz-.572-sh[2]);p.arm((.24,0,bz),UP,X1,(.6,.6,-1));p.legfk(L(0,74,s),L(6,14,s),2,foot=22);return p,{}
def climber(s):
    # loop phase
    def one(t):
        t%=1;q=.5-.5*np.cos(2*np.pi*t);return q
    a,b=one(s),one(s+.5);bob=.008*np.cos(4*np.pi*s);ball=np.array([.10,.80,.022]);RF=Rx(70);ank=ball-RF@(BALL-AN);ph=18;r=np.radians(ph);Lb=(HIP[2]-AN[2])*.985;p=Pose((0,ank[1]-Lb*np.cos(r),ank[2]+Lb*np.sin(r)+.02+bob),90-ph,4,0,-20,clav=(0,-6))
    for sd,q in(('L',a),('R',b)):
        q=ss(q);f=np.array([.10,L(ank[1],p.hip()[1]+.22,q),L(ank[2],.235,q)+.05*np.sin(np.pi*q)]);p.leg(f,Rx(L(70,62,q)),(.12,-.9,-.6),toe=-L(64,10,min(q*3,1)),sd=sd)
    sh=p.sh();p.arm((.235,sh[1]-.01,.035+FL),(-.1,-1,0),X1,(.7,1,.2),FLAT,(0,0,0),wrist=True);return p,{}
def bridge(s):
    hz=L(.088+FL,.335,s);pt=L(-90,-90-30,s);p=Pose((0,0,0),pt,L(0,22,s),0,L(4,28,s),clav=(-4,-6));up=p.cp((0,.0,1.40));p=Pose((0,.47-up[1],hz),pt,L(0,22,s),0,L(4,28,s),clav=(-4,-6))
    dz=p.cp((0,.075,1.38))[2]-(FL+.012);p=Pose((0,.47-up[1],hz-dz*s),pt,L(0,22,s),0,L(4,28,s),clav=(-4,-6));p.leg((.13,-.40,AZ),Rz(6),(.1,-.3,1));p.arm((.33,-.02,.03+FL),(0,-1,-.02),X1,(.5,.3,.25),FLAT,(0,0,0),wrist=True);return p,{}
def hipthrust(s):
    hz=L(.24,.50,s);pt=L(-48,-90,s);T=lambda z,y:Pose((0,y,z),pt,L(6,2,s),0,L(20,28,s));bk=T(0,0).cp((0,.075,1.27));p=T(BT+.01-bk[2],.44-bk[1]);p.leg((.18,-.40,AZ),Rz(12),(.2,-.3,1));b=at(p.T['root'],(0,-.155,.955));p.arm(b+[.30,0,0],N((.0,-.75,-.5)),X1,(.8,.4,.2));return p,{'bar':(I3,b)}
def swing(s):
    # s 0 = backswing, 1 = top
    le=L(58,-3,ss(s));kn=L(132,177,ss(s));d=np.sqrt(Lt**2+Ls**2-2*Lt*Ls*np.cos(np.radians(kn)));y=L(.27,0,ss(s));p=Pose((0,y,AZ+np.sqrt(d*d-y*y-.009)),le,0,0,L(-24,2,s),clav=(0,8));p.leg((.20,0,AZ),Rz(18),(.3,-1,0))
    a=np.radians(L(-46,84,s));u=N((-.20,-np.sin(a),-np.cos(a)));f=N((-.26,-np.sin(a),-np.cos(a)));p.armfk(u,f,(1,0,0));g=(p.grip('L')+p.grip('R'))/2;fd=N((0,-np.sin(a*1.03),-np.cos(a*1.03)));R=np.stack([(1,0,0),np.cross(-fd,(1,0,0)),-fd],1);return p,{'kb':(R,g)}
def jack(s):
    q=.5-.5*np.cos(2*np.pi*s);air=.07*np.sin(2*np.pi*s)**2;w=L(.085,.40,q);z=np.sqrt(.845**2-(w-.108)**2)+AZ-.005;p=Pose((0,0,z+air),2,0,0,0,clav=(L(0,18,q),0));pl=32*min(air/.05,1);p.leg((w,0,AZ+air+.035*min(air/.05,1)),Rz(10)@Rx(pl),(.25,-1,0),toe=-pl*.5)
    a=np.radians(L(10,166,q));p.armfk((np.sin(a),-.08,-np.cos(a)),(np.sin(a+.12),-.14,-np.cos(a+.12)),(0,1,0),curl=RELAX,thumb=(0,10,10));return p,{}
def run(s):
    bob=.022*np.cos(4*np.pi*(s-.05));p=Pose((0,0,.905+bob),9,0,7*np.sin(2*np.pi*s),-6,clav=(0,0))
    def legs(t,sd):
        t%=1;th=key(t,[(0,26),(.35,-22),(.52,-8),(.78,58),(1,26)]);kn=key(t,[(0,14),(.14,34),(.35,14),(.60,108),(.80,82),(1,14)]);ft=key(t,[(0,-4),(.2,-12),(.38,34),(.6,26),(.85,0),(1,-4)]);p.legfk(float(th),float(kn),1,foot=float(ft),sd=sd,rot=I3,toe=float(key(t,[(0,0),(.22,0),(.34,-26),(.44,0),(1,0)])))
    legs(s,'L');legs(s+.5,'R')
    for sd,t in(('L',s+.5),('R',s)):
        a=np.radians(-4+34*np.cos(2*np.pi*(t-.0)));u=(.16,-np.sin(a),-np.cos(a));b=a+np.radians(92);p.armfk(u,(-.18,-np.sin(b),-np.cos(b)),(-.05,np.cos(b),-np.sin(b)),FIST,sd=sd)
    lo=min(at(p.S[d]['foot.L'],q)[2] for d in'LR' for q in(BALL*[1,1,0],(.2,.03,0)))
    return p,{'_lo':lo}
def rope(s):
    q=max(np.sin(2*np.pi*s-.9),0);air=.055*q;pl=8+24*min(q*2,1);p=Pose((0,0,.90+air-.008*(1-q)),3,0,0,-2);R=Rz(6)@Rx(pl);B=np.array([.085,-.14,.028+air]);p.leg(B-R@(BALL-AN),R,(.1,-1,0),toe=-pl*(1-min(q*2,1)))
    w=2*np.pi*s;c=.02;p.armfk((.28,.10,-1),(.62,-.52+c*np.cos(w),-.18+c*np.sin(w)),(.0,.5,-.9));return p,{'rope':(p.grip('L'),p.grip('R'),w)}
BK_=[0,.10,.22,.34,.46,.58,.70,.80,.90,1]
def burpee(s):
    g=lambda *v:key(s,list(zip(BK_,v)))
    # stand, squat-hands, plank, chest down, plank, squat-hands, stand-load, jump, land, stand
    pel=g((0,0,.915),(0,.16,.44),(0,.02,.50),(0,-.035,.20),(0,.02,.50),(0,.16,.44),(0,.10,.72),(0,0,1.10),(0,.04,.84),(0,0,.915))
    pit=float(g(0,52,72,84,72,52,24,0,10,0));fl=float(g(0,18,2,0,2,18,2,-4,0,0));hd=float(g(0,-22,-16,-16,-16,-22,-10,-6,-4,0));cl=float(g(0,0,0,0,0,0,0,20,0,0))
    RF=Rx(70);b2=np.array([.12,.80,.022]);pa=b2-RF@(BALL-AN);p=Pose(pel,pit,fl,0,hd,clav=(cl,0))
    fa=g((.14,0,AZ),(.16,0,AZ+.045),pa,pa,pa,(.16,0,AZ+.045),(.15,0,AZ),(.12,0,AZ+.255),(.15,0,AZ),(.14,0,AZ));fp=float(g(0,22,70,74,70,22,0,38,0,0));tp=float(g(0,-22,-64,-68,-64,-22,0,0,0,0))
    if .10<s<.22 or .46<s<.58:fa=fa+np.array([0,0,.05*np.sin(np.pi*((s-.10)/.12 if s<.3 else (s-.46)/.12))])
    p.leg(fa,Rz(8)@Rx(fp),(.5,-1,-.1 if pit>60 else .1),toe=tp);sh=p.sh();fw=np.array([.25,-.42,.035+FL])
    wr=g(sh+[.05,-.08,-.50],fw,fw,fw,fw,fw,sh+[.10,.28,-.38],sh+[.03,-.02,.50],sh+[.10,-.20,-.40],sh+[.05,-.08,-.50])
    h=g((0,-.1,-1),(-.1,-1,0),(-.1,-1,0),(-.1,-1,0),(-.1,-1,0),(-.1,-1,0),(0,.3,-1),(0,0,1),(0,-.5,-1),(0,-.1,-1));k=g((0,1,0),X1,X1,X1,X1,X1,(0,1,.3),(0,1,0),(.2,1,-.4),(0,1,0))
    po=g((.3,1,0),(.7,1,.3),(.7,1,.3),(.75,1,.35),(.7,1,.3),(.7,1,.3),(.4,1,.4),(.8,-.3,-.5),(.5,1,0),(.3,1,0));on=float(g(0,1,1,1,1,1,0,0,0,0));p.arm(wr,h,k,po,tuple(L(np.array(RELAX),np.array(FLAT),on)),(0,0,0),wrist=True);return p,{}
def facepull(s):
    p=std(Pose((0,.05,.915),L(-2,-7,s),0,0,0,clav=(4,L(12,-16,s))));sh=p.sh();g=L(np.array([.05,sh[1]-.57,sh[2]+.10]),np.array([.20,sh[1]-.12,sh[2]+.20]),s);p.arm(g,L(np.array([0,-1,.1]),np.array([.25,-.25,1]),s),L(np.array([0,0,-1.]),np.array([.85,.4,-.2]),s),(1,.15,L(-.5,.0,s)));c=np.array([0,min(g[1]-.06,sh[1]-.24),g[2]-.01]);return p,{'cab':(np.array([0,-1.15,1.62]),c),'ropL':(c,p.grip('L')),'ropR':(c,p.grip('R'))}
def curl(s):
    p=std(Pose((0,.005,.918),L(0,-1.5,s),0,0,2,clav=(-2,L(4,0,s))));t=np.radians(L(14,138,s));f=N((.10,-np.sin(t),-np.cos(t)));q=ss(min(s/.55,1))*np.pi/2*.93;p.armfk((.16,L(.07,-.14,s),-1),f,(-np.sin(q),np.cos(q),0));return p,db(p)
# name:(fn, primary, secondary, camera(loc,target,width), static props, mode)
F34=lambda tz,w,a=36,el=.35,ty=0:((-4*np.sin(np.radians(a)),-4*np.cos(np.radians(a)),tz+el),(0,ty,tz),w)
MV={
'bench-press':(bench_press,'pecs triceps','fdelt',((-3.5,-2.3,2.1),(0,.12,.66),2.3),'bench rack','dn'),
'incline-dumbbell-press':(incline,'pecs fdelt','triceps',((-3.3,-2.7,1.6),(0,.02,.78),2.35),'incline','dn'),
'dumbbell-fly':(fly,'pecs','fdelt',((-2.6,-3.3,2.3),(0,.14,.64),2.35),'bench','dn'),
'cable-crossover':(crossover,'pecs','fdelt',((-1.5,-4.2,1.5),(0,-.05,1.05),2.95),'towers','up'),
'dips':(dips,'pecs triceps','fdelt',((-2.9,-3.3,1.7),(0,.0,1.16),2.75),'dipbars','dn'),
'barbell-row':(row_bb,'lats traps','biceps erectors reardelt',((-3.3,2.9,1.5),(0,-.02,.72),2.3),'','up'),
'lat-pulldown':(pulldown,'lats','biceps traps',((-2.3,3.6,1.7),(0,-.12,1.14),2.95),'pulldown','up'),
'seated-cable-row':(cable_row,'lats traps','biceps reardelt',((-3.6,2.3,1.5),(0,-.42,.62),2.45),'rowm','up'),
'pull-up':(pullup,'lats','biceps traps',((-1.9,3.8,1.7),(0,0,1.50),3.05),'pbar','up'),
'single-arm-dumbbell-row':(row_db,'lats','biceps traps reardelt',((-3.7,-1.5,1.35),(0,.05,.62),2.2),'bench_row','up'),
'front-squat':(front_squat,'quads glutes','adduct abs',((-3.2,-3.9,1.05),(0,0,.84),2.5),'','dn'),
'romanian-deadlift':(rdl,'hams glutes','erectors forearm',((-3.4,3.1,1.5),(0,.02,.83),2.6),'','dn'),
'leg-press':(leg_press,'quads glutes','hams adduct',((-4.2,-.9,1.5),(0,-.16,.66),2.35),'legpress','dn'),
'walking-lunge':(lunge,'quads glutes','hams adduct',((-3.7,-2.4,1.1),(0,-.22,.84),2.5),'','alt'),
'leg-extension':(legext,'quads','',((-3.9,-1.8,1.35),(0,-.18,.68),2.15),'chair','up'),
'leg-curl':(legcurl,'hams','calves',((-3.7,2.0,1.75),(0,.16,.58),2.45),'curlbench','up'),
'bulgarian-split-squat':(bulgarian,'quads glutes','hams adduct',((-3.8,-2.0,1.1),(0,.10,.82),2.5),'bench_b','dn'),
'calf-raise':(calf,'calves','',((-2.5,3.6,.95),(0,-.02,.62),1.75),'step','up'),
'shoulder-press':(press,'fdelt sdelt','triceps traps',((-2.1,-3.9,1.5),(0,-.06,1.02),2.25),'upright','up'),
'arnold-press':(arnold,'fdelt sdelt','triceps traps',((-2.1,-3.9,1.5),(0,-.06,1.02),2.25),'upright','up'),
'lateral-raise':(lateral,'sdelt','traps fdelt',((-1.3,-4.4,1.5),(0,0,1.12),2.1),'','up'),
'front-raise':(frontraise,'fdelt','sdelt pecs',((-3.0,-3.3,1.5),(0,-.1,1.12),2.0),'','up'),
'rear-delt-fly':(rearfly,'reardelt','traps',((-2.4,3.4,1.75),(0,0,.78),2.3),'','up'),
'barbell-curl':(bbcurl,'biceps','forearm',((-1.9,-4.2,1.45),(0,-.05,1.18),1.7),'','up'),
'dumbbell-curl':(curl,'biceps','forearm',((-1.9,-4.2,1.45),(0,-.05,1.215),1.56),'','up'),
'hammer-curl':(hammer,'biceps forearm','',((-1.9,-4.2,1.45),(0,-.05,1.215),1.56),'','up'),
'triceps-pushdown':(pushdown,'triceps','',((-3.9,1.4,1.5),(0,-.14,1.14),2.45),'tower','up'),
'skull-crusher':(skull,'triceps','',((-3.4,-2.6,1.6),(0,.26,.72),1.95),'bench','dn'),
'overhead-triceps-extension':(ohext,'triceps','',((-3.0,2.9,1.7),(0,.02,1.10),2.1),'lowback','dn'),
'plank':(plank,'abs','obliques fdelt quads',((-3.5,-2.0,1.0),(0,.12,.22),1.95),'mat','loop'),
'crunch':(crunch,'abs','obliques',((-3.7,-1.5,1.15),(0,.08,.22),1.75),'mat','up'),
'russian-twist':(twist,'obliques abs','',((-2.3,-3.4,1.35),(0,-.06,.40),1.65),'mat','sym'),
'hanging-leg-raise':(hlr,'abs','obliques quadsup forearm',((-3.5,-2.6,1.7),(0,-.16,1.48),2.75),'pbar','up'),
'mountain-climber':(climber,'abs quads','obliques fdelt',((-3.6,-1.9,1.05),(0,.12,.30),1.95),'mat','loop'),
'glute-bridge':(bridge,'glutes','hams erectors',((-3.8,-1.1,1.0),(0,.04,.24),1.85),'mat','up'),
'hip-thrust':(hipthrust,'glutes','hams quads',((-2.0,-3.3,2.0),(0,.08,.45),2.2),'bench_ht','up'),
'kettlebell-swing':(swing,'glutes hams','erectors sdelt',((-3.9,-1.6,1.2),(0,-.16,.84),2.5),'','swing'),
'burpee':(burpee,'quads pecs abs','triceps glutes fdelt',((-3.9,-1.7,1.35),(0,.10,.88),2.85),'','loop'),
'jumping-jack':(jack,'sdelt calves','quads adduct',((-1.2,-4.5,1.15),(0,0,1.06),2.85),'','loop'),
'treadmill-running':(run,'quads hams calves','glutes',((-3.8,-2.1,1.35),(0,0,.90),2.6),'treadmill','loop'),
'jump-rope':(rope,'calves','forearm sdelt quads',((-1.7,-4.2,1.15),(0,0,.98),2.75),'','loop'),
'face-pull':(facepull,'reardelt','traps sdelt',((-2.9,3.0,1.8),(0,-.25,1.14),2.5),'tower2','up'),
}
if __name__=='__main__':
    for n,m in MV.items():
        er=set()
        for s in np.linspace(-1 if m[5]=='alt' else 0,1,13):
            try:p,_=m[0](s);p.out();er|=set(p.err)
            except Exception as e:er.add(repr(e));import traceback;traceback.print_exc();break
        if er:print(n,sorted(er)[-4:])
