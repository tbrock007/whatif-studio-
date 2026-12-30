"""Records an episode's voiceover: Sam's delivery re-voiced as Atlas (the show voice), then trims dead air,
builds voice.wav and timing.json.   python pipeline/voice.py episodes/<ep> [line_id ...]
Needs ELEVENLABS_API_KEY. Re-records only lines without an mp3 unless line ids are given."""
import json, math, os, re, subprocess, sys, requests

SAM, ATLAS = "gnPxliFHTp6OK6tcoA6i", "zfWx5IjUaWGWTId9hv9t"
EP = sys.argv[1]; ONLY = sys.argv[2:]
KEY = os.environ["ELEVENLABS_API_KEY"]
H = {"xi-api-key": KEY}
lines = json.load(open(f"{EP}/lines.json"))
# per-episode voice: {"voice_name": "Daniel", "voice": "<id fallback>", "sts": "<id>|null", "tempo": 1.18, "stability": 0.0}
CFG = json.load(open(f"{EP}/voice.json")) if os.path.exists(f"{EP}/voice.json") else {"voice": SAM, "sts": ATLAS, "tempo": 1.07}
TTS = CFG.get("voice", SAM)
if CFG.get("voice_name"):
    try:
        vs = requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=20).json().get("voices", [])
    except Exception as e:
        print("voice list unavailable, using the id", e); vs = []
    hit = [v for v in vs if v["name"].lower().startswith(CFG["voice_name"].lower())]
    print("voices:", [v["name"] for v in vs][:40], flush=True)
    if hit:
        TTS = hit[0]["voice_id"]
if CFG.get("search"):                         # discovery only: list matching voices from the shared library, record nothing
    for q in CFG["search"]:
        try:
            rr = requests.get("https://api.elevenlabs.io/v1/shared-voices", headers=H, timeout=60,
                              params={"search": q, "page_size": 12, "language": "en", "sort": "usage_character_count_1y"})
            for v in rr.json().get("voices", []):
                print("SHARED", q, "|", v.get("name"), "|", v.get("public_owner_id"), "|", v.get("voice_id"), "|", v.get("gender"), v.get("age"), v.get("accent"),
                      v.get("use_case"), "|", (v.get("description") or "")[:140].replace("\n", " "), "| uses", v.get("cloned_by_count"), flush=True)
        except Exception as e:
            print("search failed", q, e)
    sys.exit(0)
if CFG.get("audition"):                       # short samples to pick a voice by ear: audition/<name>.mp3, nothing else recorded
    os.makedirs(f"{EP}/audition", exist_ok=True)
    import base64
    for a_ in CFG["audition"]:
        if a_.get("design"):                     # voice designed from a written description: save each preview take
            txt_ = a_.get("text", CFG["audition_text"])
            r = requests.post("https://api.elevenlabs.io/v1/text-to-voice/create-previews", headers=H,
                              json={"voice_description": a_["design"], "text": txt_}, timeout=240)
            if not r.ok:
                r = requests.post("https://api.elevenlabs.io/v1/text-to-voice/design", headers=H,
                                  json={"voice_description": a_["design"], "text": txt_, "model_id": "eleven_ttv_v3"}, timeout=240)
            print("design", a_["name"], r.status_code, r.text[:300] if not r.ok else "", flush=True)
            if r.ok:
                for k_, pv in enumerate(r.json().get("previews", [])[:3]):
                    raw_ = f"/tmp/aud_{a_['name']}{k_}.mp3"; open(raw_, "wb").write(base64.b64decode(pv["audio_base_64"]))
                    print("design voice id", a_["name"], k_, pv.get("generated_voice_id"), flush=True)
                    af_ = a_.get("eq") or "anull"
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw_, "-af", af_, f"{EP}/audition/{a_['name']}_{k_}.mp3"], check=True)
            continue
        if a_.get("preview"):                    # a designed preview only acts out [tags] once saved: save it (once, by name) and use its id
            pv_ = a_["preview"]
            vs = requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=30).json().get("voices", [])
            a_["voice"] = next((v["voice_id"] for v in vs if v["name"] == pv_["name"]), None)
            if not a_["voice"]:
                rr = requests.post("https://api.elevenlabs.io/v1/text-to-voice", headers=H, timeout=120,
                                   json={"voice_name": pv_["name"], "voice_description": pv_["desc"], "generated_voice_id": pv_["id"]})
                print("saved preview", rr.status_code, rr.text[:200] if not rr.ok else rr.json()["voice_id"], flush=True)
                if not rr.ok:
                    continue
                a_["voice"] = rr.json()["voice_id"]
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{a_['voice']}?output_format=mp3_44100_128", headers=H,
                          json={"text": a_.get("text", CFG["audition_text"]), "model_id": a_.get("model", "eleven_v3"), **({} if a_.get("stability", 0.0) is None else {"voice_settings": {"stability": a_.get("stability", 0.0)}})}, timeout=180)
        print("audition", a_["name"], r.status_code, r.text[:200] if not r.ok else "", flush=True)
        if not r.ok:
            continue
        raw_ = f"{EP}/audition/raw_{a_['name']}.mp3"; open(raw_, "wb").write(r.content)
        p_ = float(a_.get("pitch", 1.0)); t_ = float(a_.get("tempo", 1.0)) / p_
        af_ = (f"aresample=44100,asetrate={int(44100 * p_)},aresample=44100," if p_ != 1.0 else "") + f"atempo={t_:.4f}" + ("," + a_["eq"] if a_.get("eq") else "")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw_, "-af", af_, f"{EP}/audition/{a_['name']}.mp3"], check=True)
    sys.exit(0)
if CFG.get("music"):                           # generate an original instrumental track: <ep>/music.mp3
    m_ = CFG["music"]
    rr = requests.post("https://api.elevenlabs.io/v1/music", headers=H, json={"prompt": m_["prompt"], "music_length_ms": m_.get("ms", 40000)}, timeout=600)
    print("music", rr.status_code, rr.text[:300] if not rr.ok else len(rr.content), flush=True)
    if rr.ok: open(f"{EP}/music.mp3", "wb").write(rr.content)
    sys.exit(0)
if CFG.get("sfx"):                             # sound effects: <ep>/sfx/<name>.mp3
    os.makedirs(f"{EP}/sfx", exist_ok=True)
    for s_ in CFG["sfx"]:
        rr = requests.post("https://api.elevenlabs.io/v1/sound-generation", headers=H,
                           json={"text": s_["prompt"], "duration_seconds": s_.get("secs", 4), "prompt_influence": s_.get("influence", 0.5)}, timeout=300)
        print("sfx", s_["name"], rr.status_code, rr.text[:300] if not rr.ok else len(rr.content), flush=True)
        if rr.ok: open(f"{EP}/sfx/{s_['name']}.mp3", "wb").write(rr.content)
    sys.exit(0)
if CFG.get("list"):                            # print the account's own (non-premade) voices and exit
    for v in requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=30).json().get("voices", []):
        if v.get("category") != "premade": print("VOICE", v["name"], "|", v.get("category"), "|", v["voice_id"], flush=True)
    sys.exit(0)
if CFG.get("delete_voice"):                    # one-time: free a custom voice slot (only ids the user named)
    for vid in CFG["delete_voice"]:
        rr = requests.delete(f"https://api.elevenlabs.io/v1/voices/{vid}", headers=H, timeout=30)
        print("delete_voice", vid, rr.status_code, rr.text[:200], flush=True)
if CFG.get("from_preview"):                   # save a designed preview voice to the account (once, by name) and use it
    a_ = CFG["from_preview"]
    try:
        vs = requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=30).json().get("voices", [])
    except Exception as e:
        print("voice list", e); vs = []
    hit = [v["voice_id"] for v in vs if v["name"] == a_["name"]]
    if hit:
        TTS = hit[0]
    else:
        body = {"voice_name": a_["name"], "voice_description": a_["desc"], "generated_voice_id": a_["id"]}
        rr = requests.post("https://api.elevenlabs.io/v1/text-to-voice", headers=H, json=body, timeout=120)
        if not rr.ok:
            rr = requests.post("https://api.elevenlabs.io/v1/text-to-voice/create-voice-from-preview", headers=H, json=body, timeout=120)
        print("from_preview", rr.status_code, rr.text[:300], flush=True)
        if not rr.ok:
            sys.exit("could not save the preview voice")
        TTS = rr.json()["voice_id"]
    print("preview voice", TTS, flush=True)
if CFG.get("add_shared"):                     # add a shared-library voice to the account (once) and use it
    a_ = CFG["add_shared"]
    rr = requests.post(f"https://api.elevenlabs.io/v1/voices/add/{a_['owner']}/{a_['id']}", headers=H, json={"new_name": a_["name"]}, timeout=60)
    print("add_shared", rr.status_code, rr.text[:300], flush=True)
    if rr.ok:
        CFG["candidates"] = [rr.json().get("voice_id", a_["id"])] + CFG.get("candidates", [])
for cand in CFG.get("candidates", []):        # first candidate id that exists on this account / the premade set
    try:
        rr = requests.get(f"https://api.elevenlabs.io/v1/voices/{cand}", headers=H, timeout=30)
        print("candidate", cand, rr.status_code, rr.json().get("name") if rr.ok else "", rr.json().get("labels") if rr.ok else "", flush=True)
        if rr.ok:
            TTS = cand; break
    except Exception as e:
        print("candidate", cand, e)
print("tts voice", TTS, "sts", CFG.get("sts"), "tempo", CFG.get("tempo"), flush=True)
os.makedirs(f"{EP}/voice/raw", exist_ok=True); os.makedirs(f"{EP}/voice/tight", exist_ok=True)


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, check=True)


_SHARED = {}


def spk_cfg(row):
    """per-line speaker: lines.json rows may be [id, text, speaker]; voice.json "speakers": {name: {voice, sts, pitch, tempo, stability,
    shared: {owner, id, name}}} (a shared-library voice is added to the account once and its new id used)"""
    if len(row) > 2 and row[2] in CFG.get("speakers", {}):
        sp = dict(CFG["speakers"][row[2]])
        if sp.get("shared"):
            a_ = sp["shared"]
            if a_["id"] not in _SHARED:
                vid = None
                try:
                    vs = requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=30).json().get("voices", [])
                    vid = next((v["voice_id"] for v in vs if v["name"] == a_["name"]), None)
                except Exception as e:
                    print("voice list", e)
                if not vid:
                    rr = requests.post(f"https://api.elevenlabs.io/v1/voices/add/{a_['owner']}/{a_['id']}", headers=H, json={"new_name": a_["name"]}, timeout=60)
                    print("add_shared", rr.status_code, rr.text[:200], flush=True)
                    vid = rr.json().get("voice_id", a_["id"]) if rr.ok else a_["id"]
                _SHARED[a_["id"]] = vid
            sp["voice"] = _SHARED[a_["id"]]
        return {**CFG, **sp, "sts": sp.get("sts")}
    return CFG


def voice_profile(path, pre=""):
    """pitch median, pitch spread, brightness and the nasal-band share of a take (after `pre` ffmpeg filters)"""
    import numpy as np
    cmd = ["ffmpeg", "-loglevel", "error", "-i", path] + (["-af", pre] if pre else []) + ["-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.int16).astype(np.float32) / 32768.0; f0 = []   # s16: float output can carry NaNs
    for i in range(0, len(a) - 1024, 400):
        x = a[i:i + 1024]
        if np.sqrt((x ** 2).mean()) < 0.03:
            continue
        x = x - x.mean(); c = np.correlate(x, x, "full")[1023:]; lo, hi = 16000 // 500, 16000 // 70
        k = lo + int(np.argmax(c[lo:hi]))
        if c[k] > 0.3 * c[0]:
            f0.append(16000 / k)
    sp = np.abs(np.fft.rfft(a)); fr = np.fft.rfftfreq(len(a), 1 / 16000)
    f0 = np.array(f0 or [0])
    return dict(pitch=float(np.median(f0)), spread=float(np.percentile(f0, 90) - np.percentile(f0, 10)),
                bright=float((sp * fr).sum() / sp.sum()), nasal=float(sp[(fr > 900) & (fr < 1500)].sum() / sp.sum()))


def profile_gap(p, ref):
    return (abs(p["pitch"] - ref["pitch"]) / 40 + abs(p["spread"] - ref["spread"]) / 120 + abs(p["bright"] - ref["bright"]) / 250
            + abs(p["nasal"] - ref["nasal"]) / 0.04)


def split_take(path, rows, outs):
    """cut one long take into its lines at the silences nearest each line's expected (by length) boundary"""
    d = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path).stdout)
    err = subprocess.run(["ffmpeg", "-i", path, "-af", "silencedetect=n=-38dB:d=0.22", "-f", "null", "-"], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]; se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    gaps = [((a + b) / 2, b - a) for a, b in zip(ss, se)]
    L_ = [len(r[1]) for r in rows]; tot = sum(L_); cuts = [0.0]; acc = 0
    for k in range(len(rows) - 1):
        acc += L_[k]; exp = d * acc / tot
        near = [g for g in gaps if abs(g[0] - exp) < d * 0.18 and g[0] > cuts[-1] + 0.5] or gaps
        cuts.append(max(near, key=lambda g: g[1] - abs(g[0] - exp) * 0.6)[0])
    cuts.append(d)
    for k, o in enumerate(outs):
        sh("ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ss", f"{cuts[k]:.3f}", "-to", f"{cuts[k + 1]:.3f}", "-b:a", "192k", o)
    return cuts


for spk, sc in CFG.get("speakers", {}).items():
    if not sc.get("batch"):
        continue
    rows = [r for r in lines if len(r) > 2 and r[2] == spk]
    if not rows or (all(os.path.exists(f"{EP}/voice/{r[0]}.mp3") for r in rows) and not (ONLY and any(r[0] in ONLY for r in rows))):
        continue
    C_ = spk_cfg(rows[0]); TTS_ = C_["voice"]
    text_ = C_.get("prefix", "") + "\n\n".join(r[1] for r in rows)
    ref = voice_profile(C_["match"]) if C_.get("match") else None
    pre = f"atempo={C_.get('tempo', 1.0)}," + C_.get("eq", "anull")
    best = None
    for k in range(C_.get("takes", 1)):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{TTS_}?output_format=mp3_44100_128", headers=H,
                          json={"text": text_, "model_id": C_.get("model", "eleven_v3"), "voice_settings": {"stability": C_.get("stability", 0.0)}}, timeout=240)
        if not r.ok:
            print("batch take failed", spk, k, r.status_code, r.text[:200], flush=True); continue
        tp = f"/tmp/batch_{spk}_{k}.mp3"; open(tp, "wb").write(r.content)
        outs = [f"/tmp/batch_{spk}_{k}_{i}.mp3" for i in range(len(rows))]
        split_take(tp, rows, outs)
        mi = next((i for i, r_ in enumerate(rows) if r_[0] == C_.get("match_line")), len(rows) - 1)
        pr = voice_profile(outs[mi], pre); gap = profile_gap(pr, ref) if ref else 0
        print(f"batch take {spk} {k}: line {rows[mi][0]} pitch {pr['pitch']:.0f} spread {pr['spread']:.0f} nasal {pr['nasal']:.2f} gap {gap:.2f}", flush=True)
        if best is None or gap < best[0]:
            best = (gap, tp, outs)
    if best is None:
        sys.exit(f"no usable batch take for {spk}")
    os.makedirs(f"{EP}/voice/raw", exist_ok=True)
    open(f"{EP}/voice/raw/batch_{spk}.mp3", "wb").write(open(best[1], "rb").read())
    for r_, o in zip(rows, best[2]):
        data = open(o, "rb").read(); open(f"{EP}/voice/{r_[0]}.mp3", "wb").write(data); open(f"{EP}/voice/raw/{r_[0]}.mp3", "wb").write(data)
    print("batch recorded", spk, [r_[0] for r_ in rows], "gap", round(best[0], 2), flush=True)


for row in lines:
    name, text = row[0], row[1]
    text = CFG.get("tts_text", {}).get(name, text)      # voice-only rewrite (emotion tags), captions keep lines.json
    C_ = spk_cfg(row); TTS_ = C_.get("voice", TTS) if C_ is not CFG else TTS
    out = f"{EP}/voice/{name}.mp3"
    if os.path.exists(out) and not (ONLY and name in ONLY):
        continue
    if C_ is not CFG and C_.get("batch"):
        continue
    if C_.get("takes", 1) > 1 and C_.get("match") and not C_.get("sts"):
        # record several takes and keep the one that sounds most like the approved audition
        ref = voice_profile(C_["match"]); best = None
        pre = f"atempo={C_.get('tempo', 1.0)}," + C_.get("eq", "anull")
        for k in range(C_["takes"]):
            r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{TTS_}?output_format=mp3_44100_128", headers=H,
                              json={"text": C_.get("prefix", "") + text, "model_id": C_.get("model", "eleven_v3"),
                                    "voice_settings": {"stability": C_.get("stability", 0.0)}}, timeout=180)
            if not r.ok:
                print("take failed", name, k, r.status_code, r.text[:200], flush=True); continue
            tp = f"/tmp/take_{name}_{k}.mp3"; open(tp, "wb").write(r.content)
            pr = voice_profile(tp, pre); gap = profile_gap(pr, ref)
            print(f"take {name} {k}: pitch {pr['pitch']:.0f} spread {pr['spread']:.0f} bright {pr['bright']:.0f} nasal {pr['nasal']:.2f} gap {gap:.2f}", flush=True)
            if best is None or gap < best[0]:
                best = (gap, tp)
        if best is None:
            sys.exit(f"no usable take for {name}")
        data = open(best[1], "rb").read()
        open(f"{EP}/voice/raw/{name}.mp3", "wb").write(data); open(out, "wb").write(data)
        print("recorded", name, "best gap", round(best[0], 2), "ref", {k: round(v, 2) for k, v in ref.items()}, flush=True)
        continue
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{TTS_}?output_format=mp3_44100_128", headers=H,
                      json={"text": C_.get("prefix", "") + text, "model_id": C_.get("model", "eleven_v3"), "voice_settings": {"stability": C_.get("stability", 0.0)}}, timeout=180)
    if not r.ok:
        sys.exit(f"ElevenLabs text-to-speech failed {r.status_code}: {r.text[:400]}")
    open(f"{EP}/voice/raw/{name}.mp3", "wb").write(r.content)
    if not C_.get("sts"):
        open(out, "wb").write(r.content); print("recorded", name, flush=True); continue
    r = requests.post(f"https://api.elevenlabs.io/v1/speech-to-speech/{C_['sts']}?output_format=mp3_44100_128", headers=H,
                      files={"audio": open(f"{EP}/voice/raw/{name}.mp3", "rb")},
                      data={"model_id": "eleven_multilingual_sts_v2", "remove_background_noise": "false",
                            "voice_settings": json.dumps({"stability": 0.4, "similarity_boost": 0.95, "style": 0.0})}, timeout=180)
    if not r.ok:
        sys.exit(f"ElevenLabs speech-to-speech failed {r.status_code}: {r.text[:400]}")
    open(out, "wb").write(r.content)
    print("recorded", name, flush=True)

# tighten pauses, pace up 7%, then lay the lines end to end with 0.25s gaps
def af(tempo, pitch=None, eq=None):
    return (f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
            "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
            f"silenceremove=stop_periods=-1:stop_threshold=-35dB:stop_duration=0.32:stop_silence=0.26," +
            _pitch_tempo(tempo, pitch) + ("," + eq if eq else ""))


def _pitch_tempo(tempo, pitch=None):
    """optional pitch drop (voice.json "pitch": 0.89 = ~2 semitones deeper) with the net speed still = tempo"""
    p = float(CFG.get("pitch", 1.0) if pitch is None else pitch)
    pre = f"aresample=44100,asetrate={int(44100 * p)},aresample=44100," if p != 1.0 else ""
    t = tempo / p
    chain = []
    while t > 2.0:
        chain.append("atempo=2.0"); t /= 2.0
    chain.append(f"atempo={t:.4f}")
    return pre + ",".join(chain)


AF = (f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
      "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
      f"silenceremove=stop_periods=-1:stop_threshold=-35dB:stop_duration=0.32:stop_silence=0.26,atempo={CFG.get('tempo', 1.07)}")
t = 0.2; timing = []; parts = []
for row in lines:
    name, text = row[0], row[1]; C_ = spk_cfg(row)
    w = f"{EP}/voice/tight/{name}.wav"
    eq_ = C_.get("eq") if C_ is not CFG else None
    tempo_ = CFG.get("line_tempo", {}).get(name, C_.get("tempo", 1.07))
    if C_ is not CFG and C_.get("match") and C_.get("normalize", True):
        # one correction for the whole performance (the batch take), so every line keeps the same voice
        ref = voice_profile(C_["match"])
        src_ = f"{EP}/voice/raw/batch_{row[2]}.mp3" if C_.get("batch") and os.path.exists(f"{EP}/voice/raw/batch_{row[2]}.mp3") else f"{EP}/voice/{name}.mp3"
        cur = voice_profile(src_, af(tempo_, C_.get("pitch", 1.0), eq_))
        ratio = max(0.7, min(1.45, ref["pitch"] / max(60.0, cur["pitch"])))
        g = max(0.0, min(4.0, 30 * math.log10(ref["nasal"] / max(0.05, cur["nasal"]))))
        eq_ = f"rubberband=pitch={ratio:.4f}:formant=preserved," + (eq_ or "anull") + f",equalizer=f=1150:t=q:w=0.8:g={g:.1f},volume=-4dB,alimiter=limit=0.89:level=false"
        print(f"normalize {name}: pitch {cur['pitch']:.0f}->{ref['pitch']:.0f} (x{ratio:.3f}) nasal {cur['nasal']:.2f}->{ref['nasal']:.2f} (+{g:.1f}dB)", flush=True)
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", f"{EP}/voice/{name}.mp3", "-af", af(tempo_, C_.get("pitch", 1.0), eq_), "-ar", "44100", "-ac", "1", w)
    d = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w).stdout)
    err = subprocess.run(["ffmpeg", "-i", w, "-af", "silencedetect=n=-35dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]; se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    timing.append(dict(id=name, text=re.sub(r"\[[a-z ]+\]\s*", "", text), start=round(t, 3), end=round(t + d, 3),
                       pauses=[(round(t + a, 2), round(t + b, 2)) for a, b in zip(ss, se)]))
    parts.append(w); t += d + 0.25
json.dump(timing, open(f"{EP}/timing.json", "w"), indent=1)
sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.25", "/tmp/gap.wav")
sh("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.2", "/tmp/lead.wav")
open("/tmp/list.txt", "w").write("file '/tmp/lead.wav'\n" + "".join(f"file '{os.path.abspath(p)}'\nfile '/tmp/gap.wav'\n" for p in parts))
sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "/tmp/list.txt", "-c", "pcm_s16le", f"{EP}/voice.wav")
print("voice.wav", round(t, 2), "sec")
for x in timing:
    print(f"{x['start']:6.2f}-{x['end']:6.2f} {x['id']}: {x['text'][:70]}")
