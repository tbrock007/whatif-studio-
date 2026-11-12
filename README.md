# What If Studio
Animated what-if shorts. Every episode lives in `episodes/<name>/`:
`lines.json` (script) → **voice** workflow (ElevenLabs, Sam delivery re-voiced as Atlas) → `scene.py` shots timed to `timing.json` → **render** workflow (Modal GPUs + compositing) → finished MP4 as a run artifact.

Secrets: `ELEVENLABS_API_KEY`, `MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`.
Shared pieces in `kit/`: world (arena, toy characters, poses, helpers, render runner), sneaker, overlays (captions, cards, stamps).
