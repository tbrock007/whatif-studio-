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

Next free dates: 2027-01-08 to 2027-01-14, then 2027-01-16 on.
Next episode number: hist11.

YouTube: new videos go through Zernio (no monthly cap). Metricool holds the seven already scheduled.

## Music
The music is the selling point. Run `bash kit/music/setup.sh` first, build every song from the approved rave and funk blocks in `kit/music/blocks.py` (copy `episodes/music_v3/blocks_demo.py`) and pass the gate in `kit/music/REFERENCE_beat_carries.md` before rendering. Log the one new idea you tried.

## Rough cut, before every full render
`python3 kit/paper/rough.py episodes/histN_name` makes a small moving version of the whole video with its sound, plus a sheet with one picture a second. Look through all of it like a stranger with a thumb on the screen and write down:
1. The second where someone would swipe, and why. Fix that one first.
2. Any stretch over about 2 seconds where nothing new happens.
3. Whether the picture changes when the music changes, and the stops hit the punchlines.
4. Whether the story makes sense with the sound off.
Fix the worst three, then do the full render. One round is enough unless something is broken.

## What is working
- Nothing measured yet. Brock rates story and animation 10 out of 10. Best songs so far: Rasputin, Emu War, Beer Night, Dancing Plague. From hist11 on: the rave and funk blocks he called perfect.

## Ideas not used yet
Add good ones here as they come up, with the hook, the flip and two sources.
