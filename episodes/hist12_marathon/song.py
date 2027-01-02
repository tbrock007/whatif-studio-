"""song.py out : funk leads. new idea : when the car breaks down the rave breaks down with it, chopped into smaller and smaller pieces until it dies"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from blocks import *
s=Song(150,136,23);K=-1
F1='0:G4:.4 .5:A4:.4 1:B4:.7 2:G4:.4 2.5:B4:.4 3:D5:.9 4.5:B4:.4 5:A4:.4 5.5:G4:.4 6:E4:1.2';F2='.5:E4:.4 1:G4:.4 1.5:B4:.9 2.5:A4:.4 3:G4:.4 3.5:A4:.4 4.5:D5:.7 5.5:B4:.4 6:G4:.4 6.5:E4:1.1'
R1='0:G5:.45 .5:E5:.45 1:G5:.45 1.5:A5:.9 2.5:G5:.45 3:E5:.9 4:D5:.45 4.5:E5:.45 5:G5:.9 6:F#5:.45 6.5:D5:1.3';R2='0:E5:.9 1:G5:.45 1.5:E5:.45 2:A5:.9 3:G5:.45 3.5:F#5:.45 4:G5:.9 5:D5:.45 5.5:F#5:.45 6:E5:1.8'
# 0 tease, 16 funk drops, 30 stop ON PURPOSE, 32 funk, 46 stop on the nap, 48 rave for the dogs, 56 funk, 60 rave in the car, 68 to 72 it breaks down, 72 funk, 82 stop
s.tease_funk(0,4,K);s.stop(15.6,15.97);s.slam(16,'funk');s.funk(16,4,(F1,F2),k=K);s.stop(30,31.97)
s.slam(32,'funk');s.funk(32,4,(F2,F1),k=K,cow=1);s.stop(46,47.97)
s.slam(48,'rave');s.rave(48,2,R1,k=K,open=(900,2000));s.stop(55.6,55.97);s.funk(56,1,F1,k=K);s.r.rise(57,2.6,.8);s.stop(59.6,59.97)
s.slam(60,'rave');s.rave(60,3,(R2,R1),k=K,open=(1300,2600));[s.stop(a,z) for a,z in((68.5,68.75),(69.25,69.5),(69.75,70.),(70.25,70.75),(71.,71.97))]
s.slam(72,'funk');s.funk(72,3,(F1,F2),k=K,cow=1);s.stop(82,95.97)
# 96 the poison : bass alone, then a riser into the finish
s.tease_funk(96,3,K,roll=0);s.stop(103.6,103.97);s.tease_rave(108,1,K);s.stop(111.6,111.97)
s.slam(112,'rave',1.1);s.rave(112,5,(R2,R1),k=K,big=1,open=(2000,3600),hg=1.1);s.stop(132,135.97)
s.slam(136,'rave',1.1);s.rave(136,3,(R1,R2),k=K+3,big=1,open=(2800,4200),hg=1.12);s.stop(146.6,146.97);s.end(147,'rave',K+3)
if __name__=='__main__':s.save(sys.argv[1],((0,.5),(15.9,.62),(16,.96),(95.9,.96),(96,.7),(107.9,.75),(108,.65),(111.9,.8),(112,1.05),(150,1.05)))
