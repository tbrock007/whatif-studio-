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
## START HERE. From Jan 3 2027 the default is DEEP, see the DEEP section at the end of this file. Rave and funk below are for loud, silly stories
## THE RAVE AND FUNK BLOCKS, settled by Brock on Jan 1 2027
On Beat B (rave) and Beat C (funk): "perfect. Definitely use those as the two building blocks for each video's music, exactly what I was looking for."
Every video's song is built from those two blocks with `kit/music/blocks.py`. Copy `episodes/music_v3/blocks_demo.py`. Hear the approved originals in `episodes/music_v3/beat_b.mp3` and `beat_c.mp3`. If a skill or an older note disagrees, this section wins.
- FUNK block: slap bass, choppy keys, cowbell, shaker, sliding hook. Good for telling the story, sneaking, things going wrong slowly.
- RAVE block: pounding bass note, gated stabs, rolling synth, sliding synth hook. Good for the payoff, chaos, crowds, chases, the flip.
- Use BOTH in every video. They trade places, they never play on top of each other. Keep each block's own mix (blocks.py does this). Do not change the sounds themselves.
- New for every video: the hooks (write them, never reuse a demo hook as is, never copy any real song), which block leads, where it switches, where the stops land, key, one small surprise. That is how a daily channel stays fresh with one identity.
- 136 bpm. Tease under the narrator, first drop by about 0:05 to 0:07 when the hook allows, a change about every 4 bars, one or two dead stops on punchlines, biggest rave section last.
- The action drum still works: put the story's action (cups, feet, stamps) on the beat over a funk section, above the song.
- NO brass riffs, no cute synth tunes, no extra layers. Space is the groove.
- LOUDNESS, from Jan 2 2027 (Brock: "increase the volume"): whole video about -10 to -10.5 LUFS, main part -9 to -10, peak under -1 dB on the finished mp4. The song goes up most where it was quiet. Settings are the LV line and the last limiter in `episodes/hist12_marathon/mix.py`. Keep the narrator about 10 dB over the music under it.
Gate: `python3 kit/music/score.py song.wav:136` and `python3 kit/music/hear.py song.wav`. dip 2.5 or more, low .50 or more, game .05 or less. An electronic score of .35 to .55 is CORRECT for this sound.
## History, do not build from this: THE SOUND (Brock, Jan 1 2027): the stadium band and a 90s rave had a baby : `rave.py`, class `Rave`. Example to copy: `episodes/music_v3/baby_demo.py`
He said the stadium demo was "so close, starting to get really good" and that the perfect sound is that demo mixed with Stadium Rave from SpongeBob.
- Measured from that track: about 125 bpm, one pounding bass note, nearly nonstop 16ths, half the energy under 90 Hz, scooped middle, bright top. The brass sits in the empty middle. That is why the two fit.
- NEVER use its tune, chords or audio. Only the energy. Every riff is ours.
- 136 bpm. Band on top (riff in trombones, trumpets punch), rave underneath (hard kick, rolling 16th synth, hoover doubling the riff an octave down, minor stabs, open hats between the beats).
- Order: riff behind a closed filter, drop at 0:05, a layer every 4 bars, dead stop, drumline break while the synth filter opens, siren and riser, everything back three notes up.
- Copy LV and drive from the demo. Hotter than that flattens the bounce.
- Keep the riff as home base and change something real each video: riff variation, key, lead (band heavy or rave heavy), break, stops placed on the story's punchlines. Use `stadium.py` alone when a story suits pure band.
## The band half : `stadium.py`, class `Stadium`. Example: `episodes/music_v3/stadium_demo.py`
- Real recorded drumline, bass drums, clash cymbals, trumpets, trombones, horns and tubas in `kit/music/band` (VSCO 2 CE, CC0).
- Trombones, horns and tubas own the riff. Trumpets only punch chords and falls in the gaps. A trumpet melody is what sounded like a game.
- Few notes in the snare part when the band plays. Save the fast rolls for the drumline break, or they read as gunfire.
- Write a NEW riff for each video, and pick the flavor from the story (stadium band, New Orleans brass, balkan brass, drumline with low brass only). Keep the engine: kick, off beat bass, layers, stops.
- Drop by 0:07 unless the narrator hook needs a second or two more.
## Gate, run on the song and again on the finished mix
`python3 kit/music/score.py song.wav episodes/hist9_beer/song.mp3` and `python3 kit/music/hear.py song.wav`
- For stadium.py and rave.py: dip about 3, low .42 or more, `hear.py` game .12 or less. Electronic up to about .55 is right for funk.py and rave.py, as long as game stays near 0. Run score.py as `song.wav:136`.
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
| Jan 1 2027 | stadium band from real recordings over off beat bass | liked: "so close, starting to get really good" |
| Jan 1 2027 | stadium band x 90s rave (`baby_demo.py`) | too brassy, not enough rave |
| Jan 1 2027 | three lean beats: bounce, rave, funk (`three_beats.py`) | rave and funk approved as "perfect", the two building blocks. bounce not picked |
| Jan 2 2027 | hist11: both blocks sing the same small royal motif, rave leads, money stamp as the drum (1, 2, 4 a beat) over funk | dip 3.1, low .58, game .02, electronic .48. Brock: "the music is good! increase the volume" |
| Jan 2 2027 | hist12: funk leads, and when the car breaks down the rave is chopped into smaller and smaller pieces until it dies | dip 2.9, low .57, game .03, electronic .45. Brock has not judged it yet |
| Jan 2 2027 | hist13: our own film score (`cinema.py`) on the clock of the trending sound Fragments of Light. an exception, only for rescue stories cut to that sound | game .02, electronic .14, -11 LUFS, silence at 0:40. Brock has not judged it yet |

| Jan 2 2027 | DEEP (`deep.py`): our own dark slowed house, made because Brock wants the slowed house feel of the rescue reels on every clip without adding sounds by hand | dip 3.0, low .65, game 0, electronic .31. Brock has not judged it yet |

# DEEP, the default sound from Jan 3 2027
- `from deep import *; d=Deep(beats,bpm)`. `build(a,z,hook)`, `drop(a,z,hook)`, `brk(a,z,hook)`, `end(b)`, `save(out,auto)`, all in beats. Copy `episodes/hist13_versatile/song.py`. 100 bpm is home (93 to 105 works), so the shot plan uses B=60/bpm.
- Shape: a thin build under the setup, the drop on the biggest reveal around 0:15 to 0:20, a half beat of silence before every drop, one 8 beat break on the most emotional line, then the drop again on the payoff.
- Write new tunes for every video and pass them as `hooks=[...]` (at least 2, 8 beats each, few notes, written in F minor) and move the key with `key=-3 to 4`. Never copy the melody, words or recording of a real song, and never put a downloaded song in a file.
- RAVE and FUNK stay in the kit for loud, silly stories.
