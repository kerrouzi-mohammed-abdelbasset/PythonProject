
import argparse
import numpy as np


def parse_args():
    p = argparse.ArgumentParser(description="Majorana 4D simulation")
    p.add_argument("--save", type=str, default=None, help="اسم ملف .gif أو .mp4")
    p.add_argument("--snapshot", type=str, default=None, help="حفظ صورة PNG واحدة")
    p.add_argument("--time", type=float, default=5.0, help="زمن اللقطة الثابتة")
    p.add_argument("--frames", type=int, default=240, help="عدد الإطارات عند الحفظ")
    p.add_argument("--fps", type=int, default=30)
    return p.parse_args()


args = parse_args()

import matplotlib
if args.save or args.snapshot:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter, FFMpegWriter
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.mplot3d.art3d import Line3DCollection

# ثوابت المحاكاة
N = 900            # عدد نقاط الخيط
M_WIND, N_WIND = 3, 2   # عدد لفّات الخيط حول طارة كليفورد
OMEGA = 0.9        # سرعة دوران الطور
K_SITES = 150      # عدد المواقع المرشّحة لأشواك الطاقة
RAYS = 4           # عدد الأشواك في كل موقع
SIGMA = 0.85       # عرض "منطقة الالتقاء"
PERSPECTIVE_D = 2.8
rng = np.random.default_rng(1937)  # سنة معادلة ماجورانا :)

s = np.linspace(0, 2 * np.pi, N + 1)          # معامل الخيط (حلقة مغلقة)

# ألوان الطورين
CMAP_MATTER = LinearSegmentedColormap.from_list(
    "matter", ["#5a0014", "#c1121f", "#ff4d2e", "#ffb703", "#fff1a8"])
CMAP_ANTI = LinearSegmentedColormap.from_list(
    "anti", ["#3a0ca3", "#7b2ff7", "#b388ff", "#00b4d8", "#7df9ff"])

# اتجاهات الأشواك الثابتة في 4D
U = rng.normal(size=(K_SITES, RAYS, 4))
U /= np.linalg.norm(U, axis=-1, keepdims=True)
V = rng.normal(size=(K_SITES, RAYS, 4))
V /= np.linalg.norm(V, axis=-1, keepdims=True)
FLICKER_PHASE = rng.uniform(0, 2 * np.pi, size=(K_SITES, RAYS))
SITE_IDX = np.linspace(0, N - 1, K_SITES).astype(int)

# الهندسة الرباعية الأبعاد
def plane_rotation(i, j, theta):
    R = np.eye(4)
    c, sn = np.cos(theta), np.sin(theta)
    R[i, i], R[i, j], R[j, i], R[j, j] = c, -sn, sn, c
    return R


def rotation_4d(t):
    """دوران مركّب في ثلاثة مستويات رباعية: XW, YZ, ZW."""
    return (plane_rotation(0, 3, 0.35 * t)
            @ plane_rotation(1, 2, 0.17 * t)
            @ plane_rotation(2, 3, 0.23 * t))


def project(P4, t):
    """4D -> 3D: دوران ثم إسقاط منظوري على المحور w."""
    Q = P4 @ rotation_4d(t).T
    k = PERSPECTIVE_D / (PERSPECTIVE_D - Q[..., 3:4])
    return Q[..., :3] * k


def majorana_field(t):
    """يعيد (طور المادة، طور المادة المضادة) كنقاط 4D."""
    eta = np.pi / 4 + 0.30 * np.sin(3 * s + 0.5 * t)
    a = np.cos(eta) * np.exp(1j * (M_WIND * s + OMEGA * t))
    b = np.sin(eta) * np.exp(1j * (N_WIND * s - 0.6 * OMEGA * t))
    matter = np.stack([a.real, a.imag, b.real, b.imag], axis=1)
    # ψ^c = ψ*  ->  عكس إشارة الأجزاء التخيّلية = دوران عكس الزمن
    anti = np.stack([a.real, -a.imag, b.real, -b.imag], axis=1)
    return matter, anti


def to_segments(pts3):
    return np.stack([pts3[:-1], pts3[1:]], axis=1)

# الرسم

BG = "#04040c"
fig = plt.figure(figsize=(9, 9), facecolor=BG)
ax = fig.add_subplot(111, projection="3d", facecolor=BG)
ax.set_axis_off()
LIM = 1.0
ax.set_xlim(-LIM, LIM); ax.set_ylim(-LIM, LIM); ax.set_zlim(-LIM, LIM)
ax.set_box_aspect((1, 1, 1))

empty = np.zeros((1, 2, 3))
glow_m = Line3DCollection(empty, cmap=CMAP_MATTER, linewidths=7, alpha=0.10)
glow_a = Line3DCollection(empty, cmap=CMAP_ANTI, linewidths=7, alpha=0.10)
core_m = Line3DCollection(empty, cmap=CMAP_MATTER, linewidths=2.4)
core_a = Line3DCollection(empty, cmap=CMAP_ANTI, linewidths=2.4)
spk_glow = Line3DCollection(empty, linewidths=5)
spk_core = Line3DCollection(empty, linewidths=1.3)
for c in (glow_m, glow_a, core_m, core_a, spk_glow, spk_core):
    ax.add_collection3d(c)

hud = fig.text(0.5, 0.94, "", color="#ddd", ha="center", fontsize=13,
               family="monospace")
fig.text(0.03, 0.04, "MATTER  ψ", color="#ffb703", fontsize=12, family="monospace")
fig.text(0.97, 0.04, "ψ^c  ANTIMATTER (time-reversed)", color="#00b4d8",
         fontsize=12, family="monospace", ha="right")


def update(frame_t):
    t = frame_t
    matter, anti = majorana_field(t)

    # --- الخيطان ---
    pm = project(matter, t)
    pa = project(anti, t)
    seg_m, seg_a = to_segments(pm), to_segments(pa)
    u = s[:-1] / (2 * np.pi)
    # المادة تتدفّق للأمام، والمادة المضادة تتدفّق عكس الزمن
    cm = 0.5 + 0.5 * np.sin(2 * np.pi * (u * 2 + 0.15 * t))
    ca = 0.5 + 0.5 * np.sin(2 * np.pi * (u * 2 - 0.15 * t))
    for col, seg, val in ((glow_m, seg_m, cm), (core_m, seg_m, cm),
                          (glow_a, seg_a, ca), (core_a, seg_a, ca)):
        col.set_segments(seg)
        col.set_array(val)
        col.set_clim(0, 1)

    # --- أنماط الصفر: حيث ψ ≈ ψ* ---
    d = np.linalg.norm(matter - anti, axis=1)
    amp = np.exp(-(d[SITE_IDX] / SIGMA) ** 2)                   # (K,)
    base = 0.5 * (matter + anti)[SITE_IDX]                      # (K,4)
    flick = 0.55 + 0.45 * np.abs(np.sin(7 * t + FLICKER_PHASE))  # (K,R)
    L = 0.75 * amp[:, None] * flick                              # (K,R)

    b = base[:, None, :]
    p0 = np.broadcast_to(b, (K_SITES, RAYS, 4))
    p1 = b + 0.5 * L[..., None] * U + 0.14 * L[..., None] * V * np.sin(23 * t + FLICKER_PHASE)[..., None]
    p2 = b + L[..., None] * U
    S4 = np.stack([np.stack([p0, p1], axis=2), np.stack([p1, p2], axis=2)], axis=2)
    S4 = S4.reshape(-1, 2, 4)                                    # (K*R*2, 2, 4)
    S3 = project(S4, t)

    alpha = np.repeat(np.clip(amp * 1.6 - 0.1, 0, 1), RAYS * 2)
    parity = np.tile(np.repeat(np.arange(RAYS) % 2, 2), K_SITES)  # ذهبي / سيان بالتناوب
    rgb = np.where(parity[:, None] == 0,
                   np.array([1.0, 0.93, 0.62]),
                   np.array([0.62, 0.97, 1.0]))
    col = np.concatenate([rgb, alpha[:, None]], axis=1)
    glow_col = col.copy(); glow_col[:, 3] *= 0.18
    spk_core.set_segments(S3); spk_core.set_color(col)
    spk_glow.set_segments(S3); spk_glow.set_color(glow_col)

    ax.view_init(elev=22 + 8 * np.sin(0.15 * t), azim=30 + 9 * t)
    n_modes = int(np.sum(amp > 0.45))
    hud.set_text(f"MAJORANA  ψ = ψ^c     t = {t:5.2f}     zero modes ≈ {n_modes:3d}")
    return core_m, core_a, spk_core

# التشغيل
if args.snapshot:
    update(args.time)
    fig.savefig(args.snapshot, dpi=140, facecolor=BG)
    print("saved", args.snapshot)
elif args.save:
    dt = 0.05
    anim = FuncAnimation(fig, lambda i: update(i * dt), frames=args.frames)
    writer = (FFMpegWriter(fps=args.fps) if args.save.endswith(".mp4")
              else PillowWriter(fps=args.fps))
    anim.save(args.save, writer=writer, dpi=100, savefig_kwargs={"facecolor": BG})
    print("saved", args.save)
else:
    state = {"t": 0.0}

    def step(_):
        state["t"] += 0.04
        return update(state["t"])

    anim = FuncAnimation(fig, step, interval=30, cache_frame_data=False)
    plt.show()