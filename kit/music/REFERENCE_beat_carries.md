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
## Brock rejected version 3 (`earworm.py`) on Jan 1 2027
"too basic, sounds like a video game loading screen". Do not use earworm.py or a synth-instrument lead again. He wants more hype, more beats, more bass, like a college football band, and it still has to fit the video. Songs do not have to sound the same from video to video.
## What Bizarre History does (measured from the 17.8M, 5.1M and 2.8M view videos, tiktok.com/@bizzarehistory.tv)
- 136 bpm in all three. The drop is at 0:05 to 0:07.
- Kick on every beat, bass note BETWEEN the kicks. That off beat bass is the jiggy part. Two bass notes trade places most of the song.
- 42 to 53 percent of the energy is under 90 Hz.
- A new layer about every 4 bars: bass and kick, then claps, then fast top end at about 0:20. The middle drops out at about 0:36 and comes back at about 0:53 while the bass keeps going.
- One or two bars of near silence at about 0:33 and again around 0:50, then it slams back.
Copy the method, never their tune or audio.
## The sound to use now : `stadium.py`, class `Stadium`. Example to copy: `episodes/music_v3/stadium_demo.py`
- Real recorded drumline, bass drums, clash cymbals, trumpets, trombones, horns and tubas in `kit/music/band` (VSCO 2 CE, CC0).
- Trombones, horns and tubas own the riff. Trumpets only punch chords and falls in the gaps. A trumpet melody is what sounded like a game.
- Few notes in the snare part when the band plays. Save the fast rolls for the drumline break, or they read as gunfire.
- Write a NEW riff for each video, and pick the flavor from the story (stadium band, New Orleans brass, balkan brass, drumline with low brass only). Keep the engine: kick, off beat bass, layers, stops.
- Drop by 0:07 unless the narrator hook needs a second or two more.
## Gate, run on the song and again on the finished mix
`python3 kit/music/score.py song.wav episodes/hist9_beer/song.mp3` and `python3 kit/music/hear.py song.wav`
- For stadium.py: dip 3 or more, low .42 or more, `hear.py` game .12 or less, electronic .35 or less. Run score.py as `song.wav:136`.
- repeat .78 or more.
- The drop is at least 4 dB over the bar before it, and quiet parts sit well under it.
- The numbers only catch mistakes. They do not say a song is good. Brock's ears and watch time decide.
## Keep evolving
Try ONE new musical idea per episode (an instrument, a fill, a different stop, a new counter tune) and write it below with the result. Keep what Brock or the numbers like, drop the rest.
| Date | Tried | Result |
|---|---|---|
| Jan 1 2027 | crowd of free voices singing the riff | dropped: the checker heard meows and trumpets |
| Jan 1 2027 | second limiter on a finished song | never: dip fell from 3.6 to 1.6 |
| Jan 1 2027 | tease, early drop, strip, bigger last chorus | rejected by Brock: too basic, video game loading screen |
| Jan 1 2027 | stadium band from real recordings over off beat bass | demo sent to Brock, waiting on his ears |
