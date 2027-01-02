"""song.py out : our own beat for this cut, for posting without the real song. the two approved blocks at Versatile's tempo (104.74 bpm), all our own notes. drop on beat 32 (the fighter), break 92 to 100 (the brother), slam on 100 (another one)"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from blocks import *
s=Song(108,104.74,13)
R1='0:E5:.7 1:G5:.45 1.5:A5:.9 3:G5:.4 3.5:E5:.9 5:D5:.45 5.5:E5:.45 6:B4:1.4';R2='0:E5:.7 1:G5:.45 1.5:A5:.9 3:B5:.4 3.5:A5:.9 5:G5:.45 5.5:D5:.45 6:E5:1.4'
F1='0:E4:.4 .75:G4:.4 1.5:A4:.8 2.5:G4:.4 3:E4:.7 4.5:D4:.4 5:E4:.7 6:B4:1.1';F2='0:E5:.4 .75:D5:.4 1.5:B4:.8 2.5:A4:.4 3:G4:.7 4.5:A4:.4 5:G4:.7 6:E4:1.1'
s.tease_funk(0,2,roll=0);s.funk(8,3,None,keys=.5);s.tease_rave(20,3);s.stop(31.45,31.97)
s.slam(32,'rave',1.1);s.rave(32,7,(R1,R2),big=1,open=(1300,2800),hg=1.05);s.stop(59.6,59.97)
s.slam(60,'funk');s.funk(60,8,(F1,F2),cow=.7);s.stop(91.5,91.97)
s.tease_funk(92,1,roll=0);s.tease_rave(96,1);s.stop(99.5,99.97)
s.slam(100,'rave',1.2);s.rave(100,1,R2,big=1,open=(2600,3800),hg=1.1);s.rave(104,1,None,big=1,at=2,open=(3800,4200));s.stop(106,106.02);s.end(106,'rave')
if __name__=='__main__':s.save(sys.argv[1],((0,.55),(8,.6),(20,.6),(31.4,.72),(32,1.05),(59,1.),(60,.98),(91,.98),(92,.6),(99,.7),(100,1.1),(108,1.1)))
