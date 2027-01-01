"""blocks_demo.py out : a full length song, funk carries the story, rave is the payoff. copy this shape, write new hooks, move the stops to the punchlines"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from blocks import *
s=Song(148,136,7)
F1='.5:B4:.4 1:D5:.4 1.5:E5:.9 3:D5:.4 3.5:B4:.4 4.5:A4:.4 5:B4:.4 5.5:G4:.4 6:E4:1.2';F2='.5:B4:.4 1:D5:.4 1.5:E5:.9 3:G5:.4 3.5:E5:.4 4.5:D5:.4 5:E5:.4 5.5:D5:.4 6:B4:.4 6.5:A4:.4 7:G4:.7'
R1='0:E5:.7 .75:E5:.7 1.5:G5:.45 2:F#5:.45 2.5:E5:1.4 4:E5:.7 4.75:D5:.7 5.5:B4:.45 6:D5:.45 6.5:E5:1.4';R2='0:G5:.7 .75:G5:.7 1.5:A5:.45 2:G5:.45 2.5:E5:1.4 4:F#5:.7 4.75:F#5:.7 5.5:G5:.45 6:F#5:.45 6.5:D5:1.4'
# 0 tease under the narrator, 12 funk drops, 44 rave takes over, 76 silence and one line from the narrator, 84 funk again, 108 rave with everything
s.tease_funk(0,3);s.stop(11.6,11.97);s.slam(12,'funk');s.funk(12,4,F1);s.funk(28,4,(F1,F2),cow=1);s.r.rise(40,3.6,1.);s.stop(43.6,43.97)
s.slam(44,'rave');s.rave(44,4,None,open=(600,1500));s.rave(60,4,(R1,R2),open=(1500,2600));s.stop(74.6,79.97)
s.tease_rave(80,1);s.stop(83.6,83.97);s.slam(84,'funk');s.funk(84,5,F2,cow=1);s.r.rise(99,4.6,1.);s.r.siren(101,2.5,.6);s.stop(103.6,103.97)
s.slam(104,'rave',1.1);s.rave(104,8,(R2,R1),big=1,open=(2200,3600),hg=1.12);s.stop(134.6,135.97);s.slam(136,'rave');s.rave(136,2,R2,k=3,big=1,open=(3000,4200),hg=1.1);s.end(144,'rave',3)
if __name__=='__main__':s.save(sys.argv[1],((0,.5),(11.9,.6),(12,1.),(103.9,1.),(104,1.06),(148,1.06)))
