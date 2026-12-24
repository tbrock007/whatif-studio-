import sys,time; from hoop import *
def shot(n,f):
    f(); t=time.time(); sc.render.filepath=f'/tmp/hb/t_{n}.jpg'; bpy.ops.render.render(write_still=True); print('SHOT',n,round(time.time()-t,1),flush=True)
def a(): rest(); set_swish(-.09); look((.05,-1.55,-.42),(0,0,.0),34,fst=5)
def b(): rest(); set_swish(.075); look((.0,-1.25,-.55),(0,0,-.12),34,fst=5)
def c(): rest(); set_swish(.05); p=LAV.matrix_world.translation if 0 else Vector((.222,.118,-.03)); look((.34,.02,-.055),p+Vector((-.01,0,-.02)),30,f=.15,fst=11)
def d(): rest(); set_bank(.0); RIP.outputs[0].default_value=.30; RAMP.outputs[0].default_value=5; IX.outputs[0].default_value=0; IZ.outputs[0].default_value=.36; look((.80,1.05,.42),(.20,.38,.27),32,fst=5)
def e(): rest(); look((.62,.60,.36),CP+Vector((-.02,0,0)),40,fst=9)
def f(): rest(); look((.36,-.42,1.02),(.0,.27,1.0),32,fst=8)
fs=dict(a=a,b=b,c=c,d=d,e=e,f=f)
for k in sys.argv[1]: shot(k,fs[k])
