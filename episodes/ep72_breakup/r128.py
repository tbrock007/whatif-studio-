"""'128-bit' renderer: OpenGL (llvmpipe) drop-in for r64.render. Per-pixel lit smooth shading, shadow map from the key
light, procedural turf with AA markings, 4x MSAA, depth for DOF. Patches r64/ps1/s63 so existing scenes use it."""
import math, os, sys, random
import numpy as np, cv2, moderngl
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ps1, r64
from ps1 import Mesh, EMIT, NOCULL, NOFOG

RW, RH = r64.RW, r64.RH
CTX = moderngl.create_standalone_context(backend="egl")

# ---------- per-vertex normals on the shared Mesh ----------
def _quad(self, pts, col, nrm, flag=0, vn=None):
    self.q.append(np.asarray(pts, np.float32)); self.n.append(nrm); self.c.append(col); self.f.append(flag)
    if not hasattr(self, "vn"): self.vn = []
    while len(self.vn) < len(self.q) - 1: self.vn.append(None)
    self.vn.append(None if vn is None else np.asarray(vn, np.float32))
Mesh.quad = _quad

def tris(m):
    out = []
    for (V, N, c, f) in getattr(m, "tb", []):
        n = len(V); out.append(np.hstack([V, N, np.tile(c, (n, 1)), np.full((n, 1), f, np.float32)]).astype(np.float32))
    q = _tris_quads(m)
    if q is not None: out.append(q)
    return np.vstack(out) if out else None

def _tris_quads(m):
    if not m.q: return None
    Q = np.stack(m.q).astype(np.float32); N = np.asarray(m.n, np.float32); C = np.asarray(m.c, np.float32) / 255.0
    F = np.asarray(m.f, np.float32)
    vn = getattr(m, "vn", [None] * len(m.q)); vn += [None] * (len(m.q) - len(vn))
    VN = np.stack([v if v is not None else np.repeat(N[i][None], 4, 0) for i, v in enumerate(vn)]).astype(np.float32)
    idx = [0, 1, 2, 0, 2, 3]
    P = Q[:, idx].reshape(-1, 3); NN = VN[:, idx].reshape(-1, 3)
    CC = np.repeat(C, 6, 0); FF = np.repeat(F, 6)[:, None]
    return np.hstack([P, NN, CC, FF]).astype(np.float32)

# ---------- smooth primitives ----------
def ellip(m, M, rad, col, off=(0, 0, 0), lat=6, lon=10, flag=0):
    lat, lon = max(4, lat * 2), max(8, lon * 2)
    rx, ry, rz = rad if hasattr(rad, "__len__") else (rad, rad, rad); ox, oy, oz = off; R = M[:3, :3]
    def P(i, j):
        th = math.pi * i / lat; ph = 2 * math.pi * j / lon
        return np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)], np.float32)
    inv = np.array([1 / rx, 1 / ry, 1 / rz], np.float32)
    for i in range(lat):
        for j in range(lon):
            ps = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            pts = [(M @ np.array([ox + rx * p[0], oy + ry * p[1], oz + rz * p[2], 1], np.float32))[:3] for p in ps]
            vns = []
            for p in ps:
                n = R @ (p * inv); vns.append(n / (np.linalg.norm(n) + 1e-9))
            n = sum(vns); n /= np.linalg.norm(n) + 1e-9
            m.quad(pts, col, n, flag, vns)

def prism(m, M, r, length, col, off=(0, 0, 0), sides=8, flag=0, ry=None):
    sides = max(12, sides * 2); ry = r if ry is None else ry; ox, oy, oz = off; h = length / 2; R = M[:3, :3]
    ang = [2 * math.pi * i / sides for i in range(sides)]
    def W_(x, y, z): return (M @ np.array([x, y, z, 1], np.float32))[:3]
    def nr(a):
        n = R @ np.array([math.cos(a) / r, math.sin(a) / ry, 0], np.float32); return n / np.linalg.norm(n)
    for i in range(sides):
        a, b = ang[i], ang[(i + 1) % sides]
        pa = (ox + r * math.cos(a), oy + ry * math.sin(a)); pb = (ox + r * math.cos(b), oy + ry * math.sin(b))
        na, nb = nr(a), nr(b)
        m.quad([W_(pa[0], pa[1], oz - h), W_(pb[0], pb[1], oz - h), W_(pb[0], pb[1], oz + h), W_(pa[0], pa[1], oz + h)],
               col, (na + nb) / 2, flag, [na, nb, nb, na])
    for zc, nz in ((oz + h, 1), (oz - h, -1)):
        c = W_(ox, oy, zc); nn = R @ np.array([0, 0, nz], np.float32)
        for i in range(sides):
            a, b = ang[i], ang[(i + 1) % sides]
            m.quad([c, W_(ox + r * math.cos(a), oy + ry * math.sin(a), zc), W_(ox + r * math.cos(b), oy + ry * math.sin(b), zc), c], col, nn, flag)

# ---------- shaders ----------
VS = """#version 330
uniform mat4 VP; uniform mat4 LVP;
in vec3 p; in vec3 n; in vec3 c; in float fl;
out vec3 wp; out vec3 wn; out vec3 vc; out float vf; out vec4 lp;
void main(){ wp=p; wn=n; vc=c; vf=fl; lp=LVP*vec4(p,1.0); gl_Position=VP*vec4(p,1.0); }"""
FS = """#version 330
uniform vec3 cam; uniform vec3 key; uniform vec3 fill; uniform vec3 kc; uniform vec3 fc; uniform vec3 fogc;
uniform mat4 BM; uniform vec2 fogr; uniform sampler2D sm; uniform sampler2D paint; uniform sampler2D scr; uniform int ground; uniform float useShadow;
in vec3 wp; in vec3 wn; in vec3 vc; in float vf; in vec4 lp;
layout(location=0) out vec4 o; layout(location=1) out float dep;
float hash(vec2 q){ return fract(sin(dot(q, vec2(12.9898,78.233)))*43758.5453); }
float band(float v, float w){ float fw=fwidth(v)*0.75; return 1.0-smoothstep(w-fw, w+fw, abs(v)); }
vec3 turf(vec2 q){
  float ax=abs(q.x); vec3 col;
  float g = hash(floor(q*6.0))*0.10 + hash(floor(q*1.3))*0.06;
  if (q.y<-12.0||q.y>112.0||ax>37.0) return vec3(0.16,0.17,0.27);
  if (ax>27.3) return vec3(0.13,0.38,0.17)*(0.92+g);
  if (q.y<0.0||q.y>100.0) col=vec3(0.11,0.16,0.43)*(0.95+g*0.5);
  else col = (mod(floor(q.y/5.0),2.0)>0.5 ? vec3(0.196,0.58,0.235) : vec3(0.165,0.50,0.196))*(0.88+g);
  vec4 pt = texture(paint, vec2((q.x+30.0)/60.0, (112.0-q.y)/124.0));
  col = mix(col, vec3(0.86,0.70,0.22), pt.g*0.95);
  float m = pt.r;
  return mix(col, vec3(0.93,0.93,0.89), m);
}
float shadow(){
  vec3 s=lp.xyz/lp.w*0.5+0.5;
  if (s.x<0.0||s.x>1.0||s.y<0.0||s.y>1.0||s.z>1.0) return 1.0;
  float sh=0.0; vec2 ts=1.0/vec2(textureSize(sm,0));
  for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ float d=texture(sm, s.xy+vec2(i,j)*ts*1.5).r; sh += (s.z-0.0015>d)?0.0:1.0; }
  return sh/9.0;
}
void main(){
  vec3 N=normalize(cross(dFdx(wp), dFdy(wp))); if (dot(N,wn)<0.0) N=-N; vec3 V=normalize(cam-wp);
  if (dot(N,V)<0.0 && vf<1.5) N=-N;
  vec3 base = ground==1 ? turf(wp.xy) : vc;
  int f=int(vf+0.5);
  vec3 col;
  if ((f&16)==16) base=texture(scr, vec2((wp.x+16.0)/32.0, (wp.z-22.6)/11.8)).rgb;
  if ((f&128)==128) base=texture(scr, (BM*vec4(wp,1.0)).xy).rgb;
  if ((f&1)==1) col=base;
  else {
    float S = useShadow>0.5 ? shadow() : 1.0;
    float kd=max(dot(N,key),0.0); float fd=max(dot(N,fill),0.0);
    vec3 H=normalize(key+V); float sp=pow(max(dot(N,H),0.0), 40.0)*0.08*(ground==1?0.3:1.0);
    float rim=pow(1.0-max(dot(N,V),0.0),3.0)*0.18;
    vec3 amb=mix(vec3(0.20,0.22,0.30), vec3(0.34,0.36,0.44), N.z*0.5+0.5);
    col = base*(amb + kd*kc*S*0.95 + fd*fc*0.32) + sp*S*kc + rim*vec3(0.5,0.6,0.9);
  }
  float d=length(cam-wp);
  if ((f&4)==0) col=mix(col, fogc, clamp((d-fogr.x)/(fogr.y-fogr.x),0.0,0.8));
  o=vec4(col,1.0); dep=d;
}"""
SVS = """#version 330
uniform mat4 LVP; in vec3 p; in vec3 n; in vec3 c; in float fl;
void main(){ gl_Position=LVP*vec4(p,1.0); }"""
SFS = """#version 330
void main(){}"""
MVS = """#version 330
uniform mat4 VP; in vec3 p; in vec3 n; in vec3 c; in float fl; void main(){ gl_Position=VP*vec4(p,1.0); }"""
MFS = """#version 330
out vec4 o; void main(){ o=vec4(1.0); }"""
PROG = CTX.program(vertex_shader=VS, fragment_shader=FS)
SPROG = CTX.program(vertex_shader=SVS, fragment_shader=SFS)
MPROG = CTX.program(vertex_shader=MVS, fragment_shader=MFS)
SMAP = CTX.depth_texture((2048, 2048)); SMAP.compare_func = ""; SMAP.filter = (moderngl.NEAREST, moderngl.NEAREST)
SFBO = CTX.framebuffer(depth_attachment=SMAP)
_FBO = {}
def fbos(W, H):
    if (W, H) not in _FBO:
        c = CTX.renderbuffer((W, H), 4, samples=4); dd = CTX.renderbuffer((W, H), 1, samples=4, dtype="f4")
        z = CTX.depth_renderbuffer((W, H), samples=4)
        ms = CTX.framebuffer([c, dd], z)
        c2 = CTX.renderbuffer((W, H), 4); d2 = CTX.renderbuffer((W, H), 1, dtype="f4")
        rs = CTX.framebuffer([c2, d2])
        mk = CTX.framebuffer([CTX.renderbuffer((W, H), 4)])
        _FBO[(W, H)] = (ms, rs, mk)
    return _FBO[(W, H)]

def look_vp(cam, W, H, near=0.1, far=420.0):
    r, u, f = cam.r, cam.u, cam.f
    V = np.eye(4, dtype=np.float32); V[0, :3] = r; V[1, :3] = u; V[2, :3] = -f
    V[:3, 3] = -V[:3, :3] @ cam.p
    sx = 1.0 / math.tan(math.radians(cam.fov) / 2); sy = sx * W / H
    P = np.zeros((4, 4), np.float32); P[0, 0] = sx; P[1, 1] = sy
    P[2, 2] = -(far + near) / (far - near); P[2, 3] = -2 * far * near / (far - near); P[3, 2] = -1
    return P @ V

def light_vp(center, size=34.0):
    L = r64.KEYL; eye = center + L * 60
    f = -L; r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    V = np.eye(4, dtype=np.float32); V[0, :3] = r; V[1, :3] = u; V[2, :3] = -f; V[:3, 3] = -V[:3, :3] @ eye
    P = np.eye(4, dtype=np.float32); P[0, 0] = P[1, 1] = 1 / size; P[2, 2] = -2 / 140.0; P[2, 3] = -1.0 * (140 + 0.1) / 140
    return P @ V

def vao_for(data, prog, cache=None):
    vbo = CTX.buffer(data.tobytes())
    names = [n for n in ("p", "n", "c", "fl") if n in prog]
    fmt = " ".join({"p": "3f", "n": "3f", "c": "3f", "fl": "1f"}[n] if n in names else {"p": "12x", "n": "12x", "c": "12x", "fl": "4x"}[n] for n in ("p", "n", "c", "fl"))
    return CTX.vertex_array(prog, [(vbo, fmt, *names)]), vbo

def quads_to_data(arr):
    if arr is None: return None
    Q, N, C, F = arr
    idx = [0, 1, 2, 0, 2, 3]
    P = Q[:, idx].reshape(-1, 3); NN = np.repeat(N, 6, 0); CC = np.repeat(C / 255.0, 6, 0); FF = np.repeat(F.astype(np.float32), 6)[:, None]
    return np.hstack([P, NN, CC, FF]).astype(np.float32)

import world128
STAD = tris(world128.build_stadium())
PAINT = CTX.texture(world128.build_paint().shape[1::-1], 3, world128.build_paint().tobytes())
PAINT.build_mipmaps(); PAINT.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
try: PAINT.anisotropy = 16.0
except Exception: pass
_J = world128.jumbo_texture(); SCR = CTX.texture((_J.shape[1], _J.shape[0]), 3, _J.tobytes()); SCR.build_mipmaps(); SCR.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
_STATIC = {}
def static_vao(key, data):
    if key not in _STATIC: _STATIC[key] = vao_for(data, PROG)
    return _STATIC[key][0]
GROUND = np.array([[x, y, 0, 0, 0, 1, 0.3, 0.6, 0.3, 0] for (x, y) in
                   ((-70, -60), (70, -60), (70, 180), (-70, -60), (70, 180), (-70, 180))], np.float32)
LINEQ = quads_to_data(ps1.LINE); LOSQ = quads_to_data(ps1.LOS)

_SKY = {}
def skyimg(W, H):
    if (W, H) not in _SKY:
        g = np.linspace(0, 1, H)[:, None]
        _SKY[(W, H)] = ((np.array([6, 8, 24]) * (1 - g) + np.array([46, 54, 104]) * g)[:, None, :] * np.ones((1, W, 1))).astype(np.float32)
    return _SKY[(W, H)]

BM = np.eye(4, dtype=np.float32)
def render(cam, actors=None, W=RW, H=RH, line=True, los=False, flash=0, t=0.0, extra=None, world=True, bg=(40, 42, 60), focus=None, dof=1.0, post=None):
    r64.SHADOWS = []; world128.SHADOWS.clear()
    m = Mesh()
    if actors: actors(m)
    act = tris(m)
    data = act if act is not None else np.zeros((3, 10), np.float32)
    ground_n = 0
    VP = look_vp(cam, W, H)
    tgt = cam.p + cam.f * (focus if focus else 10.0); tgt[2] = 0
    LVP = light_vp(tgt)
    # shadow pass (actors + stadium)
    SFBO.use(); SFBO.clear(depth=1.0); CTX.enable(moderngl.DEPTH_TEST); CTX.disable(moderngl.CULL_FACE)
    SPROG["LVP"].write(LVP.T.astype("f4").tobytes())
    if act is not None:
        sv, sb = vao_for(data, SPROG); sv.render(); sv.release(); sb.release()
    # main pass
    ms, rs, mk = fbos(W, H)
    ms.use(); ms.clear(0, 0, 0, 0, depth=1.0)
    fog = r64.draw.__defaults__[1]
    P_ = PROG
    P_["VP"].write(VP.T.astype("f4").tobytes()); P_["LVP"].write(LVP.T.astype("f4").tobytes())
    P_["cam"].value = tuple(cam.p.tolist()); P_["key"].value = tuple(r64.KEYL.tolist()); P_["fill"].value = tuple(r64.FILL.tolist())
    P_["kc"].value = tuple(r64.KC.tolist()); P_["fc"].value = tuple(r64.FC.tolist())
    P_["fogc"].value = tuple((r64.FOG / 255.0).tolist()); P_["fogr"].value = (float(fog[0]), float(fog[1]))
    P_["useShadow"].value = 1.0
    if "BM" in P_: P_["BM"].write(BM.T.astype("f4").tobytes())
    SMAP.use(0); P_["sm"].value = 0; PAINT.use(1); P_["paint"].value = 1; SCR.use(2); P_["scr"].value = 2
    if world:
        P_["ground"].value = 1; static_vao("ground", GROUND).render()
        P_["ground"].value = 0; static_vao("stad", STAD).render()
    P_["ground"].value = 0
    if act is not None:
        rv, rb = vao_for(data, P_); rv.render(); rv.release(); rb.release()
    CTX.copy_framebuffer(rs, ms)
    col = np.frombuffer(rs.read(components=4, attachment=0), np.uint8).reshape(H, W, 4)[::-1]
    D = np.frombuffer(rs.read(components=1, attachment=1, dtype="f4"), np.float32).reshape(H, W)[::-1].copy()
    al = col[..., 3:4].astype(np.float32) / 255
    if world: bgim = skyimg(W, H)
    elif hasattr(bg[0], "__len__"):
        g = np.linspace(0, 1, H)[:, None, None]; bgim = (np.array(bg[0], np.float32) * (1 - g) + np.array(bg[1], np.float32) * g) * np.ones((1, W, 1), np.float32)
    else: bgim = np.full((H, W, 3), bg, np.float32)
    a = (col[..., :3].astype(np.float32) * al + bgim * (1 - al))
    D[al[..., 0] < 0.5] = 900.0
    # chroma key line: footprint mask, painted only on green pixels
    if world and (line or los):
        ai = a.astype(np.int16)
        green = (ai[..., 1] > ai[..., 0] + 14) & (ai[..., 1] > ai[..., 2] + 14) & (ai[..., 1] > 36)
        for on, q, cc in ((los, LOSQ, (70, 140, 255)), (line, LINEQ, (255, 216, 30))):
            if not on: continue
            mk.use(); mk.clear(0, 0, 0, 0); CTX.disable(moderngl.DEPTH_TEST)
            MPROG["VP"].write(VP.T.astype("f4").tobytes())
            mv, mb = vao_for(q, MPROG); mv.render(); mv.release(); mb.release(); CTX.enable(moderngl.DEPTH_TEST)
            mm = (np.frombuffer(mk.read(components=1), np.uint8).reshape(H, W)[::-1] > 0) & green
            shade = np.clip(a[..., 1] / 150.0, 0.75, 1.12)
            for c in range(3): a[..., c] = np.where(mm, np.clip(cc[c] * shade, 0, 255), a[..., c])
    a = np.clip(a, 0, 255).astype(np.uint8)
    if flash and world:
        a = a.copy(); rnd = random.Random(int(t * 15))
        for _ in range(int(flash)):
            fx, fy = rnd.randrange(W), rnd.randrange(int(H * 0.6))
            if D[fy, fx] > 25 and int(a[fy, fx, 2]) > int(a[fy, fx, 1]) - 10: a[max(0, fy - 2):fy + 3, max(0, fx - 2):fx + 3] = 255
    if post is not None: a = post(a)
    im = Image.fromarray(a)
    if extra: extra(ImageDraw.Draw(im))
    out = np.asarray(im).copy()
    if dof and (W, H) == (RW, RH):
        if focus is None:
            c_ = D[int(H * 0.35):int(H * 0.65), int(W * 0.4):int(W * 0.6)]; focus = float(np.percentile(c_, 30))
        coc = np.clip(np.abs(1.0 / np.maximum(D, 0.3) - 1.0 / focus) * focus * 0.55 * dof, 0, 1)
        coc = cv2.GaussianBlur(coc.astype(np.float32), (0, 0), 6)
        b1 = cv2.GaussianBlur(out, (0, 0), 3); b2 = cv2.GaussianBlur(out, (0, 0), 7); b3 = cv2.GaussianBlur(out, (0, 0), 13)
        x = (coc * 3)[..., None]
        o = np.where(x < 1, out * (1 - x) + b1 * x, np.where(x < 2, b1 * (2 - x) + b2 * (x - 1), b2 * (3 - x) + b3 * (x - 2)))
        out = np.clip(o, 0, 255).astype(np.uint8)
    return out

def install(*mods):
    """swap the renderer, smooth primitives and the new people into already-imported scene modules"""
    for mod in (ps1, r64) + mods:
        for name, fn in (("render", render), ("ellip", world128.ellip), ("prism", world128.prism), ("person", world128.person)):
            if hasattr(mod, name): setattr(mod, name, fn)
