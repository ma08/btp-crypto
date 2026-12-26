#!/usr/bin/env python3
"""
Regenerates every figure and animation in docs/assets/.

    pip install -r tools/visuals/requirements.txt
    python3 tools/visuals/make_visuals.py            # all figures
    python3 tools/visuals/make_visuals.py --trace /tmp/trace.bin   # reuse an existing elimination trace

The key-elimination animation is driven by real data: the script builds and runs
mini-aes/byte/idAttack with a trace file (about 30 s) unless --trace is given.
"""
import argparse
import io
import os
import struct
import subprocess
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "docs", "assets")

# Palette
FWD = "#f59e0b"       # active byte, forward direction
BWD = "#3b82f6"       # active byte, backward direction
PASSIVE = "#f3f4f6"   # passive (zero-difference) byte
EDGE = "#9ca3af"
INK = "#111827"
MUTED = "#6b7280"
RED = "#dc2626"
GREEN = "#059669"
KEY = "#a855f7"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})


# --------------------------------------------------------------------------------------
# Truncated-difference model of AES (True = active byte). state[row][col].
# --------------------------------------------------------------------------------------
def sr(s):
    return np.array([np.roll(s[r], -r) for r in range(4)])


def sr_inv(s):
    return np.array([np.roll(s[r], r) for r in range(4)])


def mc(s):
    out = np.zeros_like(s)
    for c in range(4):
        out[:, c] = s[:, c].any()
    return out


def single(r=0, c=0):
    s = np.zeros((4, 4), bool)
    s[r, c] = True
    return s


def diag_active(d=0):
    s = np.zeros((4, 4), bool)
    for r in range(4):
        s[r, (d + r) % 4] = True
    return s


def antidiag_passive(d=0):
    # Bytes of the ciphertext that come from one column under ShiftRows (set Dc).
    s = np.ones((4, 4), bool)
    for r in range(4):
        s[r, (d - r) % 4] = False
    return s


def draw_grid(ax, x, y, s, color, size=0.42, highlight=None, hl_color=RED, alpha=1.0, key_cells=None):
    for r in range(4):
        for c in range(4):
            fc = color if s[r, c] else PASSIVE
            ax.add_patch(Rectangle((x + c * size, y - r * size), size * 0.92, size * 0.92,
                                   facecolor=fc, edgecolor=EDGE, lw=0.8, alpha=alpha))
            if key_cells is not None and key_cells[r, c]:
                ax.add_patch(Rectangle((x + c * size, y - r * size), size * 0.92, size * 0.92,
                                       facecolor="none", edgecolor=KEY, lw=2.6))
            if highlight is not None and highlight[r, c]:
                ax.add_patch(Rectangle((x + c * size + 0.02, y - r * size + 0.02), size * 0.92 - 0.04,
                                       size * 0.92 - 0.04, facecolor="none", edgecolor=hl_color, lw=2.4))


def arrow(ax, x0, x1, y, label, color=INK, sub=None):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=16, color=color, lw=1.6))
    ax.text((x0 + x1) / 2, y + 0.18, label, ha="center", va="bottom", fontsize=11, color=color, weight="bold")
    if sub:
        ax.text((x0 + x1) / 2, y - 0.16, sub, ha="center", va="top", fontsize=8.5, color=MUTED)


def fig_to_image(fig, dpi=100):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def save_gif(frames, durations, path):
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=64) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True, disposal=2)
    print("wrote", os.path.relpath(path, ROOT), f"({os.path.getsize(path) // 1024} KB)")


# --------------------------------------------------------------------------------------
# 1. Miss-in-the-middle animation of the Biham-Keller 4-round impossible differential
# --------------------------------------------------------------------------------------
def impossible_differential_gif():
    f0 = single(0, 0)
    f1 = mc(sr(f0))                      # after round 1: one full column
    f2 = mc(sr(f1))                      # after round 2: all 16 bytes active
    b0 = antidiag_passive(0)             # ciphertext difference: one Dc diagonal passive
    b1 = sr_inv(b0)                      # undo last round (no MixColumns): one column passive
    b2 = sr_inv(b1)                      # undo MixColumns of round 3 (column stays zero) and ShiftRows
    meet = ~b2                           # the passive diagonal = where the contradiction lives

    xs = [0.3, 3.7, 7.1, 10.9, 14.3, 17.7]
    y = 2.6
    W, H = 19.7, 4.6

    def frame(step, pulse=False):
        fig = plt.figure(figsize=(W * 0.66, H * 0.66))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W)
        ax.set_ylim(-0.6, H - 0.6)
        ax.axis("off")
        ax.text(W / 2, H - 0.85, "Impossible differential: 4-round AES (Biham & Keller)", ha="center",
                fontsize=15, weight="bold", color=INK)
        ax.text(xs[0] + 0.85, y + 0.55, "Δ in", ha="center", fontsize=10, color=MUTED)
        ax.text(xs[-1] + 0.85, y + 0.55, "Δ out", ha="center", fontsize=10, color=MUTED)
        if step >= 0:
            draw_grid(ax, xs[0], y, f0, FWD)
            ax.text(xs[0] + 0.85, y - 1.75, "1 active byte", ha="center", fontsize=9.5, color=INK)
        if step >= 1:
            arrow(ax, xs[0] + 1.8, xs[1] - 0.15, y - 0.6, "R1", FWD, "SB SR MC")
            draw_grid(ax, xs[1], y, f1, FWD)
            ax.text(xs[1] + 0.85, y - 1.75, "1 full column", ha="center", fontsize=9.5, color=INK)
        if step >= 2:
            arrow(ax, xs[1] + 1.8, xs[2] - 0.15, y - 0.6, "R2", FWD, "SB SR MC")
            hl = meet if step >= 5 and pulse else None
            draw_grid(ax, xs[2], y, f2, FWD, highlight=hl)
            ax.text(xs[2] + 0.85, y - 1.75, "all 16 bytes active", ha="center", fontsize=9.5, color=INK, weight="bold")
        if step >= 3:
            draw_grid(ax, xs[5], y, b0, BWD)
            ax.text(xs[5] + 0.85, y - 1.75, "one diagonal passive", ha="center", fontsize=9.5, color=INK)
        if step >= 4:
            arrow(ax, xs[5] - 0.15, xs[4] + 1.8, y - 0.6, "R4⁻¹", BWD, "last round: no MC")
            draw_grid(ax, xs[4], y, b1, BWD)
            ax.text(xs[4] + 0.85, y - 1.75, "one column passive", ha="center", fontsize=9.5, color=INK)
            arrow(ax, xs[4] - 0.15, xs[3] + 1.8, y - 0.6, "R3⁻¹", BWD, "MC⁻¹ SR⁻¹ SB⁻¹")
            hl = meet if step >= 5 and pulse else None
            draw_grid(ax, xs[3], y, b2, BWD, highlight=hl)
            ax.text(xs[3] + 0.85, y - 1.75, "4 bytes must be passive", ha="center", fontsize=9.5, color=INK, weight="bold")
        if step >= 5:
            ax.text((xs[2] + xs[3] + 1.7) / 2, y - 0.62, "≠", ha="center", va="center", fontsize=34,
                    color=RED if pulse else INK, weight="bold")
            ax.text(W / 2, -0.35, "Contradiction: so no pair can follow this path. Any key guess that implies it is wrong.",
                    ha="center", fontsize=11.5, color=RED, weight="bold")
        else:
            caption = ["Start: two states differing in a single byte",
                       "Round 1 MixColumns spreads it to a full column",
                       "Round 2 spreads it to the whole state, with probability 1",
                       "Now from the other end: ciphertexts equal on one diagonal",
                       "Going backwards, that diagonal stays passive",
                       ""][step]
            ax.text(W / 2, -0.35, caption, ha="center", fontsize=11.5, color=INK)
        return fig_to_image(fig)

    frames, durs = [], []
    for st in range(5):
        frames.append(frame(st)); durs.append(1500)
    for i in range(6):
        frames.append(frame(5, pulse=(i % 2 == 0))); durs.append(500)
    frames.append(frame(5, pulse=True)); durs.append(3000)
    # Open on the complete picture (what GitHub previews and still-image viewers show), then build it up.
    frames.insert(0, frames[-1]); durs.insert(0, 2500)
    save_gif(frames, durs, os.path.join(OUT, "impossible-differential.gif"))
    frames[-1].save(os.path.join(OUT, "impossible-differential.png"))


# --------------------------------------------------------------------------------------
# 2. Static figure: the full 5-round attack (1 key-guess round + 4-round impossible path)
# --------------------------------------------------------------------------------------
def attack_5round_png():
    p = diag_active(0)
    a1 = single(0, 0)
    f2 = mc(sr(a1))
    f3 = mc(sr(f2))
    c = antidiag_passive(0)
    b4 = sr_inv(c)
    b3 = sr_inv(b4)
    xs = [0.3, 3.7, 7.1, 10.5, 14.1, 17.5, 20.9]
    y = 2.7
    W, H = 22.9, 5.0
    fig = plt.figure(figsize=(W * 0.7, H * 0.7))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(-0.9, H - 0.6)
    ax.axis("off")
    ax.text(W / 2, H - 0.95, "5-round attack: guess 32 bits of K0 in round 1, eliminate guesses that reach the impossible path",
            ha="center", fontsize=13.5, weight="bold", color=INK)
    draw_grid(ax, xs[0], y, p, FWD, key_cells=diag_active(0))
    ax.text(xs[0] + 0.85, y - 1.75, "chosen pair:\nactive on one diagonal", ha="center", va="top", fontsize=9, color=INK)
    arrow(ax, xs[0] + 1.8, xs[1] - 0.15, y - 0.6, "R1", KEY, "guess 4 key bytes")
    draw_grid(ax, xs[1], y, a1, FWD)
    ax.text(xs[1] + 0.85, y - 1.75, "1 active byte\n(for a wrong guess)", ha="center", va="top", fontsize=9, color=INK)
    arrow(ax, xs[1] + 1.8, xs[2] - 0.15, y - 0.6, "R2", FWD)
    draw_grid(ax, xs[2], y, f2, FWD)
    arrow(ax, xs[2] + 1.8, xs[3] - 0.15, y - 0.6, "R3", FWD)
    draw_grid(ax, xs[3], y, f3, FWD, highlight=~b3)
    ax.text((xs[3] + xs[4] + 1.7) / 2, y - 0.62, "≠", ha="center", va="center", fontsize=30, color=RED, weight="bold")
    draw_grid(ax, xs[4], y, b3, BWD, highlight=~b3)
    arrow(ax, xs[5] - 0.15, xs[4] + 1.8, y - 0.6, "R4⁻¹", BWD)
    draw_grid(ax, xs[5], y, b4, BWD)
    arrow(ax, xs[6] - 0.15, xs[5] + 1.8, y - 0.6, "R5⁻¹", BWD, "no MC")
    draw_grid(ax, xs[6], y, c, BWD)
    ax.text(xs[6] + 0.85, y - 1.75, "desired pair:\nciphertexts equal\non one diagonal", ha="center", va="top", fontsize=9, color=INK)
    ax.add_patch(Rectangle((xs[1] - 0.2, -0.75), xs[4] + 1.9 - xs[1], 0.5, facecolor="#fef2f2", edgecolor=RED, lw=1))
    ax.text((xs[1] + xs[4] + 1.7) / 2, -0.5, "4-round impossible differential (rounds 2–5)", ha="center", va="center",
            fontsize=10, color=RED, weight="bold")
    ax.add_patch(Rectangle((0.3, H - 1.55), 0.3, 0.3, facecolor=FWD)); ax.text(0.7, H - 1.4, "active (forward)", va="center", fontsize=9)
    ax.add_patch(Rectangle((3.0, H - 1.55), 0.3, 0.3, facecolor=BWD)); ax.text(3.4, H - 1.4, "active (backward)", va="center", fontsize=9)
    ax.add_patch(Rectangle((5.9, H - 1.55), 0.3, 0.3, facecolor=PASSIVE, edgecolor=EDGE)); ax.text(6.3, H - 1.4, "passive", va="center", fontsize=9)
    ax.add_patch(Rectangle((7.7, H - 1.55), 0.3, 0.3, facecolor="none", edgecolor=KEY, lw=2.5)); ax.text(8.1, H - 1.4, "guessed key bytes", va="center", fontsize=9)
    img = fig_to_image(fig, dpi=110)
    img.save(os.path.join(OUT, "attack-5round.png"))
    print("wrote docs/assets/attack-5round.png")


# --------------------------------------------------------------------------------------
# 3. Key elimination, real data from mini-aes/byte/idAttack
# --------------------------------------------------------------------------------------
def get_trace(path):
    if path and os.path.exists(path):
        data = open(path, "rb").read()
    else:
        d = os.path.join(ROOT, "mini-aes", "byte")
        subprocess.run(["make", "-s", "-C", d, "idAttack"], check=True)
        path = "/tmp/mini-aes-trace.bin"
        print("running mini-aes/byte/idAttack to record the elimination trace (~30 s)...")
        subprocess.run([os.path.join(d, "idAttack"), "27", path], check=True, cwd=d)
        data = open(path, "rb").read()
    return np.array(struct.unpack("<65536I", data), dtype=np.int64)


def key_elimination_gif(elim):
    total_pairs = int(elim.max())
    survivor = int(np.argmin(np.where(elim == 0, 0, 1)))  # entry 0 = never eliminated
    surv = np.where(elim == 0)[0]
    survivor = int(surv[0]) if len(surv) else -1
    # Frame schedule: dense at the start (fast elimination), sparse later
    sched = sorted(set([0] + [int(round(x)) for x in np.geomspace(1, total_pairs, 70)] + [total_pairs]))
    scale = 2
    side = 256 * scale
    head = 96
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    alive_c = np.array([17, 24, 39], np.uint8)
    dead_c = np.array([243, 244, 246], np.uint8)
    recent_c = np.array([245, 158, 11], np.uint8)
    frames, durs = [], []
    prev = 0
    e = np.where(elim == 0, np.iinfo(np.int64).max, elim)
    for i, n in enumerate(sched + [total_pairs] * 1):
        alive = e > n
        recent = (e > prev) & (e <= n)
        grid = np.empty((256, 256, 3), np.uint8)
        g_alive = alive.reshape(256, 256)
        grid[:] = dead_c
        grid[g_alive] = alive_c
        grid[recent.reshape(256, 256)] = recent_c
        img = Image.fromarray(grid).resize((side, side), Image.NEAREST)
        canvas = Image.new("RGB", (side + 40, side + head + 20), "white")
        canvas.paste(img, (20, head))
        dr = ImageDraw.Draw(canvas)
        remaining = int(alive.sum())
        dr.text((20, 12), "Key elimination, Mini-AES (8-bit), 5 rounds", fill=INK, font=font_b)
        dr.text((20, 44), f"desired pairs processed: {n:>5,}", fill=INK, font=font)
        dr.text((20, 66), f"candidate keys left: {remaining:>6,} / 65,536", fill=RED if remaining == 1 else INK, font=font)
        dr.rectangle([side - 150, 46, side - 138, 58], fill=tuple(alive_c)); dr.text((side - 132, 42), "alive", fill=INK, font=font)
        dr.rectangle([side - 150, 68, side - 138, 80], fill=tuple(recent_c)); dr.text((side - 132, 64), "just eliminated", fill=INK, font=font)
        if 1 < remaining <= 2000:
            # make the few survivors visible
            for kk in np.where(alive)[0]:
                r, c = divmod(int(kk), 256)
                cx, cy = 20 + c * scale + 1, head + r * scale + 1
                dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=tuple(alive_c))
        if remaining == 1 and survivor >= 0:
            r, c = divmod(survivor, 256)
            cx, cy = 20 + c * scale + scale // 2, head + r * scale + scale // 2
            for rad in (9, 10, 11):
                dr.ellipse([cx - rad * 2, cy - rad * 2, cx + rad * 2, cy + rad * 2], outline=(220, 38, 38))
            dr.text((min(cx + 26, side - 150), max(cy - 10, head + 4)), f"key 0x{survivor:04x}", fill=(220, 38, 38), font=font_b)
        frames.append(canvas)
        durs.append(3500 if (remaining == 1 and i >= len(sched) - 1) else (900 if i == 0 else 110))
        prev = n
    save_gif(frames, durs, os.path.join(OUT, "key-elimination.gif"))
    frames[-1].save(os.path.join(OUT, "key-elimination-final.png"))
    return total_pairs, survivor


def elimination_curve_png(elim):
    total = int(elim.max())
    e = np.where(elim == 0, np.iinfo(np.int64).max, elim)
    ns = np.arange(0, total + 1)
    counts = np.bincount(np.minimum(e, total + 1), minlength=total + 2)
    remaining = 65536 - np.cumsum(counts)[: total + 1]
    # Model: each desired pair removes a fraction p of the key space -> 2^16 (1-p)^n
    p = 1 - np.exp(np.polyfit(ns[1:200], np.log(remaining[1:200]), 1)[0])
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.semilogy(ns, remaining, color=FWD, lw=2.5, label="measured (mini-aes/byte/idAttack)")
    ax.semilogy(ns, 65536 * (1 - p) ** ns, "--", color=MUTED, lw=1.5, label=f"model 2¹⁶·(1−p)ⁿ, p ≈ {p:.4f}")
    ax.axhline(1, color=RED, lw=1, ls=":")
    ax.annotate(f"1 key left after {total:,} desired pairs", xy=(total, 1), xytext=(total * 0.22, 2.2),
                arrowprops=dict(arrowstyle="->", color=RED), color=RED, weight="bold")
    ax.set_xlabel("desired pairs processed")
    ax.set_ylabel("candidate partial keys remaining")
    ax.set_title("Each desired pair rules out a slice of the key space", weight="bold")
    ax.set_ylim(0.5, 1e5)
    ax.grid(alpha=0.3, which="both")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "elimination-curve.png"), dpi=120, facecolor="white")
    plt.close(fig)
    print("wrote docs/assets/elimination-curve.png")


# --------------------------------------------------------------------------------------
# 4. Data-memory tradeoff (Table 1 of the ATIS 2017 paper)
# --------------------------------------------------------------------------------------
def tradeoff_png():
    x = np.array([1, 2, 3, 4, 7, 9])
    mem_gb = 2.0 ** (x + 4)
    data_log2 = 33 - 0.5 * x
    fig, ax1 = plt.subplots(figsize=(8.4, 4.6))
    ax1.semilogy(x, mem_gb, "o-", color=BWD, lw=2.5, label="hash table size (GB)")
    ax1.set_xlabel("x  =  log₂(average entries per hash-table index)")
    ax1.set_ylabel("hash table size", color=BWD)
    ax1.set_yticks([32, 64, 128, 256, 2048, 8192])
    ax1.set_yticklabels(["32 GB", "64 GB", "128 GB", "256 GB", "2 TB", "8 TB"])
    ax1.tick_params(axis="y", colors=BWD)
    ax2 = ax1.twinx()
    ax2.plot(x, data_log2, "s-", color=FWD, lw=2.5, label="chosen plaintexts (log₂)")
    ax2.set_ylabel("chosen plaintexts", color=FWD)
    ax2.set_yticks([28.5, 29.5, 31, 32, 32.5])
    ax2.set_yticklabels(["2^28.5", "2^29.5", "2^31", "2^32", "2^32.5"])
    ax2.tick_params(axis="y", colors=FWD)
    ax1.axvline(7, color=MUTED, ls=":", lw=1.2)
    ax1.annotate("Biham–Keller original\n(2 TB table, ~4 TB RAM)", xy=(7, 2048), xytext=(4.4, 4200), fontsize=9,
                 color=MUTED, arrowprops=dict(arrowstyle="->", color=MUTED))
    ax1.axvline(2, color=GREEN, ls="--", lw=1.5)
    ax1.annotate("this implementation:\n64 GB table, 128.5 GB RAM total", xy=(2, 64), xytext=(4.6, 36), fontsize=9,
                 color=GREEN, weight="bold", arrowprops=dict(arrowstyle="->", color=GREEN))
    ax1.set_title("Data–memory tradeoff: time stays ~2³¹, memory and data trade off", weight="bold")
    ax1.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "data-memory-tradeoff.png"), dpi=120, facecolor="white")
    plt.close(fig)
    print("wrote docs/assets/data-memory-tradeoff.png")


# --------------------------------------------------------------------------------------
# 5. Memory budget + data structures (paper Figs. 4/5, Table 2)
# --------------------------------------------------------------------------------------
def memory_layout_png():
    fig = plt.figure(figsize=(11, 5.6))
    # Budget bar
    axb = fig.add_axes([0.06, 0.76, 0.9, 0.15])
    parts = [("hash table: values V  64 GB", 64, BWD), ("counts C  32 GB", 32, "#93c5fd"),
             ("desired table  32 GB", 32, FWD), ("key bitmap 0.5 GB", 0.5, RED)]
    left = 0
    for name, v, col in parts:
        axb.barh(0, v, left=left, color=col, edgecolor="white")
        if v >= 30:
            axb.text(left + v / 2, 0, name, ha="center", va="center", fontsize=9, color="white" if col == BWD else INK, weight="bold")
        left += v
    axb.text(left + 2, 0, "← key bitmap 0.5 GB", va="center", fontsize=9, color=RED)
    axb.set_xlim(0, 175)
    axb.set_yticks([])
    axb.set_xlabel("GB of RAM")
    axb.set_title("Memory budget of the 5-round AES-128 attack: 128.5 GB (vs ≈4 TB for the original attack)",
                  weight="bold", fontsize=12)
    for s in ("top", "right", "left"):
        axb.spines[s].set_visible(False)

    ax = fig.add_axes([0.02, 0.0, 0.96, 0.62])
    ax.set_xlim(0, 22)
    ax.set_ylim(1.5, 9)
    ax.axis("off")

    def cells(x, y, labels, color, w=0.95, h=0.7):
        for i, l in enumerate(labels):
            ax.add_patch(Rectangle((x + i * w, y), w * 0.96, h, facecolor=color, edgecolor=EDGE))
            ax.text(x + i * w + w * 0.48, y + h / 2, l, ha="center", va="center", fontsize=8.5)

    # Hash table V / C
    ax.text(0.3, 8.4, "Hash table = cumulative-count array C + flat value array V", fontsize=11, weight="bold")
    ax.text(0.3, 7.9, "values of index i are V[C[i] .. C[i+1])  (no pointers, no per-bucket allocation)", fontsize=9, color=MUTED)
    ax.text(0.3, 6.95, "C", fontsize=11, weight="bold")
    cells(0.8, 6.7, ["0", "2", "2", "5", "9", "…"], "#dbeafe")
    ax.text(0.3, 4.95, "V", fontsize=11, weight="bold")
    vals = ["v0,0", "v0,1", "v2,0", "v2,1", "v2,2", "v3,0", "v3,1", "v3,2", "v3,3", "…"]
    cells(0.8, 4.7, vals, "#bfdbfe")
    for ci, vi in [(0, 0), (1, 2), (3, 5), (4, 9)]:
        ax.add_patch(FancyArrowPatch((0.8 + ci * 0.95 + 0.47, 6.68), (0.8 + vi * 0.95 + 0.2, 5.42),
                                     arrowstyle="-|>", mutation_scale=10, color=BWD, lw=1))
    ax.text(0.3, 3.9, "2³² entries × 8 B = 32 GB  |  2³⁴ values × 4 B = 64 GB", fontsize=9, color=MUTED)

    # Desired table H / N
    x0 = 11.6
    ax.text(x0, 8.4, "Desired table = head array H + next array N", fontsize=11, weight="bold")
    ax.text(x0, 7.9, "plaintexts with equal ciphertext diagonal are chained; N[i]=i ends a list", fontsize=9, color=MUTED)
    ax.text(x0, 6.95, "H", fontsize=11, weight="bold")
    cells(x0 + 0.5, 6.7, ["C1→P6", "C2→P7", "C3→P5", "C4: –", "…"], "#fde68a", w=1.5)
    ax.text(x0, 4.95, "N", fontsize=11, weight="bold")
    cells(x0 + 0.5, 4.7, ["P1:P1", "P2:P2", "P3:P2", "P4:P1", "P5:P5", "P6:P3", "P7:P4"], "#fef3c7", w=1.3)
    ax.text(x0, 3.9, "2³² × 4 B each = 16 GB + 16 GB", fontsize=9, color=MUTED)
    ax.text(x0, 3.2, "List at C1: P6 → P3 → P2   (P2 points to itself: end)", fontsize=9, color=INK)
    ax.text(x0, 2.7, "List at C2: P7 → P4 → P1", fontsize=9, color=INK)
    ax.text(x0, 1.9, "Every pair inside one list is a desired pair.", fontsize=9.5, color=FWD, weight="bold")
    ax.text(0.3, 1.9, "Key bitmap: one bit per 32-bit partial key guess (2³² bits = 0.5 GB).", fontsize=9.5, color=RED, weight="bold")
    fig.savefig(os.path.join(OUT, "memory-layout.png"), dpi=110, facecolor="white")
    plt.close(fig)
    print("wrote docs/assets/memory-layout.png")


# --------------------------------------------------------------------------------------
# 6. Mini-AES data sweep (mini-aes/byte/output.txt)
# --------------------------------------------------------------------------------------
def mini_sweep_png():
    rows = [l.split() for l in open(os.path.join(ROOT, "mini-aes", "byte", "output.txt")) if l.strip()]
    pairs = np.array([int(r[1]) for r in rows], float)
    elim = np.array([int(r[2]) for r in rows], float)
    fig, ax = plt.subplots(figsize=(7.6, 4))
    ax.semilogx(pairs, 65536 - elim, "o-", color=FWD, lw=2.5, base=2)
    for p, e in zip(pairs, elim):
        ax.annotate(f"{int(65536 - e):,}", (p, 65536 - e), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
    ax.set_yscale("symlog", linthresh=1)
    ax.set_xlabel("chosen plaintext pairs examined (log scale)")
    ax.set_ylabel("candidate keys remaining")
    ax.set_title("Mini-AES (8-bit cells): data needed to isolate the key", weight="bold")
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "mini-aes-data-sweep.png"), dpi=120, facecolor="white")
    plt.close(fig)
    print("wrote docs/assets/mini-aes-data-sweep.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace", help="existing trace from mini-aes/byte/idAttack (skip the 30 s run)")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    impossible_differential_gif()
    attack_5round_png()
    tradeoff_png()
    memory_layout_png()
    mini_sweep_png()
    elim = get_trace(a.trace)
    n, k = key_elimination_gif(elim)
    elimination_curve_png(elim)
    print(f"elimination: survivor 0x{k:04x} after {n} desired pairs")


if __name__ == "__main__":
    sys.exit(main())
