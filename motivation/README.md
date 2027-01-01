# Roblox motivation kit

30 second vertical videos: a funny low-poly Roblox-style town opens, one serious line flips it, music drops, nature clips take over.

## Start of every fresh run
1. Clone this repo and work in `motivation/`.
2. Copy `numbers.mp3` from `Downloads/leavespawn/kit` on Brock's PC into `assets/`, and only the nature clips you picked from `Downloads/leavespawn/kit/clips/<id>.mp4` into `clips/`. Neither may ever be committed here: this repo is public.
3. `bash setup_ears.sh` once.
Everything runs from a clean copy (tested Jan 1 2027: one full video in about 3.5 minutes).
Needs ffmpeg, Chrome at /usr/bin/google-chrome, playwright at /opt/npm-tools, python with numpy, scipy, opencv, pillow and soundfile.

## Nature clips: 66 usable, logged so they do not repeat
`python3 clips_db.py 6` suggests the six least used clips with six different looks, with the crop to use. After a video is done, log it: `python3 clips_db.py use <video> <ids>`, then commit `clips.json`. The 48 new ones are in `Downloads/nature-clips` on Brock's PC, about 10 seconds each, all Mixkit Free License. To add more: check the license on each clip page (many are Restricted, skip those), go slow or the site blocks you, and pack them into zips under 400 MB because every download opens a Save window.

## Rebuild the approved video
Put the Mixkit nature clips in `clips/` (keep their original names, the code finds them by the number in the name), then `bash run.sh`. About 4 minutes, no paid credits.
Needs ffmpeg, Chrome at /usr/bin/google-chrome, playwright at /opt/npm-tools, and python with numpy, scipy, opencv, pillow and soundfile.

## Second example: kicked for being idle
`bash run_idle.sh`. Uses `idle_mix.py`, `mk8.py` (scene), `r9.sh`, `pup8.cjs` and `v10.py`. A regular Roblox one with no trend song. Has reusable pieces: the giant boot, spawn pad, idle clock, day to night time lapse, living room with a TV that turns into the nature clip.

## Fastest way to make a new one
Four small files per video, then one command:
- `<name>_def.py`: line timings, shot times, sound effects, which score (a or b), `town=` for the In This Town song
- `mk<N>.py`: the scene. Copy `mk9.py` (sky world, lava, arena, scoreboard, speech bubbles) or `mk10.py` (town, gym, phone chat, tearing calendar)
- `<name>_cap.py`: captions, nature clips, end words and the transition into the first clip
- `bash build.sh lag scene9.html mk9.py 534` or `bash build.sh monday scene10.html mk10.py 507` (last number is frames before the drop)

- Newest and easiest base: `mkbase.py`. A scene file is just `props` (new things) and `draw` (shots), then `build(name, scene, props, draw)`. Everything is hidden each frame, so a shot only switches on what it needs. Has moods (`MOOD='day' / 'dusk' / 'red'`), name tags, signs, puffs, confetti, camera shake.
- `keywin.py`: shared transition. Paint a magenta disc in the scene and call `circ(x,y,z,...)`; the first nature clip plays inside it and grows to full frame. Used as a portal (skip), the boss's eye (skin) and a tree stump (pay to win). Pick something new each time.
- `bash build.sh skip scene11.html mk11.py 558`, `bash build.sh skin scene12.html mk12.py 566`, `bash build.sh p2w scene13.html mk13.py 624`

- In This Town base: `townbase.py`. `build(name, scene, (town name, population line), props, draw, nopalm=((a,b),..))`. Has the street, the pink sign, `car()`, `sit()` and `dusk()`. `nopalm` clears palm trees from a stretch of street. The scene needs an `ME` list (new people) and a `MINE` list (new props).
- `keywin.py` with `make('h', wide=True)` for doors, windshields and any opening that is not a circle. Without it the corners stay pink.
- Dust or glow over the opening turns pink. Give the magenta material `transparent=true` and `renderOrder=60` so it draws last.
- Batch from Dec 31: `red scene14.html mk14.py 597`, `inv scene15.html mk15.py 606`, `stat scene16.html mk16.py 540`, `wall scene17.html mk17.py 555`, `tut scene18.html mk18.py 528`, `back scene19.html mk19.py 573`
- Change only captions, clips or the transition: `python3 comp.py <name>`, no render. Change only the last shot: `PT=8805 PG=<scene> OUT=sg_<name>/s11 A=<start> B=<end> node shoot6.cjs full 16` (OUT has no .mp4), join with `sg_<name>/list.txt` into `<name>_town.mp4`, then comp.py.
- Look at it: `python3 csheet.py <video> <sheet.jpg> <seconds...>` (write 0.5, not .5). Include every tenth of a second through the transition.
- Test the sound: `bash check.sh <video> <second the quiet part starts>` from a folder with `ears/` (the video-ear-check setup plus words.py). It checks the quiet half separately because the speech reader stops at long pauses.

- `bash syn.sh <scene.html>` right after writing a scene. It catches name clashes and typos in a second instead of a 30 second browser wait. Short names like FG, L1 and lt are already taken by the base.
- Night or indoor scenes: define `window.MD=(t,mood)=>{...}` in props. It runs after the normal lighting and can set the sky, `hemi` and `key` (see mk20.py).
- Live signs: draw on a texture every frame (the clock in mk20.py, the round counter in mk21.py).
- Any shape can be the transition, including the play triangle in mk21.py. Aim the camera at the middle of the widest part. Hide or speed up the runner so he never fills the frame at the end.
- Pick the brightest clip for the opening shot. Two-line end words fit at about size 215 to 245.
- Batch from the evening of Dec 31: `hide scene20.html mk20.py 519`, `spec scene21.html mk21.py 548`, `camp scene22.html mk22.py 492`
- vidIQ: reading a draft never shows its planned time, even when it is set. Right before publishing, send `draft_update` with every setting and the time, check the time in that answer, then publish that revision.

Run one build at a time. Two at once runs out of memory.

## Test looks (`looks.py`, rules and log in `TESTS.md`)
Extra code that goes in front of a scene's own props. The base files stay as they are. All three were drawn and checked on Jan 1 2027, and movie light went through a full build (about 5 minutes instead of 3.5).
- **Big world:** `from looks import BIG`, then `build(name, scene, BIG+props, draw)`. Whole game map around x 4000, z 0, island top at y 0, flat ground about 46 by 40. First shot: `dive(t,u,len,[x,y,z],[camx,camy,camz,fov])`, with the character standing at that spot. 2.0 to 2.4 s is a good length, and the first line should land during the dive. Call `world(t)` in every later shot that should show the map, or `world(t,false)` to hide the other players. Keep props inside 18 of the centre and off the strip at z 5 to 20. The marker over the head fades by itself. Sound: wind while it hangs, a rising whoosh on the drop, a thud when it lands. Example: `look_demo.py`.
- **Movie light:** `from looks import FILM, finish`, `build(name, scene, FILM+props, draw)`, then `finish(scene)`. Set `FOCUS=[x,y,z]` in every shot to what should stay sharp (usually the face). `MOOD='dusk'` still works for the flip. The blur switches off by itself in the transition.
- **Player view:** `from looks import HUDJS, finish`, same steps. In the funny shots set `HUD={hp:.6,coins:120,obj:'STAGE 29 / 30',chat:[[2.1,'rat_king','bro MOVE']]}`. Keep signs and labels out of the top left (x under 700, y 220 to 700). The chat is a second joke, short and lowercase, made-up names only. `HUD=null` from the serious line on, so the game drops away. `over(x,y,z,ry)` is a camera behind the player.

## Files to copy and edit for a new video
- `leave_mix.py`: line timings cut from the voice take (`L`), shot times (`Q`), sound effects, music levels.
- `mk6.py`: the shots. Everything between `new=r'''` and `'''` is the scene. World, people and props come from `scene5.html`.
- `r8.sh`: renders 461 frames in 12 pieces. Change 461 and 39 if the town half changes length. `pup.cjs` uses the last 17 frames.
- `v9.py`: captions, eye transition, nature clip list (`CL`: clip number, start second, crop 0-1, speed), end words.
- `shoot6.cjs`: draws single test frames: `PG=scene6.html node shoot6.cjs 3.0 9.1`
- `v8.py`, `cut4.py`, `cap11.py`, `mix10.py`: older scripts the new ones borrow functions from. Do not run them.
- `words.py`: speech check on a 16 kHz mono wav. Needs the whisper model from the video-ear-check skill, run from the folder that holds it.
- `brand.py`, `mk7.py`, `pic.cjs`: profile pictures and banners. `brand/pfp-dave.png` is one finished picture; the rest use stock photos, so Brock has them.

## Locked style
- Narrator: ElevenLabs Adam `pNInz6obpgDQGcFmaJgB`, model `eleven_v4`, through the ElevenLabs connector. Tags must be sounds or delivery: [laughs], [sighs], [chuckles], [low voice]. Played 1.25x with pitch in the funny half, 1.12x for serious lines.
- Funny half: `assets/numbers.mp3` about 11 dB under the voice, winds down like a tape at the flip. Regular Roblox ones do not use it.
- Flip: near silence, then a score drops on the exact cut (score-b drops at 11.985 s, score-a at 15.85 s). Score 5 to 6 dB under the one serious line.
- One short hard line, then clips and music only. No clip twice in a video. End on two or three serif words.
- Loudness about -13.5 LUFS, peak under -1 dB.
- Moving camera, no random hands, nothing clipping through anything. No hiker clip (Mixkit 87).
- Rhythm: 2 regular Roblox flips, then 1 In This Town flip. BigTimeBot never appears on this account.

## Done so far
respawn, stuck at 99, missed turn, vending machine, nobody ever leaves (In This Town), kicked for being idle, it was never the lag, starting Monday (In This Town), skip stage, default skin, pay to win, red light (In This Town), inventory full, almost Dale (In This Town), edge of the map, stuck in the tutorial, driving backwards (In This Town), two hours in a locker, ghost with opinions, living at the checkpoint.

Transitions used: portal, boss eye, tree stump, traffic light, item slot, hole in the statue base, invisible wall ripple, exit door, windshield, kicked locker door, play button triangle, finish arch. Opening clips used lately: 41537, 4166, 4358, 3308, 50134, 3317, 4119, 4695, 51669. Pick others next.

Never commit numbers.mp3, stock clips or finished videos here: this repo is public.

## Posting system

- Two cloud tasks run every day with no end date and do not need the PC on. "leavespawn morning queue fill" (5:37 AM Mountain) sends up to 3 videos to YouTube and tops up TikTok and Instagram to 10 each. "leavespawn nightly post check" (7:23 PM Mountain) confirms all three posts went up and reports problems.
- The morning task only posts what is on its APPROVED LIST. Brock cleared new videos to be built and scheduled without asking (Jan 1 2027), as long as they pass every check. To schedule a batch: upload each video to Buffer, import it to vidIQ, create the YouTube draft, then add one line per video to that list (date, caption, tags, draft, Buffer video). Remove lines whose date has passed.
- "leavespawn credits and results" runs daily at 11:23 AM Mountain. It warns Brock about low credits before a build and reviews results on Sundays.
- AI label: off on every post, TikTok and Instagram (Brock, Jan 1 2027). Buffer metadata `isAiGenerated: false`.
- Before trusting a queue, match each post's video length to the file its caption belongs to.

## What is working

The Sunday results review keeps this section current. Read it before picking ideas. Lessons only, no view counts, because this repo is public.

- Nothing proven yet. Fewer than 10 videos are out.
