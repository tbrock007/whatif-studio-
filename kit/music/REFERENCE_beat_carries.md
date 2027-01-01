# How the beat carries the video (measured from instagram.com/reel/DhlTkhrRNdC, 22 s, nail gun cutaway, Dec 31 2026)
- 120 bpm, so 2 beats a second. Every hard cut from 10 s on lands on a beat.
- 0-3 s: groove quiet, about -20 dB. 3.0-4.0: falls to -45 dB, near silence.
- 4.0: first shot at -11 dB, about 34 dB louder than the gap. Then it decays to -28 before the next one. Hits every 4 beats: 4, 6, 8, 10 s.
- The ACTION is the drum. Counter on screen: 1 nail a second (every 2 beats), 2 (every beat), 4 (eighths), 8 (sixteenths). The visual rate, the counter and the rhythm double together.
- 12-18 s: no big hits, the pattern just gets denser at a steady level. 18 s: slam again at full density, then a short "and every single time" tag that loops.
- Ours (hist8 Berlin) for comparison: main part sits at -11 to -12 dB almost the whole time. Stops are there, but nothing rings out and nothing accelerates.
## Rules for the next episode
1. Pick one physical action from the story that can be a drum. Its sound sits ON the grid and is mixed as the snare/kick, not as an effect over the song.
2. Near silence, then the first hit. Let it ring for 4 beats with only a thin bed.
3. Double the rate in steps, with a number on screen: 1, 2, 4, 8.
4. Leave headroom: verses about 6-8 dB under the hits.

# The three rules every short follows (instagram.com/reel/DhjUndHChTR, Dec 31 2026)
1. The hook is there on frame one. No intro, no logo. The strangest picture of the story is the first picture.
2. Something keeps changing so people stay to see how it ends. In practice : one counter on screen from the first beat to the last (BEERS SOLD, DANCING). It pops on the beat and it has to finish somewhere (60,000. or back to zero).
3. The ending makes you think of one person you know, so you send it. Last line is about "a guy we all know", never about history.

# How hist9 and hist10 are built on it
- `kit/music/action.py` : the action kit (cups, feet) and `play()` with `auto`, the level curve. That curve is what makes the drop feel big.
- `Band.finish(air=.8, drive=-1.5)` opens gaps in the band. Target a dip of 3 to 4 dB inside each beat (Rasputin is 3.4).
- `kit/music/mixkit.py` : shared effects. Effects stay under the action drums.
- Order of work : 20 to 35 s beat demo first, Brock listens, then script, scenes, render.
- Check with the level map (two numbers a beat). Single hits about 15 dB over the gaps, build, silence, riff at -10.
- Import `outback` before `berlin` in a new kit or every shirt goes blank.

# The music is the selling point (Brock, Jan 1 2027)
He wants it bumping, with a good beat and a sound that gets stuck in your head. Keep improving it on every episode.
## Start of every session
`bash kit/music/setup.sh` gets a fresh workspace ready: synth, shouts, ear check, frame tools. Nothing else to install.
## Version 3 : `earworm.py`, class `Ear`. Example to copy: `episodes/music_v3/demo.py`
1. Tease the riff in the first second, small, under the narrator.
2. First drop by about 0:10 to 0:15. Beer Night and Dancing Plague waited until 0:25. Wait longer only when the story needs it.
3. Strip back to riff, claps and feet once, so people find the tune.
4. Last chorus two notes up with a second tune under it, then the tease again so the video loops.
Same riff and band every time. Change the lead instruments, the action drum and where the stops land, so a daily channel does not sound like one song.
## Gate, run on the song and again on the finished mix
`python3 kit/music/score.py song.wav episodes/hist9_beer/song.mp3` and `python3 kit/music/hear.py song.wav`
- dip 3.3 or more (Beer Night 3.3, Dancing Plague 3.7, demo 3.9). Under 3 means go back and open gaps.
- low .64 to .78. repeat .78 or more. electronic no higher than Beer Night (.32).
- The drop is at least 4 dB over the bar before it, and quiet parts sit well under it.
- The numbers only catch mistakes. They do not say a song is good. Brock's ears and watch time decide.
## Keep evolving
Try ONE new musical idea per episode (an instrument, a fill, a different stop, a new counter tune) and write it below with the result. Keep what Brock or the numbers like, drop the rest.
| Date | Tried | Result |
|---|---|---|
| Jan 1 2027 | crowd of free voices singing the riff | dropped: the checker heard meows and trumpets |
| Jan 1 2027 | second limiter on a finished song | never: dip fell from 3.6 to 1.6 |
| Jan 1 2027 | tease, early drop, strip, bigger last chorus | passed the gate, demo sent to Brock |
