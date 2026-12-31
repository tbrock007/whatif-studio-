"""jig.py : the channel hook, version 2. built from what the songs Brock loves have in common and what groove studies found:
 1 one short riff that climbs then falls, repeated, with one odd note (Bb) and one big jump
 2 medium syncopation: the riff lands 3+3+2 against a steady beat
 3 HOLES. nothing plays on the last beat of the riff, so a shout or a stomp answers it
 4 loud backbeat, bass that bounces instead of droning
 5 swing on the in-between notes
everything is one bar at a time, so an episode can restack it, stop it and change the band"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import theme;from theme import *
# (sixteenth, note, length in sixteenths)
R=lambda s:[(int(a),n,float(l)) for a,n,l in(x.split(':') for x in s.split())]
HOOK=[R('0:E5:2 3:G5:2 6:A5:1.5 8:A#5:1.5 10:B5:2'),R('0:E5:2 3:G5:2 6:A5:1.5 8:G5:1.5 10:E5:2'),R('0:E5:2 3:G5:2 6:A5:1.5 8:A#5:1.5 10:B5:2'),R('0:B5:1 2:B5:1 3:D6:3 6:B5:1.5 8:A5:1.5 10:G5:1.5 12:E5:2')]
LIFT=[R('0:E5:1.5 2:E6:3 6:D6:1.5 8:B5:1.5 10:D6:2'),R('0:A5:1 2:A5:1 3:B5:2 6:A5:1.5 8:G5:1.5 10:E5:2'),R('0:E5:1.5 2:E6:3 6:D6:1.5 8:B5:1.5 10:D6:1 11:E6:2'),R('0:D6:2 3:B5:2 6:A#5:1.5 8:A5:1.5 10:G5:1.5 12:E5:2')]
SNEAK=[R('0:E4:1 3:G4:1 6:A4:1 8:A#4:1 10:B4:1'),R('0:E4:1 3:G4:1 6:A4:1 8:G4:1 10:E4:1'),R('0:E4:1 3:G4:1 6:A4:1 8:A#4:1 10:B4:1'),R('0:B4:1 3:A#4:1 6:A4:1 8:G4:1 10:F#4:1 12:E4:1')]
CHD=dict(hook=('Em','Em','Am','B7'),lift=('Em','Am','Em','B7'),sneak=('Em','Em','Am','B7'));TUNE=dict(hook=HOOK,lift=LIFT,sneak=SNEAK)
BASS=((0,0,2.6,1.),(3,0,1.4,.9),(6,12,1.2,.85),(10,0,1.6,.72),(14,7,1.4,.85))     # sixteenth, semitones above the root, length, level
OCT=dict(glock=12,bassoon=-24,bone=-24,clarlow=-12,brass=-12,whistle=12,pizz=-12,marimba=-12,bsax=-12,harm=0)
class Jig(Song):
    swing=.075
    def at(s,b,i):return b+i/4+(s.swing if i%2 else 0)
    def bar(s,b,i,part='hook',k=0,lead=('acc','fiddle'),ans=1,n=16,drums=1,chop=1,bass=1,double=0,fill=0):
        m=TUNE[part][i%4];r,v=CH[CHD[part][i%4]]
        for l in lead:
            for a,nn,d in m:
                if a<n:s.add(l,s.at(b,a),d/4*.86,P(nn)+OCT.get(l,0)+k,114+(8 if a in(0,3,10) else 0));
        if double:[s.add(double,s.at(b,a),d/4*.8,P(nn)-12+k,108) for a,nn,d in m if a<n]
        if bass:
            for a,o,d,g in BASS:
                if a<n:s.bass.append((s.at(b,a),d/4,r+o+k,g*bass));s.add('upr',s.at(b,a),d/4,r+o+k,124);s.add('tuba',s.at(b,a),d/4*.8,(r if r>=35 else r+12)+(o if o<12 else 0)+k,100 if a in(0,6,10) else 78)
        if drums:
            for a,g in((0,1.25),(4,1.),(8,1.15),(12,1.)):
                if a<n:s.kick.append((s.at(b,a),g*drums))
            for a in(4,12):
                if a<n:s.clap.append((b+a/4,1.45*drums));s.add('kit',b+a/4,.2,38,int(112*drums))
            for a,g in((2,96),(3,46),(6,104),(7,50),(10,84),(14,100),(15,56)):
                if a<n:s.add('kit',s.at(b,a),.1,70,int(g*drums));(a in(2,6,14)) and s.add('kit',s.at(b,a),.1,69,int(g*.9*drums))
        if chop:
            for a,g in((2,86),(6,112),(14,104)):
                if a<n:[(s.add('stab',s.at(b,a),.20,P(x)+k,g),s.add('chunk',s.at(b,a),.18,P(x)+k,g-6)) for x in v]
        if ans and n>12:                                           # the answer in the hole: a shout one time, horns the next
            if i%2==0:s.hey(b+3,1.15*ans);s.hey(b+3.5,.8*ans)
            else:[s.add('brass',b+q,.22,P(x)+k,116) for q in(3,3.5) for x in v[:2]]
        if fill:[s.add('kit',b+3+j/4,.1,x,100+6*j) for j,x in enumerate((38,45,43,41))]
    def run(s,b,n,part='hook',lead=('acc','fiddle'),k=0,at=0,**kw):
        for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
    def stop(s,b,g=1.2,k=0,hold=1.35,c='B7'):s.hit(b,c,k,g,.3);s.mute.append((b+.6,b+.6+hold))
