# Small example of the big world camera: dive for 2.2 s, then a normal close shot with the map behind.
# python3 look_demo.py && PG=look_demo.html OUT=look_demo A=0 B=90 node shoot6.cjs full 3
from mkbase import build
from looks import BIG
props=BIG+r'''
const BE=guy({shirt:0xff5a4a,pants:0x3d6bd6,hair:0x5b3420,band:0xffd23f});const ME=[BE];
'''
draw=r'''
const X=4000;BE.at(X,3,.1);BE.face(t>2.3?'wide':'ok',.3*Math.abs(Math.sin(t*11))*(t>2.2?1:0));
if(t<2.2)dive(t,t,2.2,[X,4.3,3],[X+1.2,5.0,15.5,44]);
else{world(t);const u=t-2.2;cam(X+1.2+u*.6,5.0,15.5-u*.6,X,4.3,3,44)}
'''
build('lag','look_demo.html',props,draw)
