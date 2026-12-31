"""guide.py : 32 bars of the hook on its own, the tune a real band gets asked to play"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from jig import *
s=Jig(sys.argv[1],60.,seed=5)
s.run(0,4,'hook',('acc','fiddle'));s.run(16,4,'hook',('acc','fiddle','clar'),double='bone');s.run(32,4,'lift',('fiddle','tpt','whistle'),double='acc');s.run(48,4,'hook',('acc','fiddle','brass'),double='bone')
s.run(64,4,'sneak',('pizz','clarlow'),ans=.7,drums=.8);s.run(80,4,'hook',('acc','fiddle','brass'),double='bone');s.run(96,4,'lift',('fiddle','tpt','whistle'),double='acc');s.run(112,4,'hook',('acc','fiddle','brass','whistle'),double='bone');s.hit(128,'Em',0,1.5,.9)
s.render(D+'/guide.wav',2.0,2.0)
