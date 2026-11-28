"""Figures for the paper. Reads results/*.json; writes figures/*.pdf and *.png.
Palette: colour-blind-safe categorical slots; series also differ by marker and line style."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import FIGS, RESULTS

INK, INK2, GRID = "#1a1a19", "#5c5b55", "#e6e5e0"
COL = {"S-policy": "#2a78d6", "S-generic": "#eb6834", "VLM": "#6250d6", "B4": "#1baf7a", "B3": "#e87ba4", "B1": "#eda100"}
NAME = {"S-policy": "Decision model, policy questions", "S-generic": "Decision model, generic questions",
        "VLM": "Generative VLM, policy questions", "B4": "Trained early fusion (B4)", "B3": "Image only (B3)", "B1": "Text only (B1)"}
MARK = {"S-policy": "o", "S-generic": "s", "VLM": "v", "B4": "D", "B3": "^", "B1": "P"}
SHORT = {"S-policy": "Decision model\n(policy questions)", "B4": "Trained early\nfusion (B4)", "VLM": "Generative VLM\n(policy questions)"}
MM = 1 / 25.4
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.6, "pdf.fonttype": 42})


def style(ax):
    ax.grid(True, color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def fig_breakeven():
    e = load("economics")["grid"]
    c_fa = sorted({c["c_fa"] for c in e})
    hs = sorted({c["h"] for c in e})
    systems = [s for s in ("S-policy", "B4", "VLM") if s in e[0]]
    fig, axes = plt.subplots(1, len(systems), figsize=(131 * MM, 52 * MM), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, s in zip(axes, systems):
        M = np.zeros((len(c_fa), len(hs)))
        sig = np.zeros_like(M, dtype=bool)
        for c in e:
            i, j = c_fa.index(c["c_fa"]), hs.index(c["h"])
            sv = c[s]["saving_vs_escalate_all"]
            M[i, j] = sv["mean"] / c["h"]          # saving as a share of the refer-everything cost
            sig[i, j] = sv["ci"][0] > 0
        im = ax.imshow(M, cmap="RdBu", vmin=-0.6, vmax=0.6, origin="lower", aspect="auto")
        for i in range(len(c_fa)):
            for j in range(len(hs)):
                ax.text(j, i, f"{100 * M[i, j]:.0f}%" + ("*" if sig[i, j] else ""), ha="center", va="center", fontsize=6.5,
                        color="white" if abs(M[i, j]) > 0.35 else INK)
        ax.set_xticks(range(len(hs)), [str(h) for h in hs])
        ax.set_yticks(range(len(c_fa)), [str(c) for c in c_fa])
        ax.set_title(SHORT[s], fontsize=7.5, color=INK)
    axes[0].set_ylabel("Cost of a wrong approval")
    fig.supxlabel("Handling cost per human touch (same units as the wrong-approval cost)", fontsize=7.5, y=-0.04)
    cb = fig.colorbar(im, ax=axes, fraction=0.025, pad=0.02)
    cb.set_label("Saving vs. referring every claim", fontsize=7)
    fig.savefig(FIGS / "fig_breakeven.pdf", bbox_inches="tight")
    fig.savefig(FIGS / "fig_breakeven.png", dpi=220, bbox_inches="tight")


def fig_learning():
    lc = load("learning")
    fig, ax = plt.subplots(figsize=(110 * MM, 70 * MM))
    for s in ("S-policy", "VLM", "S-generic", "B4", "B1", "B3"):
        if s not in lc:
            continue
        n = np.array([int(k) for k in lc[s]])
        m = np.array([v["mean"] for v in lc[s].values()])
        sd = np.array([v["sd"] for v in lc[s].values()])
        ax.plot(n, m, color=COL[s], marker=MARK[s], ms=3.5, lw=1.4, label=NAME[s])
        ax.fill_between(n, m - sd, m + sd, color=COL[s], alpha=0.10, lw=0)
    ax.set_xscale("log")
    ax.set_xticks([25, 50, 100, 200, 400, 600], ["25", "50", "100", "200", "400", "600"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("Labelled training cases")
    ax.set_ylabel("Accuracy (400 evaluation cases)")
    style(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False, fontsize=6.8)
    fig.savefig(FIGS / "fig_learning.pdf", bbox_inches="tight")
    fig.savefig(FIGS / "fig_learning.png", dpi=220, bbox_inches="tight")


def fig_consumer():
    c = load("consumer")
    cf = load("counterfactual")
    fig, axes = plt.subplots(1, 2, figsize=(131 * MM, 55 * MM))
    ax = axes[0]
    vals = [c["honest_delay_rate_clear"], c["honest_delay_rate_mild"]]
    cis = [c["honest_delay_rate_clear_ci"], c["honest_delay_rate_mild_ci"]]
    ax.bar([0, 1], vals, color=["#9ec5f4", "#2a78d6"], width=0.55)
    for x, v, ci in zip([0, 1], vals, cis):
        ax.plot([x, x], ci, color=INK, lw=0.8)
        ax.text(x, ci[1] + 0.02, f"{100 * v:.0f}%", ha="center", fontsize=7)
    ax.set_xticks([0, 1], ["Clear\nphoto", "Mildly degraded\nphoto"])
    ax.set_ylabel("Approvable claims not fast-tracked")
    ax.set_ylim(0, 1)
    ax.set_title("(a) Delay of approvable claims", fontsize=7.5, loc="left")
    style(ax)
    ax = axes[1]
    flips = cf["mild_gated_flips"]
    keys = sorted(flips, key=lambda k: -flips[k])
    ax.barh(range(len(keys)), [flips[k] for k in keys], color="#2a78d6", height=0.55)
    ax.set_yticks(range(len(keys)), [k.replace("A", "Approve").replace("R", "Audit").replace("E", "Refer").replace("->", " → ") for k in keys])
    ax.invert_yaxis()
    ax.set_xlabel(f"Decisions changed by degradation alone (of {cf['mild_n']})")
    ax.set_title("(b) Same claim, clear vs. degraded photo", fontsize=7.5, loc="left")
    style(ax)
    fig.tight_layout(w_pad=2)
    fig.savefig(FIGS / "fig_consumer.pdf", bbox_inches="tight")
    fig.savefig(FIGS / "fig_consumer.png", dpi=220, bbox_inches="tight")


if __name__ == "__main__":
    for f in (fig_breakeven, fig_learning, fig_consumer):
        try:
            f()
            print("ok", f.__name__)
        except FileNotFoundError as e:
            print("skip", f.__name__, e)
