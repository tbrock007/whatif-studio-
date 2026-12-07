"""Pull every CMU mocap take whose description mentions dancing, run forward kinematics on the ASF/AMC skeleton
and save compact joint paths (z-up metres, 24 fps) to kit/mocap/<trial>.json plus an index.json of descriptions.
CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu: free for any use, credit requested."""
import json, math, os, re, sys, urllib.request
import numpy as np

OUT = "kit/mocap"; os.makedirs(OUT, exist_ok=True)
BASE = "http://mocap.cs.cmu.edu"
UA = {"User-Agent": "Mozilla/5.0"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("latin-1")


def euler(x, y, z):          # static xyz: R = Rz Ry Rx
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def parse_asf(txt):
    bones = {"root": dict(dir=np.zeros(3), len=0.0, axis=np.zeros(3), dof=["rx", "ry", "rz"], parent=None)}
    sec = None; cur = None; children = {}
    for line in txt.splitlines():
        l = line.strip()
        if not l or l.startswith("#"): continue
        if l.startswith(":"):
            sec = l.split()[0]; continue
        if sec == ":bonedata":
            w = l.split()
            if w[0] == "begin": cur = {}
            elif w[0] == "end": bones[cur["name"]] = dict(dir=cur["dir"], len=cur["len"], axis=cur["axis"], dof=cur.get("dof", []), parent=None)
            elif w[0] == "name": cur["name"] = w[1]
            elif w[0] == "direction": cur["dir"] = np.array(list(map(float, w[1:4])))
            elif w[0] == "length": cur["len"] = float(w[1])
            elif w[0] == "axis": cur["axis"] = np.radians(np.array(list(map(float, w[1:4]))))
            elif w[0] == "dof": cur["dof"] = w[1:]
        elif sec == ":hierarchy":
            w = l.split()
            if w[0] in ("begin", "end"): continue
            for c in w[1:]: bones[c]["parent"] = w[0]; children.setdefault(w[0], []).append(c)
    order = []
    def walk(n):
        order.append(n)
        for c in children.get(n, []): walk(c)
    walk("root")
    for b in bones.values():
        b["C"] = euler(*b["axis"]); b["Ci"] = b["C"].T
    return bones, order


def parse_amc(txt):
    frames, cur = [], None
    for line in txt.splitlines():
        l = line.strip()
        if not l or l.startswith("#") or l.startswith(":"): continue
        w = l.split()
        if w[0].isdigit() and len(w) == 1:
            cur = {}; frames.append(cur)
        elif cur is not None:
            cur[w[0]] = list(map(float, w[1:]))
    return frames


KEEP = ["root", "lhipjoint", "lfemur", "ltibia", "lfoot", "rhipjoint", "rfemur", "rtibia", "rfoot", "lowerback", "thorax",
        "lowerneck", "upperneck", "head", "lclavicle", "lhumerus", "lradius", "lwrist", "rclavicle", "rhumerus", "rradius", "rwrist"]
U = 0.0254 / 0.45                     # asf length unit -> metres


def fk(bones, order, fr):
    M, P = {}, {}
    for n in order:
        b = bones[n]; m = fr.get(n, [])
        if n == "root":
            r = euler(*np.radians(m[3:6]))
            M[n] = b["C"] @ r @ b["Ci"]; P[n] = np.array(m[:3]) * U
            continue
        rot = [0.0, 0.0, 0.0]
        for k, d in enumerate(b["dof"]):
            if k < len(m): rot["xyz".index(d[1])] = math.radians(m[k])
        M[n] = M[b["parent"]] @ b["C"] @ euler(*rot) @ b["Ci"]
        P[n] = P[b["parent"]] + b["len"] * U * (M[n] @ b["dir"])
    return P


def convert(tid, asf, amc, desc):
    bones, order = parse_asf(asf); frames = parse_amc(amc)[::5]       # 120 fps -> 24 fps
    frames = frames[:24 * 40]
    out = []
    for fr in frames:
        P = fk(bones, order, fr)
        out.append([[round(float(P[j][0]), 3), round(float(-P[j][2]), 3), round(float(P[j][1]), 3)] for j in KEEP])   # y-up -> z-up
    a = np.array(out); a[:, :, 2] -= a[:, :, 2].min()                  # feet on the floor
    json.dump(dict(id=tid, desc=desc, fps=24, joints=KEEP, frames=a.round(3).tolist()), open(f"{OUT}/{tid}.json", "w"), separators=(",", ":"))
    return len(out)


if "--probe" in sys.argv:
    for u in (f"{BASE}/search.php?subjectnumber=5", f"{BASE}/subjects/05/", f"{BASE}/search.php?subjectnumber=%25&motion=dance"):
        try:
            h = get(u); i = max(0, h.find("05_01")); print("=====", u, len(h)); print(h[max(0, i - 1500): i + 2500])
        except Exception as e:
            print("=====", u, e)
    sys.exit(0)
html = get(f"{BASE}/search.php?subjectnumber=%25&motion=%25&maincat=%25&subcat=%25&subtext=yes")
rows = re.findall(r"(\d{2,3}_\d{2,3})</[^>]+>.*?<td[^>]*>([^<]*)</td>", html, re.S)
if not rows:                                            # fall back: walk each subject page
    rows = []
    for s in range(1, 145):
        try:
            h = get(f"{BASE}/search.php?subjectnumber={s}")
        except Exception:
            continue
        rows += re.findall(r"(\d{2,3}_\d{2,3})\D[^\n]{0,400}?<td[^>]*>([^<]{3,120})</td>", h, re.S)
dance = {}
for tid, d in rows:
    d = " ".join(d.split())
    if re.search(r"danc|salsa|charleston|lindy|disco|ballet|hip.?hop|jig|twist|shuffle|step|swing|moonwalk|break", d, re.I):
        dance[tid] = d
print(len(rows), "trials seen,", len(dance), "dance-ish")
index = {}
for tid, d in sorted(dance.items()):
    s = tid.split("_")[0]
    try:
        asf = get(f"{BASE}/subjects/{s.zfill(2)}/{s.zfill(2)}.asf")
        amc = get(f"{BASE}/subjects/{s.zfill(2)}/{tid}.amc")
        n = convert(tid, asf, amc, d); index[tid] = dict(desc=d, frames=n)
        print("ok", tid, n, d)
    except Exception as e:
        print("skip", tid, e)
json.dump(index, open(f"{OUT}/index.json", "w"), indent=1)
