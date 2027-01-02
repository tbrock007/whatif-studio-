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
| hist11_norton | Emperor Norton | 2027-01-08 (the day he died, 147 years ago) | IN PROGRESS: video finished and passed every check, NOT uploaded or scheduled. See "Left to do" |

## Left to do: hist11_norton
The video is done. Only the upload and the three posts are left. On Jan 2 2027 `upload_client_file` answered "this app can't send files to this connector" and the network settings refused uploads.buffer.com (also storage.googleapis.com and Zernio's upload host).
1. Rebuild the file: `bash kit/music/setup.sh`, then `python3 episodes/hist11_norton/finish.py /mnt/user-data/outputs/post/one_problem_history_emperor_norton.mp4`. Expect 63.5 s, 1524 frames, about 85 MB, about -12 LUFS, peak under -1 dB.
2. Try `upload_client_file`. If it refuses, use Buffer `upload_asset` with file name and size and PUT the file to the link it returns. That works once Brock allows uploads.buffer.com.
3. Post for 2027-01-08 7 PM Mountain. If that is no longer 4 days away, take the next open day and drop "147 years ago today" from the caption.
   - Caption line: `147 years ago today the emperor of america died broke. tag the friend who thinks they're in charge 👑`
   - YouTube title: `America Had an Emperor and Nobody Voted for Him`. Tags: history, funny history, emperor norton, san francisco
4. Set the row above to scheduled and delete this section.

Next free dates: 2027-01-09 to 2027-01-14, then 2027-01-16 on (2027-01-08 is held for hist11).
Next episode number: hist12.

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
