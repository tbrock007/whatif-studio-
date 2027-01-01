from keywin import make
OUT='two-hours-in-a-locker.mp4';END=('come on','out.',235)
CAPS=[('a1',["EVAN'S PLAYING","A HORROR GAME."],[.8,.8],'W',104,.12,1640),('a2',["EVAN'S BEEN","IN THIS LOCKER..."],[.5,.7],'W',104,.05,1640),('a3',["FOR TWO HOURS!"],[1],'Y',130,.05,1660),('b1',["THE MONSTER","CHECKED THE BED."],[.5,.65],'W',104,.05,1640),('b2',["CHECKED THE CLOSET."],[1],'W',104,.05,1640),('b3',["TOOK A","DAMN NAP!"],[.45,.65],'Y',130,.3,1660),('c1',["THEN HE","CLOCKED OUT."],[.35,.55],'W',104,.05,1640),('c2',["HE'S AT HIS","DAUGHTER'S RECITAL!"],[.45,.75],'Y',112,.05,1640),
('e1',["WHAT YOU'RE","HIDING FROM..."],[.5,.6],'W',120,.05,1660),('e2',["ISN'T EVEN","LOOKING FOR YOU."],[.45,.6],'W',112,.05,1660),('f1',["OPEN THE DOOR."],[1],'W',120,.05,1660)]
CAPS[8]=('e1',["THE THING YOU'RE","HIDING FROM..."],[.55,.6],'W',112,.05,1660)
cut=[0,4,8,11,14,17];CL=[(4119,.5,.53,1.4),(5360,.5,.86,1.8),(3520,.5,.47,2.0),(526,.5,.5,2.0),(4096,.5,.86,2.0),(4396,3,.28,1.6)]
window=make('h',wide=True)
