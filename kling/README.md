# Kling shorts pipeline (Deep Fried Cinema)

Narrated AI-animated shorts: script -> ElevenLabs narration (repo workflow) -> Kling clips -> captions + mix -> mp4.
~30-45 min per video once the script is approved.

## 1. Pick the idea (research first)
- vidIQ `vidiq_instagram_tiktok_outlier_search` (5 credits): topic + audienceQuery, sort `outlier_score`.
  Look for videos that beat their creator's median 50x+. Copy the FORMAT (hook, beats, payoff), never footage, audio or exact words.
- vidIQ `vidiq_video_transcript` (5) for a reel's words; `vidiq_watch_shortform_content` (10) for scene-by-scene.
- Same-day trends: web search "trending on TikTok today <date>" (virlo.ai/trends, tokchart).
- What breaks out (Dec 2026 scan): hook = a hit, crash or chase in the first 1-3 s (cold open, then "two minutes earlier");
  mismatched races; cinematic multi-part series with "comment NEXT"; identity callout hooks ("Hear me out, X is the most predictable Y").
- Pitch 3-7 ideas tied to that day's trends, get Brock's pick, then build.

## 2. Script
- 7-9 lines, 30-40 s, deadpan narrator, chaos + swearing, an ElevenLabs v3 emotion tag on every line: `[deadpan]`, `[sighs]`, `[whispering, smug]`.
- `episodes/<ep>/lines.json` = [["00_id","[tag] text"],...]
- Deadpan voice: `{"voice":"gnPxliFHTp6OK6tcoA6i","sts":"zfWx5IjUaWGWTId9hv9t","tempo":1.08,"stability":0.5}`
  (blocky What If narrator instead: sts null, tempo 1.07, stability 0.0)
- Music: separate episode `<ep>_music` with lines.json `[]` and voice.json `{"music":{"prompt":"...instrumental","ms":38000}}`
- Push, then `gh workflow run voice.yml -f episode=<ep>`; after timing.json lands, `gh workflow run words.yml -f episode=<ep>`.
  If words.yml fails, `python3 kling/approx_words.py episodes/<ep>`.


## 2b. Swipe test (Brock grades every video on when he'd swipe)
DoorDash lost him at ~15 s: the middle was character intros. Rules from now on:
- 0-2 s: the most insane visual plus a claim or question that opens a loop. No setup.
- Every line escalates or reveals. Kill any line that only introduces someone; name a character inside an action.
- New visual every 2-3 s (cut, zoom or new angle). Never hold one clip longer than ~3 s, even slowed.
- Re-hook at the halfway point: a twist or a "but" that changes the stakes.
- Payoff lands in the last 2 s, then loop into the first frame.
- Music builds: drop or switch at the halfway re-hook.
- Before building: write a beat map (time, visual, line, why they stay) and check every 3 s window has a reason not to swipe.
- Before posting: ViewMax measure_video (1 credit) on the outlier we're copying to match its cut rate; Higgsfield virality_predictor on our cut when credits allow.

## 3. Kling clips (built-in browser on Brock's PC, kling.ai/app, already signed in)
- One clip per line (merge short lines), 6 s each, 480p Draft, 9:16. Cost: 4 credits/s, so 24 per clip, ~170 per video.
- Home page: Video Generation, settings pill "480p Draft · 6s · 9:16 · 1" (duration spinbutton in the panel).
  First Generate jumps to the grid page. There, fill the textbox ref by `find "textbox"` and click the button whose name is "24 Generate".
  Wait 2 s after filling before clicking or the click is ignored. Image generation allows only one job at a time.
  Never click "Generate HD Video" / "Generate 1080p Video" buttons (expensive upscales).
- Verify each submit: count `Scene:` prompts in main.innerText, or credits dropped.
- Every prompt = STYLE + CHARACTER (same words every clip, so the cast stays consistent) + "Scene: ..." with one action.
- Download: collect kimg segs (see decode_kimg.py), then `python3 kling/decode_kimg.py /tmp/clips c1=SEG ...`.
- Contact sheet frames at 1/3/5.3 s before editing.
- Other Claude chats share the account: check the credit balance before a run.

## 4. Style presets
**Psychedelic Adult Swim (Deep Fried house look):** "Psychedelic Adult Swim cartoon, crude 2D animation with thick wobbly black outlines, boiling line jitter, melting oversaturated neon colors, warped wrong proportions, surreal backgrounds that pulse and breathe."

**Painted neon punk (Entergalactic x Gorillaz kid):** "Hand-painted 2D animation with thick visible painterly brushstrokes and textured canvas grain, dreamy glowing neon city at night in deep purple, teal and burnt orange light with soft bloom, lanky angular punk cartoon characters with scratchy ink outlines, long skinny limbs and slouched cool poses."
Describe traits, never name the films, bands or artists. Characters must be original (no blue hair + hollow eyes).
Best for night cities, fights and races. "In this town" formats need the Roblox look instead.

Mascot (Deep Fried PFP): chunky retro CRT TV in golden deep-fried batter, two huge bloodshot googly eyes and a gold-tooth grin on the screen, rabbit-ear antenna.

## 5. Edit
```
python3 kling/caps.py episodes/<ep>            # -> /tmp/cap
python3 kling/build.py episodes/<ep> /tmp/clips episodes/<ep>_music/music.mp3 /home/claude/out/<name>.mp4 00_a,02_b,03_c,...
```
Then load the `video-ear-check` skill: transcript vs script, LUFS -14..-15, peak <= -1 dBFS. Deliver with SendUserFile.

## 6. Cost (20 s 9:16 video, Dec 2026)
| Route | ~Cost | Notes |
|---|---|---|
| Kling app 480p draft | $0.70 | best value; Pro $25.99 = 3000 credits |
| vidIQ MiniMax H3 768p | $1.00-1.15 | 60 credits / 10 s; free 150/mo. WON the 12/28 head-to-head: held the character and action for all 10 s where Kling cut away. Slightly more anime than painted |
| fal.ai API | $1.40-3.10 | automatable by code |
| Wan 2.2 local (ComfyUI Desktop, ROCm on Windows, RX 7900 XT) | ~$0 | ON HOLD 12/28: driver OK (32.0.32031) but C: only 59GB free and stream VODs record there. Revisit only with an external SSD. Never touch the gaming driver |
| Blender low-poly (episodes/, GitHub Actions) | $0 | custom scene work |

**ElevenLabs route (12/28):** creative_generate_video with model minimax-h3, resolution 768p (default is 2K and costs 2x), 9:16, 10 s = 1,818 credits each with the MCP promo. Download hosts (elevenlabsusercontent.com, storage.googleapis.com, videogen.vidiq.com) are blocked from the cloud shell unless Brock allows them in claude.ai Settings > Capabilities.

**Default route (12/28):** vidIQ MiniMax H3 for shots where the character must hold on screen, Kling 480p drafts for cheap filler.

## 7. Accounts
Deep Fried Cinema (TikTok/Reels/Shorts). Bio: "sports, but deep fried. you vote, we cook." Post to all three with the clean file.
Shorts monetizes; volume beats polish (5-6/day is the goal once cost allows).

## Episode log
| ep | title | style | result |
|---|---|---|---|
| ep75_ham | The Ham Part 1 | psychedelic | flopped |
| ep77_town | In This Town (cursed) | painted neon punk | delivered 12/28 |
| ep78_doordash | Uber vs DoorDash: Last Order of 2026 | painted neon punk via ElevenLabs MiniMax 768p | delivered 12/28, 33 s, 4 clips (7,272 credits), loops fight to fight; build: segments.json |
