"""lobby : one percent battery, one very obvious bomb"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import cast2; HERE_=cast2.HERE_; HOTEL_SRC='FIRE=[]; NIGHT=%r; SETFN=lambda:hotel()\n'%(cast2.H2+'/night.png')+cast2.HOTEL
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2); light('POINT',(5.0,1.4,.9),(0,0,0),420,(1,.52,.20)).data.shadow_soft_size=.3; light('AREA',(0,.3,4.6),(0,.6,0),520,(1,.74,.42),2.2); light('AREA',(0,6.4,5.6),(0,3.2,1),240,(.50,.66,1.),2.); light('AREA',(-4.6,2.4,3.4),(-3.8,2.4,.6),160,(1,.78,.46),1.); light('AREA',(0,3.6,3.0),(0,6.6,3.6),260,(1,.72,.42),1.4)
light('AREA',(-1.2,-3.2,2.6),(.6,-1.05,1.3),46,(1,.84,.62),.8); BOTTLE[0]=0; AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Act(AG,'F'); BM=Bomb(); PH=Phone(); CASTN=[('agent',AG)]
CC=Matrix.Translation((-.33,-2.62,0))@Matrix.Rotation(-.10,4,'Z')
cordline([(-.70,-2.20,.90),(-.78,-1.98,.55),(-.86,-1.90,.02),(-1.6,-1.35,.017),(-1.1,-.6,.017),(-.2,-.75,.017),(.35,.3,.017),(-.5,1.4,.017),(-2.2,1.2,.017),(-3.4,2.3,.017),(-3.95,3.4,.017)])
def agent(t):
    r=cyc(WLK,t*1.12/(WLK['_v']*XS)); p=np.array([.60+.06*t,-1.05-1.12*t,r['pos'][2]*ZS]); Y=Rm(z=-.08); r['head']=tow(r['head'],r['chest']@Rm(x=.33,z=-.10),.9); FA.shape(brow=-.25,worry=-.5,smile=-.35,gaze=(-.25,-.8))
    dz=AG.pose(r,p,yaw=Y,wide=.10,hands={'R':((.075,-.36,1.33),1.,(1.,.25,-.6))},ground=True,tag=Y); FA.place(r,Y,dz,blink=.18); c,d=palm(AG,'R'); PH.e.matrix_world=Matrix.Translation(Vector(c+[.012,-.022,dz+.055]))@Matrix.Rotation(.10,4,'Z')@Matrix.Rotation(-.55+math.pi*0,4,'X')@Matrix.Rotation(math.pi,4,'Z')
    return dz,r,p
def act(k,q,w): agent(w); BM.e.matrix_world=CC; BM.time(48-w)
def c1(q,t): return (-.02,-4.45,1.30),(.03,-1.0,1.36),23,-.02
SH=[(1.,0,1.,None,c1,2.2)]
SPOTE=1500; SPOTC=(.62,.74,1.); KEYK=1.35
exec(cast2.cast.TAIL)
if __name__=='__main__': pass
