# One Problem History: pipeline log

The daily task "one problem history video builder v2" reads and updates this file. Lessons only, no view counts: this repo is public.

| Episode | Story | Goes out | Status |
|---|---|---|---|
| hist1_rasputin | Rasputin | before Jan 1 2027 | posted by hand |
| hist6_monalisa | Mona Lisa heist | before Jan 1 2027 | posted by hand |
| hist7_monopoly | McDonald's Monopoly scam | before Jan 1 2027 | posted by hand |
| hist9_beer | Ten Cent Beer Night | 2027-01-02 | scheduled |
| hist3_emu | The Emu War | 2027-01-03 | scheduled |
| hist10_dance | The Dancing Plague | 2027-01-04 | scheduled |
| hist2_violet | Violet Jessop | 2027-01-05 | scheduled |
| hist4_malloy | Mike Malloy | 2027-01-06 | scheduled |
| hist8_berlin | The Berlin Wall | 2027-01-07 | scheduled |
| hist5_molasses | The Molasses Flood | 2027-01-15 | scheduled (anniversary) |
| hist11_norton | Emperor Norton | 2027-01-08 | scheduled (anniversary of his death) |
| hist12_marathon | The 1904 Olympic marathon | 2027-01-09 | scheduled |
| hist13_versatile (hist13_franz = first cut) | Franz Stigler and Charlie Brown, the pilot who would not shoot | 2027-01-10 | scheduled, first one with our DEEP track |

Next free dates: 2027-01-11 to 2027-01-14, then 2027-01-16 on.
Next episode number: hist14 (hist13 is Franz and Charlie).

YouTube: new videos go through Zernio (no monthly cap). Metricool holds the seven already scheduled.

## Music
The music is the selling point. Run `bash kit/music/setup.sh` first, build every song from the approved rave and funk blocks in `kit/music/blocks.py` (copy `episodes/music_v3/blocks_demo.py`) and pass the gate in `kit/music/REFERENCE_beat_carries.md` before rendering. Log the one new idea you tried.

## Learned building hist11
- `kit/paper/sanfran.py` is the 1860s kit: emperor, cops, senators, townsfolk, row houses, newsroom, bay, bridge, newspaper, big crowd (`crowdlod`), salute.
- `hr` is the hand on the viewer's right, so a salute goes on `hl`.
- Portrait crops the sides: keep faces within about .95 of the centre and signs within about .6, and check the last frame of every shot, not only the middle.
- Turn flat props with `rz(a)@rx(-90)`. The other way round tilts them into the table.
- Papers held in front of a body need about .3 more room or the thumbs poke through.
- Keep a little silence after the last word when trimming a narrator take, or the last letter is lost.
- Splice fixed frames with Python (see hist11 `finish.py`). The ffmpeg overlay only replaced one frame.

## Learned building hist12
- After the render: `python3 kit/paper/finish.py episodes/histN_name out.mp4 [fix_folder]` joins the parts from the `videos` branch, adds the mix and checks length, loudness and glitches. Send the render with tag `_v1`.
- `kit/paper/marathon.py` : runners with numbers, dirt road, stadium, 1904 car, dogs, well, orchard, poison bottle, finish gate.
- Do not spoil the twist in the hook. Tease a different strange picture.
- Cut the picture when the narrator says the word, even if a hook shot is then 2 beats and the next one 6.
- Import outback by name in a new kit. Names that start with _ do not come through `import *`.

## Rough cut, before every full render
`python3 kit/paper/rough.py episodes/histN_name` makes a small moving version of the whole video with its sound, plus a sheet with one picture a second. Look through all of it like a stranger with a thumb on the screen and write down:
1. The second where someone would swipe, and why. Fix that one first.
2. Any stretch over about 2 seconds where nothing new happens.
3. Whether the picture changes when the music changes, and the stops hit the punchlines.
4. Whether the story makes sense with the sound off.
Fix the worst three, then do the full render. One round is enough unless something is broken.

## What is working
- Nothing measured yet. Brock rates story and animation 10 out of 10. On hist11 he said the music is good and wanted it louder. Best songs so far: Rasputin, Emu War, Beer Night, Dancing Plague. From hist11 on: the rave and funk blocks he called perfect.

## Ideas not used yet
Add good ones here as they come up, with the hook, the flip and two sources.


## Trending sound episodes (hist13 is the first)
- Brock sends a reel and wants the same sound. Find the song on TikTok's sound page and measure its hits, then cut the shots to them. Do not copy the song into our files: that posts as our own original audio, gets no trend boost and can be muted or claimed.
- Make two files: effects only (he adds the real sound in the app, from its first second) and one with our own score from `kit/music/cinema.py` (safe for automatic posting and YouTube).
- Posting tools, checked Jan 2 2027: vidIQ cannot attach a sound. Zernio and Buffer can add Instagram sounds only for an account linked through Facebook Login, and only songs Meta offers them. Zernio can attach TikTok sounds only from the commercial library, on a TikTok for Business connection.
- CORRECTION: the first ID (Fragments of Light by Neodigital) was wrong. That song was laid on top by a TikTok reposter. The reel, and five more by the same creator, use L.P. Rhythm, Versatile (Super Slowed), youtu.be/998gtPrpN_Y, which Brock found. The creator runs it about 11 percent slower than the official release.
- Lesson: never identify a sound from a repost's label. Pull the audio of the ORIGINAL post and match it against the song itself, and compare several posts by the same creator.
- Versatile (Super Slowed) map: 104.74 bpm, drop at 53.89 s, 8 beat break at 88.27, back in at 92.85. `episodes/hist13_versatile` is the cut for it and starts at 35.56 s of the song. `warp()` in its `plan.py` refits finished shots to a new tempo.
- Keep trending sound cuts under 60 s. TikTok warns that library sounds can be muted on videos of a minute or more. hist13 is trimmed to 59.58 s.
- Always send the version WITH our own beat first (`song.py`, `mix.py mix.wav`). Brock opened the effects only file and asked where the music was (Jan 2 2027). He also does not want to add sounds by hand: "it needs to be automated". So the finished file always carries our own track.
- `episodes/hist13_franz` is the older cut, with our own score, for places where the song cannot be attached.
- Captions only, no narrator, no credits used. Kit for anything in the air: `kit/paper/sky.py` (B-17, Bf 109 with a pilot, clouds, fields, flak, parachute, flight helmets). Use `noprop=1` on close ups or the blades cross his face.
