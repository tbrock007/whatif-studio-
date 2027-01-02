"""song.py out : rave leads this time. new idea : both blocks sing the same little royal motif (E E up to A, then down), so the funk sounds like the emperor and the rave sounds like the city answering him"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from blocks import *
s=Song(146,136,11);K=2
R1='0:E5:.45 .5:E5:.45 1:A5:.9 2:G5:.45 2.5:F#5:.9 3.5:D5:.4 4:E5:.7 4.75:G5:.7 5.5:F#5:.45 6:D5:.45 6.5:E5:1.4';R2='0:A5:.45 .5:A5:.45 1:G5:.9 2:F#5:.45 2.5:G5:.9 3.5:A5:.4 4:G5:.7 4.75:E5:.7 5.5:F#5:.45 6:D5:.45 6.5:E5:1.4'
F1='0:E4:.4 .5:E4:.4 1:A4:.8 2:G4:.4 2.5:E4:.8 4:B4:.4 4.5:A4:.4 5:G4:.7 6:E4:1.2';F2='.5:B4:.4 1:D5:.7 2:B4:.4 2.5:A4:.8 4:G4:.4 4.5:A4:.4 5:B4:.4 5.5:D5:.4 6:E5:1.2'
# 0 tease under the narrator, 16 rave drops with the emperor, 30 stop on KEEPS WORKING, 32 funk, 46 stop on DID NOT ASK, 48 rave for the arrest, 64 funk and the money stamp, 82 stop on BUILDS IT
s.tease_rave(0,4,K);s.stop(15.6,15.97);s.slam(16,'rave');s.rave(16,4,(R1,R2),k=K,open=(1100,2100));s.stop(30,31.97)
s.slam(32,'funk');s.funk(32,4,(F1,F2),k=K);s.stop(46,47.97)
s.slam(48,'rave');s.rave(48,2,None,k=K,open=(700,1400));s.rave(56,2,R1,k=K,at=2,open=(1400,2400));s.r.siren(50,2,.5);s.stop(63.6,63.97)
s.slam(64,'funk');s.funk(64,5,(F2,F1),k=K,cow=1);s.stop(82,95.97)
# 96 a small bass on its own, nothing at all while he dies, then a riser into the ten thousand
s.tease_funk(96,1,K,roll=0);s.stop(100,103.97);s.tease_funk(104,1,K,roll=0);s.tease_rave(108,1,K);s.stop(111.6,111.97)
s.slam(112,'rave',1.1);s.rave(112,4,(R2,R1),k=K,big=1,open=(2000,3400),hg=1.1);s.stop(128,131.97)
s.slam(132,'rave',1.1);s.rave(132,3,(R1,R2),k=K+3,big=1,open=(2800,4200),hg=1.12);s.stop(142.6,142.97);s.end(143,'rave',K+3)
if __name__=='__main__':s.save(sys.argv[1],((0,.5),(15.9,.62),(16,.94),(95.9,.94),(96,.7),(107.9,.7),(108,.6),(111.9,.75),(112,1.05),(146,1.05)))
