"""song.py out : our own DEEP track on this cut (104.74 bpm). drop on beat 32 (the fighter), break 92 to 100 (the brother), back in on 100 (another one)"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from deep import *
s=Deep(108,104.74,13);s.build(0,32,0);s.drop(32,64,0);s.drop(64,91.5,2,hit=0,cut=2300);s.cut.append((91.5,91.97));s.brk(92,100,2);s.drop(100,107,3,cut=2600)
if __name__=='__main__':s.save(sys.argv[1],((0,.72),(16,.66),(31.4,.70),(31.9,1.),(91.9,1.),(92,.62),(99.4,.75),(99.9,1.06),(108,1.06)))
