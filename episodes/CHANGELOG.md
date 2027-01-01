# Low-poly What If: change log

Every episode adds an entry here before it is called done: what's new, what broke and the fix, Brock's reaction, what to upgrade next.
The skill `lowpoly-whatif-episode` holds the rules. This file holds the history and the to-do list.

## Upgrade list (take at least one per episode)
- [x] Dead-air trimmer moved into the kit: `kit/tighten.py`, refuses to run twice or before words.yml
- [x] `kit/moves.py`: stand, lie, carry, weld (long props), arm poses, audit and faces, shared by every episode
- [x] `kit/bowl.py`: the stadium and crowd in one call
- [x] `kit/align_local.py`: word timing without GitHub, within 0.05 s of words.yml
- [x] `kit/captions.py`: caption system rebuilt after Brock's note (Jan 1 2027). Whole phrases instead of two words, forced-aligned to the voice at 10 ms, gone at the scene change, text only from the script, report flags QUICK, DENSE, LINGERS, WRONG SCENE
- [ ] Switch ep82, ep83 and ep86 to the new captions if he wants them reposted
- [x] `kit/sets.py`: indoor rooms, referee stripes, headset, thrown flags with their arm pose
- [x] `kit/split_takes.py`: one long take per speaker becomes one file per line, cut by the word times the connector returns
- [x] `kit/beats.py`: silent beat before a punchline line, set in beats.json, last voice step
- [ ] Empty sky above field scenes: fill it (scoreboard, blimp, upper deck) or frame tighter
- [ ] After a big hit or kick, cut sooner: the boot in ep87 lingers
- [ ] Move `kick` and `hurdle` from ep83 into `kit/moves.py`
- [ ] Hits need a closer second angle: the ep83 quarterback hit reads small on a phone
- [ ] Follow shots on a kick should keep a person or the stands in frame, never empty sky
- [ ] More body reactions in the background: teammates react to hits and punchlines, not only the lead

## ep85_challenge: "What if a coach could challenge anything?" (Dec 31 2026)
- New: reality board, four facts on screen (catch, ticket, married, job) that flip on each ruling and all flip back in the twist. Ref hides in a truck bed, a judge's bench and a potted plant
- New: kit/sets.py and kit/split_takes.py
- Broke: headset floated over the cap, court and office shots cropped people at the edges, the flag looked like it came from a pocket and not a sock. Fix: two people plus a prop in portrait need 2.5 m or less between the outer two, and a small prop needs its source in close-up
- Brock: "Those 2 new ones are great!" Same caption note as ep87, fixed Jan 1

## ep87_resolution: "What if a ref enforced your New Year's resolution?" (Dec 31 2026)
- New: three-flag meter and date plate, five small sets in a row, wall burst, kit/beats.py
- Broke: vidIQ audio could not be downloaded in the workspace (host blocked), and the Mac save window went unanswered, so Ref and Greg were recorded twice (4 vidIQ credits wasted, 418 ElevenLabs credits). Fix: record on ElevenLabs only
- Learned: three long takes, one per speaker, are faster than a take per line. ElevenLabs half price ended, about 850 to 900 credits an episode now
- Captions fixed Jan 1: "four" and "twenty" were 0.75 s late, the rule in the hook had no captions, HE'S was missing from the shout
- Weak: "Delay of game" is slightly mushy
- Brock: "Those 2 new ones are great!" Fix the captions: timed to their scene, not too quick, not too long, right words

## ep86_eat: "What if the winners got to eat the losers?" (Dec 30 2026)
- New: on-screen announcer with a booth, headset, bib and ranch. Narrator voice on ElevenLabs v4 at stability 0 (Brock picked take B by ear). Score bug with a hunger bar that empties on the punchline word
- New: voices through the ElevenLabs connector, half price (474 credits instead of 949). Files download from elevenlabsusercontent.com, which is on Brock's allowed list
- Broke: GitHub Actions had an outage most of Dec 30, so jobs sat queued with no machine. Fix: record through the connector, time words with kit/align_local.py, leave only the render for GitHub
- Learned: this look renders at about 30 s a frame in the workspace (GitHub splits it over 16 machines), so local rendering is only for a few frames
- Broke: the bun showed before its joke, the biter's face was hidden, captions covered the last prop. Fix: hide a reveal prop until its shot, check overlays on stills before rendering
- Brock: not in yet

## ep84 (ball drop punt, scrapped, made in another chat)
- Broke: mic held wrong, the punter never touched the ball, the ball fell in slow motion and flew through buildings
- Fix, now in the skill: real prop grips, real contact at full speed, nothing flies through geometry, check action beats as short clips and not only stills

## ep83_punt: "What if every punt put a drunk fan in the game?" (Dec 29 2026)
- New: beer-cup counter, section 340 set with ramp and wall, punt kick, wall hurdle, props carried in hand
- Broke: captions would have drifted up to half a second late (trimmed before aligning). Fix: trim last
- Broke: a paid voice take was lost because of a push during the voice job. Fix: never push while a job runs
- Broke: throw shot hid his face, then showed empty sky. Fix: low front angle, hold on the thrower, release at the top of the swing
- Broke: red name tag on a red jersey. Fix: tag color must differ from the jersey
- Brock: "Dude you're getting it", "starting to actually look good and make me smile and chuckle here and there"

## ep82_gta: "What if an NFL game ran on GTA rules?" (Dec 29 2026)
- New: camera operator `kit/camop.py`, star meter, carts, collision and face checks
- Broke: whispered plot word buried under effects. Fix: duck the effects under it
- Brock: "its good make another one", stay on the chaotic vulgar comedy side

## ep81_costco
- New: real mocap (`kit/mocap_ual.py`) and the collision check
- Brock: "pretty good". Less camera shake, more moving angles and zooms
