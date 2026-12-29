"""Writes figure1.svg. Every curve, contour and arrow is computed from the two toy losses below."""
import numpy as np

# textbook preset (style.py show textbook)
INK, INK2, MUTED = "#111111", "#3A3A3A", "#595959"
DATA, DATA_S, DATA_F, DATA_M = "#222222", "#777777", "#F3F3F3", "#C9C9C9"
P_WASH, P_FILL, P_STROKE, P_INK, P_MID = "#F7FAFE", "#E6EEF8", "#1F5FA9", "#1B559A", "#BFD3EC"
CARD_F, CARD_S = "#FCFCFC", "#9A9A9A"
W, H = 800, 284
o = []
f1 = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
def text(x, y, s, cls="t-sub", fill=INK2, anchor="middle", extra=""):
    o.append(f'<text class="{cls}" x="{f1(x)}" y="{f"{y:.2f}".rstrip("0").rstrip(".")}" text-anchor="{anchor}" fill="{fill}"{extra}>{s}</text>')
def poly(pts, close=False):
    return "M" + "L".join(f"{f1(a)} {f1(b)}" for a, b in pts) + ("Z" if close else "")

# ---------- toy 1-D loss for (a) ----------
AX, AY, AW, AH = 30, 68, 236, 160            # plot area
BASE = AY + AH                               # axis
RHO_A = 17
xs = np.arange(0, AW + .01, .5)
C1, G1, C2, G2 = 74, 9.5, 168, 30         # sharp and flat well: centre, width
def l1_raw(x, tilt, d2):
    return 1.0 - 0.93*np.exp(-(x-C1)**2/(2*G1**2)) - d2*np.exp(-(x-C2)**2/(2*G2**2)) + tilt*(C2-x) + 0.10*(np.minimum(x-C1, 0)/C1)**2
def amin(f, lo, hi):
    g = np.linspace(lo, hi, 4001); v = f(g); k = v.argmin(); return g[k], v[k]
# solve for equal minima, and for a sharp well whose two walls are equally high at +-radius
tilt, d2 = 0.0, .93
for _ in range(400):
    f = lambda x: l1_raw(x, tilt, d2)
    (p1, v1), (p2, v2) = amin(f, 60, 90), amin(f, 140, 200)
    tilt += .01*(f(p1+RHO_A) - f(p1-RHO_A)); d2 += .3*(v2-v1)
print("tilt", tilt, "d2", d2)
l1 = lambda x: l1_raw(x, tilt, d2)
L1 = l1(xs)
fine = np.linspace(-RHO_A, RHO_A, 137)
S1 = np.array([l1(x + fine).max() for x in xs])
sy = lambda v: BASE - 14 - v*(AH-34)/1.22
# minima
i1 = np.argmin(np.where(xs < 100, L1, 9)); i2 = np.argmin(np.where(xs > 120, L1, 9)); ib = np.argmin(S1)
print("minima", xs[i1], L1[i1], xs[i2], L1[i2], "SAM loss there", S1[i1], S1[i2], "SAM min at", xs[ib], S1[ib])

# ---------- toy 2-D loss for (b) ----------
FW, FH = 132, 120
M1, SG1, M2, SG2 = np.array([31.6, 77.]), 12.15, np.array([96.9, 77.2]), 31.57
def l2(x, y):
    return (1 - np.exp(-((x-M1[0])**2+(y-M1[1])**2)/(2*SG1**2)) - np.exp(-((x-M2[0])**2+(y-M2[1])**2)/(2*SG2**2))
            + 6e-5*((x-71)**2+(y-64)**2))
def grad(p, h=1e-3):
    x, y = p
    return np.array([(l2(x+h, y)-l2(x-h, y))/(2*h), (l2(x, y+h)-l2(x, y-h))/(2*h)])
w = np.array([51.2, 68.]); RHO = 23.
gw = grad(w); eps = RHO*gw/np.linalg.norm(gw); adv = w + eps; ga = grad(adv)
ETA = 27/np.linalg.norm(ga)
sam, sgd = w - ETA*ga, w - ETA*gw
print("w", w, "adv", adv.round(1), "sam", sam.round(1), "sgd", sgd.round(1), "adv step end", (adv-ETA*ga).round(1))
print("loss w/adv/sam/sgd", [round(float(l2(*p)), 2) for p in (w, adv, sam, sgd)], "|g|", np.linalg.norm(gw), np.linalg.norm(ga))

def contours(level, step=3.0):
    """closed boundary loops of {loss < level}, clipped to the frame"""
    gx = np.concatenate([[-.01], np.arange(0, FW+.1, step), [FW+.01]])
    gy = np.concatenate([[-.01], np.arange(0, FH+.1, step), [FH+.01]])
    X, Y = np.meshgrid(gx, gy); Z = l2(X, Y) - level
    Z[0, :] = Z[-1, :] = Z[:, 0] = Z[:, -1] = 1e3
    seg = {}
    def ip(a, b, za, zb):
        t = za/(za-zb); return (round(a[0]+t*(b[0]-a[0]), 4), round(a[1]+t*(b[1]-a[1]), 4))
    for j in range(len(gy)-1):
        for i in range(len(gx)-1):
            c = [(gx[i], gy[j], Z[j, i]), (gx[i+1], gy[j], Z[j, i+1]), (gx[i+1], gy[j+1], Z[j+1, i+1]), (gx[i], gy[j+1], Z[j+1, i])]
            pts = []
            for k in range(4):
                a, b = c[k], c[(k+1) % 4]
                if (a[2] < 0) != (b[2] < 0):
                    pts.append((ip(a, b, a[2], b[2]), a[2] < 0))
            outs = [p for p, s in pts if s]; ins = [p for p, s in pts if not s]
            for a, b in zip(outs, ins):
                seg[a] = b
    loops = []
    while seg:
        s, p = seg.popitem(); loop = [s]
        while p != s:
            loop.append(p); p = seg.pop(p)
        loops.append(loop)
    return "".join(poly(l, True) for l in loops)
LEVELS = [(1.05, "#E6E6E6"), (.85, "#EBEBEB"), (.65, "#F0F0F0"), (.45, "#F5F5F5"), (.28, "#FAFAFA"), (.14, "#FFFFFF")]
landscape = f'<rect width="{FW}" height="{FH}" fill="#E0E0E0"/>' + "".join(
    f'<path d="{contours(l)}" fill="{c}" stroke="#B8B8B8" stroke-width="0.8"/>' for l, c in LEVELS)

markers = "".join(f'<marker id="ah-{n}" viewBox="0 0 10 8" refX="7.5" refY="4" markerWidth="8" markerHeight="6.4" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 4L0 8L2.5 4Z" fill="{c}"/></marker>\n'
                  for n, c in (("data", DATA), ("proposed", P_INK), ("ghost", P_MID), ("sgd", MUTED)))
o.append(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" data-style="textbook"
 width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="{INK}" font-family="Inter, 'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', sans-serif">
<defs><style>
.t-stage {{ font-size: 17px; font-weight: 600; }}
.t-mod {{ font-size: 15px; font-weight: 600; }}
.t-sub {{ font-size: 13px; font-weight: 400; }}
.t-ours {{ font-weight: 700; }}
</style>
{markers}<g id="landscape">{landscape}</g>
</defs>
<rect id="bg" width="{W}" height="{H}" fill="#FFFFFF"/>
<rect id="card-a" x="12" y="12" width="268" height="260" rx="2.5" fill="{CARD_F}" stroke="{CARD_S}" stroke-width="1"/>
<rect id="card-b" x="294" y="12" width="494" height="260" rx="2.5" fill="{P_WASH}" stroke="{P_STROKE}" stroke-width="1.36"/>''')
text(26, 37, "(a) SAM Objective", "t-stage", INK, "start")
text(308, 37, "(b) One SAM Update", "t-stage t-ours", INK, "start")

# ---------- panel (a) ----------
X = lambda v: AX + v
o.append(f'<g id="plot-a" data-lint="ignore">')
for i in (i1, i2):   # neighbourhoods
    o.append(f'<rect x="{f1(X(xs[i]-RHO_A))}" y="{AY}" width="{2*RHO_A}" height="{AH}" fill="{P_FILL}"/>')
o.append(f'<path d="{poly(zip(X(xs), sy(L1)))}" fill="none" stroke="{DATA}" stroke-width="1.6"/>')
o.append(f'<path d="{poly(zip(X(xs), sy(S1)))}" fill="none" stroke="{P_STROKE}" stroke-width="2.4"/>')
for i in (i1, i2):   # rise from the loss at the point to the worst loss nearby
    x = X(xs[i])
    o.append(f'<path d="M{f1(x)} {f1(sy(L1[i]))}V{f1(sy(S1[i]))}" stroke="{P_STROKE}" stroke-width="1.4" fill="none"/>')
    o.append(f'<circle cx="{f1(x)}" cy="{f1(sy(L1[i]))}" r="3.6" fill="#FFFFFF" stroke="{DATA}" stroke-width="1.4"/>')
    o.append(f'<path d="M{f1(x-5)} {f1(sy(S1[i]))}H{f1(x+5)}" stroke="{P_STROKE}" stroke-width="1.4" fill="none"/>')
o.append(f'<path d="M{AX} {AY-6}V{BASE}H{AX+AW}" fill="none" stroke="{DATA}" stroke-width="1.02"/>')
o.append('</g>')
A = dict(x1=X(xs[i1]), x2=X(xs[i2]), l1=sy(L1[i1]), s1=sy(S1[i1]), s2=sy(S1[i2]))
print({k: round(float(v), 1) for k, v in A.items()})
text(A["x1"], BASE+17, "sharp"); text(A["x2"], BASE+17, "flat")
text(AX+AW/2, BASE+36, "weights", fill=MUTED)
text(AX+6, AY+4, "loss", fill=MUTED, anchor="start")
mid = (A["x1"]+A["x2"])/2
text(mid, 92, "SAM loss", fill=P_INK); text(mid, 107, "(worst nearby)", fill=P_INK)
text(143, 198, "training", fill=DATA); text(143, 214, "loss", fill=DATA)
text(A["x2"]+RHO_A/2, 64, "radius", fill=P_INK)
o.append(f'<g data-lint="ignore"><path d="M{f1(A["x2"])} 75H{f1(A["x2"]+RHO_A)}M{f1(A["x2"])} 71V79M{f1(A["x2"]+RHO_A)} 71V79" fill="none" stroke="{P_INK}" stroke-width="1.2"/></g>')

# ---------- panel (b) ----------
FX, FY = [308, 475, 642], 76
heads = ["Climb to edge", "Descent there", "Step from start"]
# edges
A1 = f'fill="none" stroke="{DATA}" stroke-width="1.36" marker-end="url(#ah-data)"'
for i in (0, 1):
    o.append(f'<path class="edge" data-from="f{i+1}" data-to="f{i+2}" d="M {FX[i]+FW} 136 L {FX[i+1]-2} 136" {A1}/>')
o.append(f'<path class="edge" data-from="batch" data-to="f1" d="M 410 224 L 402 224 Q 394 224 394 216 L 394 198" {A1}/>')
o.append(f'<path class="edge" data-from="batch" data-to="f2" d="M 505 224 L 513 224 Q 521 224 521 216 L 521 198" {A1}/>')
o.append(f'<path class="edge" data-from="f3" data-to="f1" id="loop" d="M 708 196 L 708 248 Q 708 256 700 256 L 348 256 Q 340 256 340 248 L 340 198" {A1}/>')
text(596, 250, "new weights, until converged")
o.append(f'<rect id="batch" x="410" y="212" width="95" height="24" rx="1.75" fill="{DATA_F}" stroke="{DATA_S}" stroke-width="1.02"/>')
text(457.5, 228.55, "mini-batch", fill=DATA)
for i, h in enumerate(heads):
    x = FX[i]
    o.append(f'<circle cx="{x+11.5}" cy="61" r="11.5" fill="#FFFFFF" stroke="{P_STROKE}" stroke-width="1.02"/>')
    text(x+11.5, 65.55, str(i+1), fill=P_INK)
    text(x+27, 66.25, h, "t-mod", INK, "start")
    o.append(f'<use data-lint="ignore" xlink:href="#landscape" x="{x}" y="{FY}"/>')
    o.append(f'<rect id="f{i+1}" x="{x}" y="{FY}" width="{FW}" height="{FH}" fill="none" stroke="{DATA_S}" stroke-width="1.02"/>')
def at(i, p): return FX[i]+p[0], FY+p[1]
def vec(i, a, b, col, mk, width=1.8, dash=""):
    a, b = np.array(at(i, a)), np.array(at(i, b)); u = (b-a)/np.linalg.norm(b-a)
    e = b - 2*u                                   # marker tip lands 2u past the path end
    o.append(f'<path d="M{f1(a[0])} {f1(a[1])}L{f1(e[0])} {f1(e[1])}" fill="none" stroke="{col}" stroke-width="{width}"{dash} marker-end="url(#ah-{mk})"/>')
def dot(i, p, fill, stroke, r=3.8):
    x, y = at(i, p); o.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
def ball(i, col=P_STROKE):
    x, y = at(i, w); o.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(RHO)}" fill="{P_FILL}" fill-opacity="0.55" stroke="{col}" stroke-width="1.1"/>')
o.append('<g id="arrows" data-lint="ignore">')
ball(0); ball(1)
o.append(f'<path d="M{f1(at(0,w)[0])} {f1(at(0,w)[1])}L{f1(at(0,w)[0]+RHO+2)} {f1(at(0,w)[1]+8)}" fill="none" stroke="{DATA}" stroke-width="1"/>')
vec(0, w, adv - 3*eps/RHO, P_INK, "proposed"); dot(0, w, "#FFFFFF", DATA); dot(0, adv, P_STROKE, P_STROKE, 3.2)
dot(1, w, "#FFFFFF", DATA); vec(1, adv, adv-ETA*ga, P_INK, "proposed", 2.2); dot(1, adv, P_STROKE, P_STROKE, 3.2)
vec(2, adv, adv-ETA*ga, P_MID, "ghost", 1.8)
vec(2, w, sgd, MUTED, "sgd", 1.5, ' stroke-dasharray="3 2.5"'); vec(2, w, sam, P_INK, "proposed", 2.2); dot(2, w, "#FFFFFF", DATA)
o.append('</g>')
def lab(i, dx, dy, s, fill=INK2, anchor="middle"):
    text(FX[i]+dx, FY+dy, s, fill=fill, anchor=anchor)
lab(0, w[0]+RHO+4, w[1]+13, "weights", DATA, "start"); lab(0, adv[0]+4, adv[1]-9, "perturbed", P_INK)
lab(0, 33, 112, "sharp", MUTED); lab(0, 108, 112, "flat", MUTED)
lab(2, 30, 112, "SGD", MUTED); lab(2, sam[0]+6, sam[1]+14, "SAM", P_INK, "start")
o.append("</svg>")
open(__file__.replace("figure1_build.py", "figure1.svg"), "w").write("\n".join(o)+"\n")
